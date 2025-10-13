from __future__ import annotations
import logging
import tempfile
import shutil
from pathlib import Path
from typing import Optional, Literal
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import zipfile
import uuid

from conversionAgent.powercenter_converter import convert_powercenter_to_json
from conversionAgent.imx_converter import convert_imx_to_json
from conversionAgent.powercenter_graph import build_powercenter_graph
from conversionAgent.imx_graph import build_imx_graph
from conversionAgent.powercenter_llm import PowercenterLLMClient
from conversionAgent.powercenter_llm_rag_wrapper import PowercenterLLMRAGWrapper
from conversionAgent.imx_llm import ImxLLMClient
from conversionAgent.powercenter_planner import (
    plan_models as plan_powercenter_models,
    generate_models as generate_powercenter_models,
)
from conversionAgent.powercenter_report_generator import generate_powercenter_report
from conversionAgent.accuracy_scorer import calculate_conversion_accuracy, get_accuracy_report_dict
from conversionAgent.imx_planner import (
    plan_models as plan_imx_models,
    generate_models as generate_imx_models,
)

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
LOGGER = logging.getLogger(__name__)

app = FastAPI(
    title="Informatica to DBT Converter API",
    description="Convert Informatica exports (PowerCenter/IMX) into metadata, graphs, and dbt models",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # React default ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ConversionRequest(BaseModel):
    """Request model for conversion configuration"""
    flavor: Literal["powercenter", "imx"] = "powercenter"
    skip_llm: bool = False
    llm_model: Optional[str] = None
    llm_provider: Optional[Literal["openai", "triton", "anthropic", "gemini", "stub"]] = None
    target_platform: Optional[Literal["snowflake", "bigquery", "spark"]] = "snowflake"


class ConversionResponse(BaseModel):
    """Response model for conversion results"""
    job_id: str
    status: str
    message: str
    metadata_path: Optional[str] = None
    graph_path: Optional[str] = None
    models_generated: Optional[int] = None
    report_path: Optional[str] = None
    accuracy_score: Optional[dict] = None


def _ensure_dirs(base_dir: Path) -> tuple[Path, Path, Path]:
    """Create necessary output directories"""
    metadata_dir = base_dir / "metadata"
    graph_dir = base_dir / "graphs"
    models_dir = base_dir / "models"
    metadata_dir.mkdir(parents=True, exist_ok=True)
    graph_dir.mkdir(parents=True, exist_ok=True)
    models_dir.mkdir(parents=True, exist_ok=True)
    return metadata_dir, graph_dir, models_dir


def _run_powercenter(
    xml_path: Path,
    output_dir: Path,
    skip_llm: bool,
    llm_model: Optional[str],
    llm_provider: Optional[str],
    target_platform: Optional[str] = "snowflake",
) -> dict:
    """Process PowerCenter XML export"""
    metadata_dir, graph_dir, models_dir = _ensure_dirs(output_dir)

    json_path = convert_powercenter_to_json(xml_path, metadata_dir)
    graph_path = build_powercenter_graph(json_path, graph_dir)
    LOGGER.info("PowerCenter metadata saved to %s", json_path)
    LOGGER.info("PowerCenter graph saved to %s", graph_path)

    result = {
        "metadata_path": str(json_path),
        "graph_path": str(graph_path),
        "models_generated": 0,
        "report_path": None,
        "accuracy_score": None,
    }

    if skip_llm:
        LOGGER.info("Skipping LLM generation as requested")
        return result

    specs = plan_powercenter_models(json_path, graph_path)

    # Use RAG-enabled client for Triton provider, regular client for others
    if llm_provider == "triton":
        LOGGER.info("Using RAG-enabled Triton client")
        client = PowercenterLLMRAGWrapper(
            model=llm_model,
            provider=llm_provider,
            target_platform=target_platform,
        )
    else:
        client = PowercenterLLMClient(model=llm_model, provider=llm_provider, target_platform=target_platform)

    generated = generate_powercenter_models(specs, client, models_dir)
    result["models_generated"] = len(generated)
    LOGGER.info("Generated %d PowerCenter-derived dbt models for %s", len(generated), target_platform)

    # Generate report
    report_path = output_dir / "reports" / f"{xml_path.stem}_powercenter_report.md"
    generate_powercenter_report(xml_path, models_dir, report_path)
    result["report_path"] = str(report_path)
    LOGGER.info("PowerCenter report saved to %s", report_path)

    # Calculate accuracy score
    try:
        accuracy = calculate_conversion_accuracy(xml_path, json_path, models_dir, target_platform or "snowflake")
        result["accuracy_score"] = get_accuracy_report_dict(accuracy)
        LOGGER.info("Accuracy score calculated: %.1f%%", accuracy.total_score)
    except Exception as e:
        LOGGER.warning("Failed to calculate accuracy score: %s", e)
        result["accuracy_score"] = None

    return result


def _run_imx(
    xml_path: Path,
    output_dir: Path,
    skip_llm: bool,
    llm_model: Optional[str],
) -> dict:
    """Process IMX XML export"""
    metadata_dir, graph_dir, models_dir = _ensure_dirs(output_dir)

    json_path = convert_imx_to_json(xml_path, metadata_dir)
    graph_path = build_imx_graph(json_path, graph_dir)
    LOGGER.info("IMX metadata saved to %s", json_path)
    LOGGER.info("IMX graph saved to %s", graph_path)

    result = {
        "metadata_path": str(json_path),
        "graph_path": str(graph_path),
        "models_generated": 0,
        "report_path": None,
    }

    if skip_llm:
        LOGGER.info("Skipping LLM generation as requested")
        return result

    specs = plan_imx_models(json_path, graph_path)
    client = ImxLLMClient(model=llm_model)
    generated = generate_imx_models(specs, client, models_dir)
    result["models_generated"] = len(generated)
    LOGGER.info("Generated %d IMX-derived dbt models", len(generated))

    return result


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Informatica to DBT Converter API",
        "version": "1.0.0",
        "endpoints": {
            "POST /convert": "Convert Informatica XML to DBT models",
            "GET /download/{job_id}": "Download conversion results as zip",
            "GET /health": "Health check endpoint",
        },
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/convert", response_model=ConversionResponse)
async def convert_xml(
    file: UploadFile = File(...),
    flavor: str = "powercenter",
    skip_llm: bool = False,
    llm_model: Optional[str] = None,
    llm_provider: Optional[str] = None,
    target_platform: str = "snowflake",
):
    """
    Convert an Informatica XML export to DBT models

    - **file**: XML file to convert (PowerCenter or IMX export)
    - **flavor**: Type of export - 'powercenter' or 'imx' (default: powercenter)
    - **skip_llm**: Skip LLM model generation, only create metadata/graphs (default: false)
    - **llm_model**: Override the LLM model identifier
    - **llm_provider**: LLM backend provider - 'openai', 'triton', 'anthropic', 'gemini', or 'stub'
    - **target_platform**: Target SQL platform - 'snowflake', 'bigquery', or 'spark' (default: snowflake)
    """
    # Validate file extension
    if not file.filename.endswith(('.xml', '.xmt')):
        raise HTTPException(status_code=400, detail="File must be an XML or XMT file")

    # Validate flavor
    if flavor not in ["powercenter", "imx"]:
        raise HTTPException(status_code=400, detail="Flavor must be 'powercenter' or 'imx'")

    # Validate llm_provider if provided
    if llm_provider and llm_provider not in ["openai", "triton", "anthropic", "gemini", "stub"]:
        raise HTTPException(
            status_code=400,
            detail="LLM provider must be 'openai', 'triton', 'anthropic', 'gemini', or 'stub'",
        )

    # Validate target_platform
    if target_platform not in ["snowflake", "bigquery", "spark"]:
        raise HTTPException(
            status_code=400,
            detail="Target platform must be 'snowflake', 'bigquery', or 'spark'",
        )

    # Generate unique job ID
    job_id = str(uuid.uuid4())

    # Create temporary directories
    temp_dir = Path(tempfile.gettempdir()) / "inftodbt" / job_id
    temp_dir.mkdir(parents=True, exist_ok=True)

    # Save uploaded file
    xml_path = temp_dir / file.filename
    try:
        with xml_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save uploaded file: {str(e)}")
    finally:
        file.file.close()

    # Create output directory
    output_dir = temp_dir / "output"
    output_dir.mkdir(exist_ok=True)

    try:
        # Run conversion based on flavor
        if flavor == "powercenter":
            result = _run_powercenter(xml_path, output_dir, skip_llm, llm_model, llm_provider, target_platform)
        else:
            result = _run_imx(xml_path, output_dir, skip_llm, llm_model)

        return ConversionResponse(
            job_id=job_id,
            status="success",
            message="Conversion completed successfully",
            metadata_path=result.get("metadata_path"),
            graph_path=result.get("graph_path"),
            models_generated=result.get("models_generated"),
            report_path=result.get("report_path"),
            accuracy_score=result.get("accuracy_score"),
        )

    except Exception as e:
        LOGGER.error("Conversion failed: %s", str(e), exc_info=True)
        raise HTTPException(status_code=500, detail=f"Conversion failed: {str(e)}")


@app.get("/download/{job_id}")
async def download_results(job_id: str):
    """
    Download conversion results as a zip file

    - **job_id**: The job ID returned from the /convert endpoint
    """
    # Locate the job directory
    job_dir = Path(tempfile.gettempdir()) / "inftodbt" / job_id / "output"

    if not job_dir.exists():
        raise HTTPException(status_code=404, detail="Job ID not found or results expired")

    # Create a zip file of the results
    zip_path = Path(tempfile.gettempdir()) / f"{job_id}.zip"

    try:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in job_dir.rglob('*'):
                if file_path.is_file():
                    arcname = file_path.relative_to(job_dir.parent)
                    zipf.write(file_path, arcname)

        return FileResponse(
            path=str(zip_path),
            media_type='application/zip',
            filename=f"conversion_results_{job_id}.zip",
        )

    except Exception as e:
        LOGGER.error("Failed to create zip file: %s", str(e), exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to create download: {str(e)}")


@app.get("/job/{job_id}/models")
async def list_models(job_id: str):
    """
    List all generated model files for a job

    - **job_id**: The job ID returned from the /convert endpoint
    """
    models_dir = Path(tempfile.gettempdir()) / "inftodbt" / job_id / "output" / "models"

    if not models_dir.exists():
        raise HTTPException(status_code=404, detail="Job ID not found or no models generated")

    try:
        models = []
        for file_path in models_dir.glob("*.sql"):
            # Use relative path from output directory (e.g., "models/file.sql")
            relative_path = str(file_path.relative_to(models_dir.parent))
            models.append({
                "name": file_path.name,
                "path": relative_path,
                "size": file_path.stat().st_size
            })

        return {"job_id": job_id, "models": models, "count": len(models)}

    except Exception as e:
        LOGGER.error("Failed to list models: %s", str(e), exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to list models: {str(e)}")


@app.get("/job/{job_id}/file")
async def get_file_content(job_id: str, file_path: str):
    """
    Get the content of a specific file from a job

    - **job_id**: The job ID returned from the /convert endpoint
    - **file_path**: Relative path to the file (e.g., "models/stg_example.sql")
    """
    job_dir = Path(tempfile.gettempdir()) / "inftodbt" / job_id / "output"

    if not job_dir.exists():
        raise HTTPException(status_code=404, detail="Job ID not found")

    # Construct the full path and ensure it's within the job directory (security)
    full_path = (job_dir / file_path).resolve()

    if not str(full_path).startswith(str(job_dir.resolve())):
        raise HTTPException(status_code=403, detail="Access denied")

    if not full_path.exists() or not full_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    try:
        content = full_path.read_text(encoding="utf-8")
        return {
            "job_id": job_id,
            "file_path": file_path,
            "content": content,
            "size": full_path.stat().st_size
        }

    except Exception as e:
        LOGGER.error("Failed to read file: %s", str(e), exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to read file: {str(e)}")


@app.delete("/cleanup/{job_id}")
async def cleanup_job(job_id: str, background_tasks: BackgroundTasks):
    """
    Clean up temporary files for a job

    - **job_id**: The job ID to clean up
    """
    job_dir = Path(tempfile.gettempdir()) / "inftodbt" / job_id
    zip_path = Path(tempfile.gettempdir()) / f"{job_id}.zip"

    def cleanup():
        try:
            if job_dir.exists():
                shutil.rmtree(job_dir)
            if zip_path.exists():
                zip_path.unlink()
        except Exception as e:
            LOGGER.error("Cleanup failed: %s", str(e))

    background_tasks.add_task(cleanup)

    return {"status": "cleanup scheduled", "job_id": job_id}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
