from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any


def build_powercenter_graph(json_path: Path, output_dir: Path) -> Path:
    """Generate a lightweight graph representation from the PowerCenter JSON IR."""

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    transformations = payload.get("transformations", [])
    connectors = payload.get("connectors", [])

    nodes = []
    node_lookup: Dict[str, Dict[str, Any]] = {}
    for trans in transformations:
        name = trans.get("name") or trans.get("transformation_name") or "unknown"
        node = {
            "id": name,
            "type": trans.get("type"),
            "attributes": trans,
        }
        node_lookup[name] = node
        nodes.append(node)

    edges = []
    for conn in connectors:
        source = conn.get("frominstance") or conn.get("from_instance")
        target = conn.get("toinstance") or conn.get("to_instance")
        if not source or not target:
            continue
        edges.append(
            {
                "source": source,
                "target": target,
                "from_field": conn.get("fromfield") or conn.get("from_field"),
                "to_field": conn.get("tofield") or conn.get("to_field"),
            }
        )

    graph = {
        "format": "powercenter",
        "nodes": nodes,
        "edges": edges,
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    graph_path = output_dir / f"{json_path.stem}_graph.json"
    graph_path.write_text(json.dumps(graph, indent=2, sort_keys=True), encoding="utf-8")
    return graph_path
