from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any
import xml.etree.ElementTree as ET


def convert_powercenter_to_json(xml_path: Path, output_dir: Path) -> Path:
    """Parse a PowerCenter export (XMI/XMT) and persist a compact JSON IR."""

    tree = ET.parse(xml_path)
    root = tree.getroot()

    def _collect(tag: str) -> list[Dict[str, Any]]:
        nodes: list[Dict[str, Any]] = []
        for elem in root.iter(tag):
            record = {k.lower(): v for k, v in elem.attrib.items()}
            # Keep a snapshot of child text if relevant
            if elem.text and elem.text.strip():
                record["text"] = elem.text.strip()
            nodes.append(record)
        return nodes

    # Collect transformations with their fields and attributes
    transformations = []

    # Collect regular TRANSFORMATION elements
    for trans_elem in root.iter("TRANSFORMATION"):
        trans = {k.lower(): v for k, v in trans_elem.attrib.items()}

        # Collect transformation fields
        fields = []
        for field_elem in trans_elem.findall("TRANSFORMFIELD"):
            field = {k.lower(): v for k, v in field_elem.attrib.items()}
            fields.append(field)
        if fields:
            trans["fields"] = fields

        # Collect table attributes (for lookups, aggregators, etc.)
        attributes = {}
        for attr_elem in trans_elem.findall("TABLEATTRIBUTE"):
            attr_name = attr_elem.get("NAME")
            attr_value = attr_elem.get("VALUE")
            if attr_name and attr_value:
                attributes[attr_name] = attr_value

        # Collect metadata extensions (for Custom Transformations like SQL Transform)
        for meta_elem in trans_elem.findall("METADATAEXTENSION"):
            attr_name = meta_elem.get("NAME")
            attr_value = meta_elem.get("VALUE")
            if attr_name and attr_value:
                attributes[attr_name] = attr_value

        if attributes:
            trans["attributes"] = attributes

        transformations.append(trans)

    # Collect SOURCEQUAL elements (Source Qualifiers)
    for sq_elem in root.iter("SOURCEQUAL"):
        trans = {k.lower(): v for k, v in sq_elem.attrib.items()}
        # Set type to "Source Qualifier" if not already set
        if "type" not in trans:
            trans["type"] = "Source Qualifier"

        # Collect transformation fields
        fields = []
        for field_elem in sq_elem.findall("TRANSFORMFIELD"):
            field = {k.lower(): v for k, v in field_elem.attrib.items()}
            fields.append(field)
        if fields:
            trans["fields"] = fields

        # Collect table attributes
        attributes = {}
        for attr_elem in sq_elem.findall("TABLEATTRIBUTE"):
            attr_name = attr_elem.get("NAME")
            attr_value = attr_elem.get("VALUE")
            if attr_name and attr_value:
                attributes[attr_name] = attr_value

        if attributes:
            trans["attributes"] = attributes

        transformations.append(trans)

    connectors = _collect("CONNECTOR")
    sources = _collect("SOURCE")
    targets = _collect("TARGET")

    payload: Dict[str, Any] = {
        "format": "powercenter",
        "source_path": str(xml_path.resolve()),
        "transformations": transformations,
        "connectors": connectors,
        "sources": sources,
        "targets": targets,
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{xml_path.stem}_powercenter.json"
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return json_path
