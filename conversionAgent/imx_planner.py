from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Any, List

from .imx_llm import ImxLLMClient


@dataclass
class ModelSpec:
    name: str
    layer: str
    context: Dict[str, Any]


def _slug(value: str) -> str:
    return "_".join(part for part in value.lower().replace(".", "_").split("_") if part)


def plan_models(json_path: Path, graph_path: Path) -> List[ModelSpec]:
    metadata = json.loads(json_path.read_text(encoding="utf-8"))
    graph = json.loads(graph_path.read_text(encoding="utf-8"))

    elements = metadata.get("elements", {})
    specs: List[ModelSpec] = []

    # Use datasets/entities as staging anchors
    for tag in ("dataset", "source", "table"):
        for record in elements.get(tag, []):
            name = record.get("@name") or record.get("text") or tag
            model_name = f"stg_{_slug(name)}" or f"stg_{tag}"
            specs.append(
                ModelSpec(
                    name=model_name,
                    layer="staging",
                    context={"element": record, "graph": graph},
                )
            )

    # Intermediate nodes from graph relationships
    for node in graph.get("nodes", []):
        tag = node.get("tag", "")
        if tag in {"transformation", "mapping", "step"}:
            model_name = f"int_{_slug(node.get('id', tag))}"
            specs.append(
                ModelSpec(
                    name=model_name,
                    layer="intermediate",
                    context={"node": node, "graph": graph},
                )
            )

    # Mart-level outputs from elements labelled target/mart
    for tag in ("target", "mart", "output"):
        for record in elements.get(tag, []):
            name = record.get("@name") or record.get("text") or tag
            model_name = f"mart_{_slug(name)}"
            specs.append(
                ModelSpec(
                    name=model_name,
                    layer="marts",
                    context={"element": record, "graph": graph},
                )
            )

    return specs


def generate_models(
    specs: List[ModelSpec],
    llm_client: ImxLLMClient,
    output_dir: Path,
) -> List[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    generated: List[Path] = []

    for spec in specs:
        response = llm_client.generate_sql(spec.name, spec.context)
        sql_text = response.get("sql", "").strip()
        if not sql_text:
            continue
        header = f"-- Layer: {spec.layer}\n"
        model_path = output_dir / f"{spec.name}.sql"
        model_path.write_text(header + sql_text + "\n", encoding="utf-8")
        generated.append(model_path)

    return generated
