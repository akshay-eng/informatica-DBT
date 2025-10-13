from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Any, Optional

from .powercenter_llm import PowercenterLLMClient


@dataclass
class ModelSpec:
    name: str
    layer: str  # staging|intermediate|marts
    context: Dict[str, Any]
    template: Optional[str] = None


def _slug(value: Optional[str]) -> str:
    if not value:
        return ""
    normalized = value.lower().replace(".", "_")
    return "_".join(part for part in normalized.split("_") if part)


def plan_models(json_path: Path, graph_path: Path) -> List[ModelSpec]:
    """Derive a high-level model plan from the PowerCenter JSON and graph."""

    metadata = json.loads(json_path.read_text(encoding="utf-8"))
    graph = json.loads(graph_path.read_text(encoding="utf-8"))

    specs: List[ModelSpec] = []

    # Staging per source definition
    for source in metadata.get("sources", []):
        name = source.get("name") or source.get("source_name") or "source"
        model_name = f"stg_{_slug(name)}" or "stg_source"
        context = {"source": source, "graph": graph}
        template = _build_template_staging(context)
        specs.append(ModelSpec(name=model_name, layer="staging", context=context, template=template))

    # Intermediate models per transformation node
    # Include ALL transformation types that perform business logic
    SUPPORTED_TRANSFORMATION_TYPES = {
        "expression", "aggregator", "filter", "joiner", "lookup", "lookup procedure",
        "router", "sorter", "rank", "union", "normalizer", "sequence generator",
        "update strategy", "source qualifier", "custom transformation", "sql transformation",
        "stored procedure", "external procedure", "java transformation", "transaction control"
    }

    for node in graph.get("nodes", []):
        attributes = node.get("attributes", {})
        trans_type = (attributes.get("type") or attributes.get("transformation_type") or "").lower()

        # Generate intermediate models for all supported transformation types
        if trans_type in SUPPORTED_TRANSFORMATION_TYPES:
            model_name = f"int_{_slug(node.get('id', 'node'))}"
            context = {
                "transformation": attributes,
                "graph": graph,
                "node_id": node.get("id"),
            }
            template = _build_template_intermediate(context)
            specs.append(ModelSpec(name=model_name, layer="intermediate", context=context, template=template))

    # Marts per target table
    for target in metadata.get("targets", []):
        name = target.get("name") or target.get("target_name") or "target"
        model_name = f"mart_{_slug(name)}"
        context = {
            "target": target,
            "graph": graph,
        }
        template = _build_template_mart(context)
        specs.append(ModelSpec(name=model_name, layer="marts", context=context, template=template))

    return specs


def _build_template_staging(context: Dict[str, Any]) -> str:
    source = context.get("source", {})
    raw_name = source.get("name") or source.get("source_name") or "SOURCE"
    slug = _slug(str(raw_name)) or "source"

    return (
        f"-- Source: {raw_name}\n"
        "-- TODO: confirm column list and apply basic cleaning if required.\n"
        "select\n"
        "    *\n"
        f"from {{{{ source('raw_powercenter', '{slug}') }}}}\n"
        "-- TODO: add filters/transformations if needed."
    )


def _build_template_intermediate(context: Dict[str, Any]) -> str:
    transformation = context.get("transformation", {})
    graph = context.get("graph", {})
    node_id = context.get("node_id")

    t_name = transformation.get("name") or transformation.get("transformation_name") or "TRANSFORMATION"
    t_type = transformation.get("type") or transformation.get("transformation_type") or "UNKNOWN"

    upstreams = _infer_upstream_models(node_id, graph)

    if not upstreams:
        # No upstream found, let LLM figure it out
        return (
            f"-- Transformation: {t_name} (type: {t_type})\n"
            "-- TODO: replace the placeholder logic below with the actual expression/lookup logic.\n"
            "WITH upstream_1 AS (\n"
            "    SELECT * FROM {{ ref('TODO_UPSTREAM_MODEL') }}\n"
            ")\n"
            "SELECT\n"
            "    *\n"
            "FROM upstream_1\n"
            "-- TODO: add JOINs/expressions/lookups to match PowerCenter transformation."
        )

    # Build WITH clauses for upstream models
    with_clauses = []
    for i, upstream in enumerate(upstreams, 1):
        model_ref = upstream.get("model", "TODO_UPSTREAM_MODEL")
        with_clauses.append(f"    SELECT * FROM {{{{ ref('{model_ref}') }}}}")

    cte_section = "WITH " + ",\n".join([
        f"upstream_{i} AS (\n{clause}\n)"
        for i, clause in enumerate(with_clauses, 1)
    ]) if with_clauses else ""

    return (
        f"-- Transformation: {t_name} (type: {t_type})\n"
        "-- TODO: replace the placeholder logic below with the actual expression/lookup logic.\n"
        f"{cte_section}\n" if cte_section else "" +
        "SELECT\n"
        "    *\n"
        f"FROM upstream_1\n"
        "-- TODO: add JOINs/expressions/lookups to match PowerCenter transformation."
    )


def _build_template_mart(context: Dict[str, Any]) -> str:
    target = context.get("target", {})
    graph = context.get("graph", {})

    t_name = target.get("name") or target.get("target_name") or "TARGET"

    parents = _infer_target_parents(t_name, graph)

    if not parents:
        # No upstream found
        return (
            f"-- Target: {t_name}\n"
            "-- TODO: ensure columns and business rules match the PowerCenter target.\n"
            "SELECT\n"
            "    *\n"
            "FROM {{ ref('TODO_INTERMEDIATE_MODEL') }}\n"
            "-- TODO: add additional joins/aggregations as needed."
        )

    base = parents[0]
    model_ref = base.get("model", "TODO_INTERMEDIATE_MODEL")

    return (
        f"-- Target: {t_name}\n"
        "-- TODO: ensure columns and business rules match the PowerCenter target.\n"
        "SELECT\n"
        "    *\n"
        f"FROM {{{{ ref('{model_ref}') }}}}\n"
        "-- TODO: add additional joins/aggregations as needed."
    )


def _infer_upstream_models(node_id: Optional[str], graph: Dict[str, Any]) -> List[Dict[str, Any]]:
    if not node_id:
        return []

    target_slug = _slug(node_id)
    upstream_map: Dict[str, Dict[str, Any]] = {}

    for edge in graph.get("edges", []):
        if _slug(edge.get("target")) != target_slug:
            continue
        source = edge.get("source") or edge.get("from_instance")
        if not source:
            continue
        slug_source = _slug(source) or f"src_{len(upstream_map) + 1}"
        entry = upstream_map.get(slug_source)
        if entry is None:
            entry = {
                "alias": slug_source,
                "model": _map_node_to_model(source) or "TODO_UPSTREAM_MODEL",
                "raw": source,
                "conditions": [],
            }
            upstream_map[slug_source] = entry
        entry["conditions"].append(
            {
                "from_field": edge.get("from_field"),
                "to_field": edge.get("to_field"),
            }
        )

    return list(upstream_map.values())


def _infer_target_parents(target_name: str, graph: Dict[str, Any]) -> List[Dict[str, Any]]:
    target_slug = _slug(target_name)
    parents: Dict[str, Dict[str, Any]] = {}

    for edge in graph.get("edges", []):
        edge_target = edge.get("target") or ""
        # Match if edge target slug contains the target name (handles tgt_CLIENT_INS -> CLIENT)
        if not (target_slug in _slug(edge_target) or _slug(edge_target).endswith(f"_{target_slug}")):
            continue
        source = edge.get("source") or edge.get("from_instance")
        if not source:
            continue
        slug_source = _slug(source) or f"src_{len(parents) + 1}"
        entry = parents.get(slug_source)
        if entry is None:
            entry = {
                "alias": slug_source,
                "model": _map_node_to_model(source) or "TODO_INTERMEDIATE_MODEL",
                "raw": source,
                "conditions": [],
            }
            parents[slug_source] = entry
        entry["conditions"].append(
            {
                "from_field": edge.get("from_field"),
                "to_field": edge.get("to_field"),
            }
        )

    return list(parents.values())


def _map_node_to_model(node_name: Optional[str]) -> Optional[str]:
    if not node_name:
        return None
    slug = _slug(node_name)
    lowered = node_name.lower()

    if lowered.startswith("stg_"):
        return lowered

    # Source Qualifier (sq_) or Source Definition (sc_) map to staging models
    if lowered.startswith("sq_") or lowered.startswith("sc_"):
        suffix = node_name.split("_", 1)[-1] if "_" in node_name else node_name
        return f"stg_{_slug(suffix)}"

    if lowered.startswith("tgt_"):
        return f"mart_{slug}" if slug else f"mart_{lowered}"

    return f"int_{slug}" if slug else f"int_{lowered}"



def generate_models(
    specs: List[ModelSpec],
    llm_client: PowercenterLLMClient,
    output_dir: Path,
) -> List[Path]:
    """Call the PowerCenter LLM for each model spec and persist the SQL files."""

    output_dir.mkdir(parents=True, exist_ok=True)
    generated: List[Path] = []

    for spec in specs:
        template = spec.template or ""
        header = f"-- Layer: {spec.layer}\n"
        model_path = output_dir / f"{spec.name}.sql"

        # Write deterministic TODO template first
        model_path.write_text(header + template + "\n", encoding="utf-8")

        context = dict(spec.context)
        context["template"] = template

        payload = _build_prompt_payload(spec.layer, spec.name, context, template)
        response = llm_client.generate_sql(spec.name, template, payload)
        sql_text = response.get("sql", "").strip()
        notes = response.get("notes", "")
        if sql_text and sql_text.strip() and sql_text != template:
            suggestion = (
                "\n-- LLM SUGGESTION START\n"
                + sql_text.strip()
                + "\n-- LLM SUGGESTION END\n"
            )
            content = header + template + suggestion
            if notes:
                content += f"-- LLM NOTES: {notes}\n"
            model_path.write_text(content, encoding="utf-8")
        generated.append(model_path)

    return generated


def _build_prompt_payload(layer: str, model_name: str, context: Dict[str, Any], template: str) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "model_name": model_name,
        "layer": layer,
        "template": template,
    }

    if layer == "staging":
        source = context.get("source", {})
        payload.update(
            {
                "source_name": source.get("name") or source.get("source_name"),
                "columns": [c.get("name") for c in source.get("columns", []) if isinstance(c, dict)],
            }
        )
        return payload

    if layer == "intermediate":
        transformation = context.get("transformation", {})
        graph = context.get("graph", {})
        node_id = context.get("node_id")
        payload.update(
            {
                "transformation": {
                    "name": transformation.get("name") or transformation.get("transformation_name"),
                    "type": transformation.get("type") or transformation.get("transformation_type"),
                    "description": transformation.get("description"),
                    "fields": transformation.get("fields", []),
                    "attributes": transformation.get("attributes", {}),
                },
                "upstream_models": _infer_upstream_models(node_id, graph),
            }
        )
        return payload

    # marts
    target = context.get("target", {})
    graph = context.get("graph", {})
    payload.update(
        {
            "target": {
                "name": target.get("name") or target.get("target_name"),
                "description": target.get("description"),
                "fields": target.get("fields", []),
            },
            "upstream_models": _infer_target_parents(target.get("name") or target.get("target_name", ""), graph),
        }
    )
    return payload
