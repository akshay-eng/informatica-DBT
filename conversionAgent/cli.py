from __future__ import annotations
import argparse
import logging
from pathlib import Path
from typing import Optional

from .powercenter_converter import convert_powercenter_to_json
from .imx_converter import convert_imx_to_json
from .powercenter_graph import build_powercenter_graph
from .imx_graph import build_imx_graph
from .powercenter_llm import PowercenterLLMClient
from .imx_llm import ImxLLMClient
from .powercenter_planner import plan_models as plan_powercenter_models, generate_models as generate_powercenter_models
from .powercenter_report_generator import generate_powercenter_report
from .imx_planner import plan_models as plan_imx_models, generate_models as generate_imx_models

LOGGER = logging.getLogger(__name__)

def _ensure_dirs(base_dir: Path) -> tuple[Path, Path, Path]:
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
) -> None:
    metadata_dir, graph_dir, models_dir = _ensure_dirs(output_dir)

    json_path = convert_powercenter_to_json(xml_path, metadata_dir)
    graph_path = build_powercenter_graph(json_path, graph_dir)
    LOGGER.info("PowerCenter metadata saved to %s", json_path)
    LOGGER.info("PowerCenter graph saved to %s", graph_path)

    if skip_llm:
        LOGGER.info("Skipping LLM generation as requested")
        return

    specs = plan_powercenter_models(json_path, graph_path)
    client = PowercenterLLMClient(model=llm_model, provider=llm_provider)
    generated = generate_powercenter_models(specs, client, models_dir)
    LOGGER.info("Generated %d PowerCenter-derived dbt models", len(generated))

    report_path = output_dir / "reports" / f"{xml_path.stem}_powercenter_report.md"
    generate_powercenter_report(xml_path, models_dir, report_path)
    LOGGER.info("PowerCenter report saved to %s", report_path)


def _run_imx(
    xml_path: Path,
    output_dir: Path,
    skip_llm: bool,
    llm_model: Optional[str],
) -> None:
    metadata_dir, graph_dir, models_dir = _ensure_dirs(output_dir)

    json_path = convert_imx_to_json(xml_path, metadata_dir)
    graph_path = build_imx_graph(json_path, graph_dir)
    LOGGER.info("IMX metadata saved to %s", json_path)
    LOGGER.info("IMX graph saved to %s", graph_path)

    if skip_llm:
        LOGGER.info("Skipping LLM generation as requested")
        return

    specs = plan_imx_models(json_path, graph_path)
    client = ImxLLMClient(model=llm_model)
    generated = generate_imx_models(specs, client, models_dir)
    LOGGER.info("Generated %d IMX-derived dbt models", len(generated))


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Convert Informatica exports into metadata, graphs, and optional dbt models",
    )
    parser.add_argument("xml", type=Path, help="Path to Informatica export XML")
    parser.add_argument("--out", type=Path, default=Path("generated"), help="Output directory")
    parser.add_argument(
        "--flavor",
        choices=["powercenter", "imx"],
        default="powercenter",
        help="Type of export to process (default: powercenter)",
    )
    parser.add_argument(
        "--skip-llm",
        action="store_true",
        help="Convert and build graphs only (no model generation)",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Override the LLM model identifier",
    )
    parser.add_argument(
        "--llm-provider",
        choices=["openai", "triton", "stub"],
        default=None,
        help=(
            "Override the LLM backend for SQL suggestions (default derives from"
            " POWERCENTER_LLM_PROVIDER env or falls back to OpenAI)."
        ),
    )

    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    if args.flavor == "powercenter":
        _run_powercenter(args.xml, args.out, args.skip_llm, args.model, args.llm_provider)
    else:
        _run_imx(args.xml, args.out, args.skip_llm, args.model)


if __name__ == "__main__":
    main()
