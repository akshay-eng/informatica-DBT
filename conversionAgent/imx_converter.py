from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any
import xml.etree.ElementTree as ET


def _clean_tag(tag: str) -> str:
    if "}" in tag:
        return tag.split("}", 1)[1]
    return tag


def convert_imx_to_json(xml_path: Path, output_dir: Path) -> Path:
    """Parse an Informatica Intelligent Data Management Cloud (IMX) export to JSON."""

    tree = ET.parse(xml_path)
    root = tree.getroot()

    entries: Dict[str, list[Dict[str, Any]]] = {}

    for elem in root.iter():
        tag = _clean_tag(elem.tag).lower()
        record = {f"@{_clean_tag(k).lower()}": v for k, v in elem.attrib.items()}
        children = list(elem)
        if children:
            # we only record leaf-level attributes; structural info is captured elsewhere
            pass
        else:
            if elem.text and elem.text.strip():
                record["text"] = elem.text.strip()
        entries.setdefault(tag, []).append(record)

    payload: Dict[str, Any] = {
        "format": "imx",
        "source_path": str(xml_path.resolve()),
        "elements": entries,
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{xml_path.stem}_imx.json"
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return json_path
