from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any


def build_imx_graph(json_path: Path, output_dir: Path) -> Path:
    """Create a structural graph for IMX metadata."""

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    elements: Dict[str, list[Dict[str, Any]]] = payload.get("elements", {})

    nodes = []
    edges = []

    for tag, records in elements.items():
        for idx, record in enumerate(records):
            node_id = f"{tag}:{idx}"
            nodes.append({"id": node_id, "tag": tag, "attributes": record})

            parent = record.get("@parent")
            child = record.get("@child")
            if parent and child:
                edges.append({
                    "source": f"{parent}",
                    "target": f"{child}",
                    "via": tag,
                })

    graph = {
        "format": "imx",
        "nodes": nodes,
        "edges": edges,
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    graph_path = output_dir / f"{json_path.stem}_graph.json"
    graph_path.write_text(json.dumps(graph, indent=2, sort_keys=True), encoding="utf-8")
    return graph_path
