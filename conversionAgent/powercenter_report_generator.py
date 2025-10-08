#!/usr/bin/env python3
"""Generate a summary report for PowerCenter to dbt conversions."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class NamedEntity:
    name: str
    raw_name: str


@dataclass(frozen=True)
class TransformationEntity:
    name: str
    type: str
    slug: str


def _slug(value: Optional[str]) -> str:
    if not value:
        return ""
    normalized = value.lower().replace(".", "_")
    parts = [part for part in normalized.split("_") if part]
    return "_".join(parts)


def _collect_named_entities(elements: Iterable[ET.Element], *keys: str) -> list[NamedEntity]:
    entities: list[NamedEntity] = []
    seen: set[str] = set()
    for elem in elements:
        raw_name = next((elem.get(key) for key in keys if elem.get(key)), "")
        name = raw_name.strip() if raw_name else ""
        if name and name not in seen:
            entities.append(NamedEntity(name=name, raw_name=name))
            seen.add(name)
    return entities


def _collect_transformations(root: ET.Element) -> list[TransformationEntity]:
    transformations: list[TransformationEntity] = []
    seen: set[str] = set()
    for elem in root.iter("TRANSFORMATION"):
        name = elem.get("NAME") or elem.get("TRANSFORMATION_NAME") or ""
        name = name.strip() if name else ""
        trans_type = elem.get("TYPE") or elem.get("TRANSFORMATION_TYPE") or ""
        slug = _slug(name)
        key = (name, trans_type)
        if name and key not in seen:
            transformations.append(TransformationEntity(name=name, type=trans_type or "UNKNOWN", slug=slug))
            seen.add(key)
    return transformations


def parse_powercenter_xml(xml_path: Path) -> tuple[list[NamedEntity], list[NamedEntity], list[TransformationEntity]]:
    tree = ET.parse(xml_path)
    root = tree.getroot()

    sources = _collect_named_entities(root.iter("SOURCE"), "NAME", "SOURCE_NAME")
    targets = _collect_named_entities(root.iter("TARGET"), "NAME", "TARGET_NAME")
    transformations = _collect_transformations(root)

    return sources, targets, transformations


def categorize_models(models_dir: Path) -> dict[str, list[Path]]:
    categories = {"sources": [], "transformations": [], "targets": []}
    for path in sorted(models_dir.glob("*.sql")):
        stem = path.stem
        if stem.startswith("stg_"):
            categories["sources"].append(path)
        elif stem.startswith("int_"):
            categories["transformations"].append(path)
        elif stem.startswith("mart_"):
            categories["targets"].append(path)
    return categories


def match_transformation_models(
    transformations: list[TransformationEntity],
    model_paths: Iterable[Path],
) -> tuple[list[tuple[TransformationEntity, Path]], list[TransformationEntity]]:
    by_slug = {path.stem.replace("int_", "", 1): path for path in model_paths if path.stem.startswith("int_")}
    matched: list[tuple[TransformationEntity, Path]] = []
    missing: list[TransformationEntity] = []

    for transformation in transformations:
        if not transformation.slug:
            missing.append(transformation)
            continue
        model_path = by_slug.get(transformation.slug)
        if model_path:
            matched.append((transformation, model_path))
        else:
            missing.append(transformation)

    return matched, missing


def build_report(
    xml_path: Path,
    models_dir: Path,
    sources: list[NamedEntity],
    targets: list[NamedEntity],
    transformations: list[TransformationEntity],
    model_categories: dict[str, list[Path]],
    matched_transformations: list[tuple[TransformationEntity, Path]],
    missing_transformations: list[TransformationEntity],
) -> str:
    lines: list[str] = []
    lines.append(f"# PowerCenter Conversion Report for `{xml_path.name}`")
    lines.append("")

    lines.append("## XML Assets")
    lines.append(f"- Sources: **{len(sources)}**")
    lines.append(f"- Targets: **{len(targets)}**")
    lines.append(f"- Transformations: **{len(transformations)}**")
    lines.append("")

    lines.append("## dbt Models")
    lines.append(f"- Source models (`stg_`): **{len(model_categories['sources'])}**")
    lines.append(f"- Transformation models (`int_`): **{len(model_categories['transformations'])}**")
    lines.append(f"- Target models (`mart_`): **{len(model_categories['targets'])}**")
    lines.append("")

    lines.append("## Transformation Mappings")
    if matched_transformations:
        for transformation, path in matched_transformations:
            lines.append(
                f"- **{transformation.name}** _(type: {transformation.type})_ → `{path}`"
            )
    else:
        lines.append("- _None_")

    if missing_transformations:
        lines.append("")
        lines.append("## Transformations Without Generated dbt Models")
        for transformation in missing_transformations:
            label = transformation.name or "<unnamed>"
            lines.append(f"- **{label}** _(type: {transformation.type})_")

    lines.append("")
    lines.append(f"**Models directory inspected:** `{models_dir}`")

    return "\n".join(lines)


def generate_powercenter_report(
    xml_path: Path,
    models_dir: Path,
    output_path: Optional[Path] = None,
) -> str:
    """Build the PowerCenter conversion report and optionally persist it."""

    sources, targets, transformations = parse_powercenter_xml(xml_path)
    model_categories = categorize_models(models_dir)
    matched, missing = match_transformation_models(transformations, model_categories["transformations"])
    report_text = build_report(
        xml_path,
        models_dir,
        sources,
        targets,
        transformations,
        model_categories,
        matched,
        missing,
    )

    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(report_text, encoding="utf-8")

    return report_text


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a PowerCenter conversion report without LLM calls.")
    parser.add_argument("xml", type=Path, help="Path to the source PowerCenter XML export")
    parser.add_argument("models", type=Path, help="Path to the generated dbt models directory")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional path to write the report instead of printing to stdout",
    )

    args = parser.parse_args()

    if not args.xml.exists():
        parser.error(f"XML file not found: {args.xml}")
    if not args.models.exists():
        parser.error(f"Models directory not found: {args.models}")

    report_text = generate_powercenter_report(args.xml, args.models, args.output)

    if args.output is None:
        print(report_text)


if __name__ == "__main__":
    main()
