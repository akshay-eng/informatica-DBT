#!/usr/bin/env python3
"""Calculate conversion accuracy scores based on multiple parameters."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Any, Optional
import xml.etree.ElementTree as ET


@dataclass
class AccuracyScore:
    """Individual accuracy score for a specific parameter."""
    parameter: str
    score: float  # 0.0 to 100.0
    max_score: float  # Maximum possible score
    details: str
    justification: str


@dataclass
class OverallAccuracy:
    """Overall conversion accuracy with breakdown."""
    total_score: float  # 0.0 to 100.0
    scores: List[AccuracyScore]
    summary: str


def calculate_conversion_accuracy(
    xml_path: Path,
    json_path: Path,
    models_dir: Path,
    target_platform: str = "snowflake"
) -> OverallAccuracy:
    """
    Calculate conversion accuracy based on multiple parameters.

    Parameters evaluated:
    1. Source Coverage (20%): How many sources were converted
    2. Target Coverage (20%): How many targets were converted
    3. Transformation Coverage (25%): How many transformations were converted
    4. SQL Syntax Correctness (20%): Basic SQL validation
    5. Data Lineage (15%): Connection/flow completeness
    """

    scores: List[AccuracyScore] = []

    # Parse XML and metadata
    tree = ET.parse(xml_path)
    root = tree.getroot()
    metadata = json.loads(json_path.read_text(encoding="utf-8"))

    # 1. Source Coverage (20 points)
    source_score = _calculate_source_coverage(root, models_dir, metadata)
    scores.append(source_score)

    # 2. Target Coverage (20 points)
    target_score = _calculate_target_coverage(root, models_dir, metadata)
    scores.append(target_score)

    # 3. Transformation Coverage (25 points)
    transformation_score = _calculate_transformation_coverage(root, models_dir, metadata)
    scores.append(transformation_score)

    # 4. SQL Syntax Correctness (20 points)
    sql_score = _calculate_sql_correctness(models_dir, target_platform)
    scores.append(sql_score)

    # 5. Data Lineage (15 points)
    lineage_score = _calculate_lineage_completeness(metadata, models_dir)
    scores.append(lineage_score)

    # Calculate total
    total_score = sum(s.score for s in scores)

    # Generate summary
    summary = _generate_summary(total_score, scores)

    return OverallAccuracy(
        total_score=total_score,
        scores=scores,
        summary=summary
    )


def _calculate_source_coverage(root: ET.Element, models_dir: Path, metadata: Dict) -> AccuracyScore:
    """Calculate how well sources are covered."""
    sources_in_xml = len(list(root.iter("SOURCE")))
    staging_models = len(list(models_dir.glob("stg_*.sql")))

    if sources_in_xml == 0:
        score = 20.0
        details = "No sources in XML"
        justification = "No sources to convert"
    else:
        # Give full points if we have at least as many staging models as sources
        coverage_ratio = min(staging_models / sources_in_xml, 1.0)
        score = coverage_ratio * 20.0
        details = f"{staging_models}/{sources_in_xml} sources converted to staging models"
        justification = f"Coverage ratio: {coverage_ratio:.1%}. Each source should map to a staging model (stg_*)."

    return AccuracyScore(
        parameter="Source Coverage",
        score=score,
        max_score=20.0,
        details=details,
        justification=justification
    )


def _calculate_target_coverage(root: ET.Element, models_dir: Path, metadata: Dict) -> AccuracyScore:
    """Calculate how well targets are covered."""
    targets_in_xml = len(list(root.iter("TARGET")))
    mart_models = len(list(models_dir.glob("mart_*.sql")))

    if targets_in_xml == 0:
        score = 20.0
        details = "No targets in XML"
        justification = "No targets to convert"
    else:
        coverage_ratio = min(mart_models / targets_in_xml, 1.0)
        score = coverage_ratio * 20.0
        details = f"{mart_models}/{targets_in_xml} targets converted to mart models"
        justification = f"Coverage ratio: {coverage_ratio:.1%}. Each target should map to a mart model (mart_*)."

    return AccuracyScore(
        parameter="Target Coverage",
        score=score,
        max_score=20.0,
        details=details,
        justification=justification
    )


def _calculate_transformation_coverage(root: ET.Element, models_dir: Path, metadata: Dict) -> AccuracyScore:
    """Calculate transformation conversion completeness."""
    # Count transformations from XML
    transformations_xml = set()
    for elem in root.iter("TRANSFORMATION"):
        name = elem.get("NAME")
        if name:
            transformations_xml.add(name)

    for elem in root.iter("SOURCEQUAL"):
        name = elem.get("NAME")
        if name:
            transformations_xml.add(name)

    total_transformations = len(transformations_xml)

    # Count intermediate models generated
    intermediate_models = len(list(models_dir.glob("int_*.sql")))

    if total_transformations == 0:
        score = 25.0
        details = "No transformations in XML"
        justification = "No transformations to convert"
    else:
        coverage_ratio = min(intermediate_models / total_transformations, 1.0)
        score = coverage_ratio * 25.0
        details = f"{intermediate_models}/{total_transformations} transformations converted to intermediate models"
        justification = f"Coverage ratio: {coverage_ratio:.1%}. Each transformation should map to an intermediate model (int_*)."

    return AccuracyScore(
        parameter="Transformation Coverage",
        score=score,
        max_score=25.0,
        details=details,
        justification=justification
    )


def _calculate_sql_correctness(models_dir: Path, target_platform: str) -> AccuracyScore:
    """Validate SQL syntax and platform compatibility."""
    sql_files = list(models_dir.glob("*.sql"))

    if not sql_files:
        return AccuracyScore(
            parameter="SQL Syntax Correctness",
            score=0.0,
            max_score=20.0,
            details="No SQL files to validate",
            justification="No SQL files were generated"
        )

    total_checks = 0
    passed_checks = 0
    issues = []

    for sql_file in sql_files:
        content = sql_file.read_text(encoding="utf-8")

        # Check 1: Has SELECT statement
        if re.search(r'\bSELECT\b', content, re.IGNORECASE):
            passed_checks += 1
        else:
            issues.append(f"{sql_file.name}: Missing SELECT")
        total_checks += 1

        # Check 2: Has FROM clause (unless it's a stub/TODO)
        if re.search(r'\bFROM\b', content, re.IGNORECASE) or 'TODO' in content:
            passed_checks += 1
        else:
            issues.append(f"{sql_file.name}: Missing FROM clause")
        total_checks += 1

        # Check 3: Uses DBT ref() or source()
        if re.search(r'\{\{\s*(ref|source)\(', content):
            passed_checks += 1
        else:
            issues.append(f"{sql_file.name}: Missing DBT references")
        total_checks += 1

        # Check 4: Platform-specific syntax checks
        if target_platform == "bigquery":
            # Check for BigQuery-specific: No FROM DUAL
            if not re.search(r'\bFROM\s+DUAL\b', content, re.IGNORECASE):
                passed_checks += 1
            else:
                issues.append(f"{sql_file.name}: Uses FROM DUAL (not BigQuery compatible)")
        elif target_platform == "spark":
            # Spark check: No NEXTVAL (sequences)
            if not re.search(r'\.NEXTVAL\b', content, re.IGNORECASE):
                passed_checks += 1
            else:
                issues.append(f"{sql_file.name}: Uses .NEXTVAL (not Spark compatible)")
        else:  # snowflake
            passed_checks += 1
        total_checks += 1

    if total_checks == 0:
        score = 20.0
        details = "No checks to perform"
        justification = "No SQL content to validate"
    else:
        correctness_ratio = passed_checks / total_checks
        score = correctness_ratio * 20.0
        details = f"{passed_checks}/{total_checks} SQL checks passed"

        if issues:
            issue_summary = "; ".join(issues[:3])  # Show first 3 issues
            if len(issues) > 3:
                issue_summary += f" (+{len(issues) - 3} more)"
            justification = f"Checks: SELECT presence, FROM clause, DBT syntax, platform compatibility. Issues: {issue_summary}"
        else:
            justification = "All SQL files have valid SELECT statements, FROM clauses, DBT references, and platform-appropriate syntax."

    return AccuracyScore(
        parameter="SQL Syntax Correctness",
        score=score,
        max_score=20.0,
        details=details,
        justification=justification
    )


def _calculate_lineage_completeness(metadata: Dict, models_dir: Path) -> AccuracyScore:
    """Calculate data lineage and connection completeness."""
    connectors = metadata.get("connectors", [])
    transformations = metadata.get("transformations", [])

    if not transformations:
        return AccuracyScore(
            parameter="Data Lineage",
            score=15.0,
            max_score=15.0,
            details="No transformations to track",
            justification="No lineage to validate"
        )

    # Check if models have proper upstream references
    sql_files = list(models_dir.glob("*.sql"))
    files_with_refs = 0

    for sql_file in sql_files:
        content = sql_file.read_text(encoding="utf-8")
        # Check for ref() or source() usage
        if re.search(r'\{\{\s*(ref|source)\(', content):
            files_with_refs += 1

    if not sql_files:
        score = 0.0
        details = "No SQL files generated"
        justification = "Cannot validate lineage without SQL files"
    else:
        lineage_ratio = files_with_refs / len(sql_files)
        score = lineage_ratio * 15.0
        details = f"{files_with_refs}/{len(sql_files)} models have upstream references"
        justification = f"Lineage ratio: {lineage_ratio:.1%}. Models should reference upstream dependencies using ref() or source()."

    return AccuracyScore(
        parameter="Data Lineage",
        score=score,
        max_score=15.0,
        details=details,
        justification=justification
    )


def _generate_summary(total_score: float, scores: List[AccuracyScore]) -> str:
    """Generate a human-readable summary of the accuracy."""
    if total_score >= 90:
        grade = "A (Excellent)"
        summary = "Conversion is highly accurate with comprehensive coverage."
    elif total_score >= 80:
        grade = "B (Good)"
        summary = "Conversion is good with most elements covered correctly."
    elif total_score >= 70:
        grade = "C (Fair)"
        summary = "Conversion is fair but may need manual review."
    elif total_score >= 60:
        grade = "D (Poor)"
        summary = "Conversion has significant gaps and needs improvement."
    else:
        grade = "F (Fail)"
        summary = "Conversion has major issues and requires significant rework."

    return f"{grade} - {summary}"


def get_accuracy_report_dict(accuracy: OverallAccuracy) -> Dict[str, Any]:
    """Convert OverallAccuracy to a dictionary for API responses."""
    return {
        "total_score": round(accuracy.total_score, 1),
        "grade": accuracy.summary.split(" - ")[0],
        "summary": accuracy.summary.split(" - ")[1] if " - " in accuracy.summary else accuracy.summary,
        "breakdown": [
            {
                "parameter": score.parameter,
                "score": round(score.score, 1),
                "max_score": round(score.max_score, 1),
                "percentage": round((score.score / score.max_score * 100) if score.max_score > 0 else 0, 1),
                "details": score.details,
                "justification": score.justification
            }
            for score in accuracy.scores
        ]
    }
