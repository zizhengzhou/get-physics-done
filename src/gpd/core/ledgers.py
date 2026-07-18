"""Deterministic project insight and backtrack ledgers."""

from __future__ import annotations

import re
from datetime import UTC, datetime
from pathlib import Path

from gpd.core.constants import PLANNING_DIR_NAME
from gpd.core.mutation import atomic_write_with_backup, files_revision
from gpd.core.root_resolution import RootResolutionPolicy, resolve_project_roots
from gpd.core.utils import file_lock

__all__ = ["record_backtrack", "record_insight"]

_INSIGHTS_TEMPLATE = """# Project Insights

Accumulated project-specific lessons discovered during research. Agents consult this file to avoid repeating mistakes and to apply learned patterns.

## Debugging Patterns

| Date | Phase | Category | Confidence | Description | Prevention |
| ---- | ----- | -------- | ---------- | ----------- | ---------- |

## Verification Lessons

| Date | Phase | Category | Confidence | Description | Prevention |
| ---- | ----- | -------- | ---------- | ----------- | ---------- |

## Consistency Issues

| Date | Phase | Category | Confidence | Description | Prevention |
| ---- | ----- | -------- | ---------- | ----------- | ---------- |

## Execution Deviations

| Date | Phase | Category | Confidence | Description | Prevention |
| ---- | ----- | -------- | ---------- | ----------- | ---------- |
"""

_BACKTRACKS_TEMPLATE = """# Project Backtracks

Backtrack events captured during research. Agents consult this file to avoid repeating mistakes and apply counter-actions learned from past deviations.

| date | phase | stage | trigger | produced | why_wrong | counter_action | category | confidence | promote | reverted_commit |
| ---- | ----- | ----- | ------- | -------- | --------- | -------------- | -------- | ---------- | ------- | --------------- |
"""

_INSIGHT_SECTIONS = {
    "error-pattern": "Debugging Patterns",
    "debugging-pattern": "Debugging Patterns",
    "convention-pitfall": "Consistency Issues",
    "approximation-lesson": "Verification Lessons",
    "computational-insight": "Execution Deviations",
    "verification-lesson": "Verification Lessons",
}
_BACKTRACK_CATEGORIES = {
    "convention-pitfall",
    "approximation-lesson",
    "computational-insight",
    "debugging-pattern",
    "verification-lesson",
    "bad-plan-scope",
    "wrong-approximation-choice",
    "premature-numerics",
    "verification-gap",
}
_STAGES = {"plan", "research", "execute", "verify", "consistency"}
_CONFIDENCES = {"high", "medium", "low"}
_PHASE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def _project_root(cwd: Path) -> Path:
    requested = cwd.expanduser().resolve(strict=False)
    resolution = resolve_project_roots(requested, policy=RootResolutionPolicy.PROJECT_SCOPED)
    if resolution is not None and resolution.has_project_layout:
        return resolution.project_root
    return requested


def _paths(cwd: Path) -> tuple[Path, Path, Path]:
    root = _project_root(cwd)
    gpd = root / PLANNING_DIR_NAME
    return root, gpd / "INSIGHTS.md", gpd / "BACKTRACKS.md"


def _revision(insights_path: Path, backtracks_path: Path) -> str:
    return files_revision((insights_path, backtracks_path))


def _field(value: object, name: str, *, required: bool = True) -> tuple[str | None, dict[str, object] | None]:
    if value is None:
        text = ""
    else:
        text = str(value).strip()
    if required and not text:
        return None, {"code": "schema_error", "message": f"{name} required"}
    if "\n" in text or "\r" in text or "|" in text:
        return None, {"code": "schema_error", "message": f"{name} cannot contain newlines or pipe characters"}
    return text, None


def _validate_phase(value: object) -> tuple[str | None, dict[str, object] | None]:
    phase, error = _field(value, "phase")
    if error is not None or phase is None:
        return phase, error
    if not _PHASE_RE.fullmatch(phase):
        return None, {"code": "schema_error", "message": "phase must use an ASCII phase id"}
    return phase, None


def _split_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _table_rows(content: str) -> tuple[list[str], list[dict[str, str]]]:
    header: list[str] | None = None
    rows: list[dict[str, str]] = []
    for line in content.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = _split_row(line)
        if header is None and cells:
            candidate = [cell.casefold().replace(" ", "_") for cell in cells]
            if "date" in candidate and ("description" in candidate or "decision" in candidate or "trigger" in candidate):
                header = candidate
                continue
        if header is None or all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        if len(cells) == len(header):
            rows.append(dict(zip(header, cells, strict=True)))
    return header or [], rows


def _section_insert(content: str, section: str, row: str) -> str:
    heading = re.search(rf"(?im)^##\s+{re.escape(section)}\s*$", content)
    if heading is None:
        suffix = "" if not content.strip() else "\n"
        return content.rstrip() + suffix + f"\n## {section}\n\n{row}\n"
    next_heading = re.search(r"(?im)^##\s+", content[heading.end() :])
    end = heading.end() + (next_heading.start() if next_heading else len(content) - heading.end())
    before, after = content[:end], content[end:]
    return before.rstrip() + "\n" + row + "\n" + after


def _mutation_payload(
    *,
    operation: str,
    root: Path,
    insights_path: Path,
    backtracks_path: Path,
    revision_before: str,
    changed: bool,
    files: list[str],
    warnings: list[str] | None = None,
    details: dict[str, object] | None = None,
    error: dict[str, object] | None = None,
    dry_run: bool = False,
) -> dict[str, object]:
    revision_after = revision_before if dry_run or not changed else _revision(insights_path, backtracks_path)
    payload: dict[str, object] = {
        "ok": error is None,
        "changed": changed,
        "operation": operation,
        "files": files if changed and not dry_run else [],
        "revision_before": revision_before,
        "revision_after": revision_after,
        "warnings": [*(warnings or []), *(["dry_run: no files were written"] if dry_run and changed else [])],
        "details": details or {},
    }
    if error is not None:
        payload["error"] = error
    return payload


def record_insight(
    cwd: Path,
    description: str,
    *,
    phase: str,
    category: str = "computational-insight",
    confidence: str = "medium",
    prevention: str,
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    """Append a categorized project insight, preserving duplicate no-ops."""

    root, insights_path, backtracks_path = _paths(cwd)
    phase_value, error = _validate_phase(phase)
    description_value, description_error = _field(description, "description")
    prevention_value, prevention_error = _field(prevention, "prevention")
    category_value, category_error = _field(category, "category")
    confidence_value, confidence_error = _field(confidence, "confidence")
    for candidate in (error, description_error, prevention_error, category_error, confidence_error):
        if candidate is not None:
            return _mutation_payload(
                operation="record-insight",
                root=root,
                insights_path=insights_path,
                backtracks_path=backtracks_path,
                revision_before=_revision(insights_path, backtracks_path),
                changed=False,
                files=[],
                error=candidate,
            )
    assert phase_value is not None and description_value is not None and prevention_value is not None
    assert category_value is not None and confidence_value is not None
    category_value = category_value.casefold()
    confidence_value = confidence_value.casefold()
    if category_value not in _INSIGHT_SECTIONS:
        return _mutation_payload(
            operation="record-insight", root=root, insights_path=insights_path, backtracks_path=backtracks_path,
            revision_before=_revision(insights_path, backtracks_path), changed=False, files=[],
            error={"code": "schema_error", "message": f"unsupported insight category: {category_value}"},
        )
    if confidence_value not in _CONFIDENCES:
        return _mutation_payload(
            operation="record-insight", root=root, insights_path=insights_path, backtracks_path=backtracks_path,
            revision_before=_revision(insights_path, backtracks_path), changed=False, files=[],
            error={"code": "schema_error", "message": f"unsupported confidence: {confidence_value}"},
        )

    with file_lock(insights_path.with_suffix(".ledger")):
        revision_before = _revision(insights_path, backtracks_path)
        if expected_revision is not None and expected_revision != revision_before:
            return _mutation_payload(
                operation="record-insight", root=root, insights_path=insights_path, backtracks_path=backtracks_path,
                revision_before=revision_before, changed=False, files=[],
                error={"code": "revision_conflict", "message": "expected revision does not match ledgers"},
            )
        content = insights_path.read_text(encoding="utf-8") if insights_path.exists() else _INSIGHTS_TEMPLATE
        _header, rows = _table_rows(content)
        if any(row.get("description", "").casefold() == description_value.casefold() for row in rows):
            return _mutation_payload(
                operation="record-insight", root=root, insights_path=insights_path, backtracks_path=backtracks_path,
                revision_before=revision_before, changed=False, files=[], warnings=["insight already recorded"],
                details={"description": description_value},
            )
        date = datetime.now(UTC).date().isoformat()
        row = f"| {date} | {phase_value} | {category_value} | {confidence_value} | {description_value} | {prevention_value} |"
        updated = _section_insert(content, _INSIGHT_SECTIONS[category_value], row)
        if dry_run:
            return _mutation_payload(
                operation="record-insight", root=root, insights_path=insights_path, backtracks_path=backtracks_path,
                revision_before=revision_before, changed=True, files=[insights_path.relative_to(root).as_posix()],
                details={"preview": updated, "description": description_value}, dry_run=True,
            )
        atomic_write_with_backup(insights_path, updated)
        return _mutation_payload(
            operation="record-insight", root=root, insights_path=insights_path, backtracks_path=backtracks_path,
            revision_before=revision_before, changed=True, files=[insights_path.relative_to(root).as_posix()],
            details={"description": description_value},
        )


def record_backtrack(
    cwd: Path,
    *,
    phase: str,
    stage: str,
    trigger: str,
    produced: str,
    why_wrong: str,
    counter_action: str,
    category: str,
    confidence: str,
    promote: bool = False,
    reverted_commit: str = "",
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    """Append one backtrack row and optionally promote it to INSIGHTS.md."""

    root, insights_path, backtracks_path = _paths(cwd)
    values: dict[str, str] = {}
    errors: list[dict[str, object]] = []
    for name, value in {
        "phase": phase,
        "stage": stage,
        "trigger": trigger,
        "produced": produced,
        "why_wrong": why_wrong,
        "counter_action": counter_action,
        "category": category,
        "confidence": confidence,
        "reverted_commit": reverted_commit,
    }.items():
        cleaned, field_error = _field(value, name, required=name != "reverted_commit")
        if field_error is not None:
            errors.append(field_error)
        elif cleaned is not None:
            values[name] = cleaned
    if values.get("phase") and not _PHASE_RE.fullmatch(values["phase"]):
        errors.append({"code": "schema_error", "message": "phase must use an ASCII phase id"})
    values["stage"] = values.get("stage", "").casefold()
    values["category"] = values.get("category", "").casefold()
    values["confidence"] = values.get("confidence", "").casefold()
    if values.get("stage") not in _STAGES:
        errors.append({"code": "schema_error", "message": f"unsupported stage: {values.get('stage', '')}"})
    if values.get("category") not in _BACKTRACK_CATEGORIES:
        errors.append({"code": "schema_error", "message": f"unsupported category: {values.get('category', '')}"})
    if values.get("confidence") not in _CONFIDENCES:
        errors.append({"code": "schema_error", "message": f"unsupported confidence: {values.get('confidence', '')}"})
    revision_before = _revision(insights_path, backtracks_path)
    if errors:
        return _mutation_payload(
            operation="record-backtrack", root=root, insights_path=insights_path, backtracks_path=backtracks_path,
            revision_before=revision_before, changed=False, files=[], error=errors[0],
        )

    with file_lock(insights_path.with_suffix(".ledger")):
        revision_before = _revision(insights_path, backtracks_path)
        if expected_revision is not None and expected_revision != revision_before:
            return _mutation_payload(
                operation="record-backtrack", root=root, insights_path=insights_path, backtracks_path=backtracks_path,
                revision_before=revision_before, changed=False, files=[],
                error={"code": "revision_conflict", "message": "expected revision does not match ledgers"},
            )
        backtrack_content = backtracks_path.read_text(encoding="utf-8") if backtracks_path.exists() else _BACKTRACKS_TEMPLATE
        _header, rows = _table_rows(backtrack_content)
        duplicate = any(
            row.get("phase", "").casefold() == values["phase"].casefold()
            and row.get("trigger", "").casefold() == values["trigger"].casefold()
            and row.get("why_wrong", "").casefold() == values["why_wrong"].casefold()
            for row in rows
        )
        if duplicate:
            return _mutation_payload(
                operation="record-backtrack", root=root, insights_path=insights_path, backtracks_path=backtracks_path,
                revision_before=revision_before, changed=False, files=[], warnings=["backtrack already recorded"],
                details={"phase": values["phase"], "trigger": values["trigger"]},
            )
        date = datetime.now(UTC).date().isoformat()
        row = "| " + " | ".join(
            [date, values["phase"], values["stage"], values["trigger"], values["produced"], values["why_wrong"],
             values["counter_action"], values["category"], values["confidence"], str(bool(promote)).lower(),
             values.get("reverted_commit", "")]
        ) + " |"
        updated_backtracks = backtrack_content.rstrip() + "\n" + row + "\n"
        updated_insights = None
        if promote:
            insight_content = insights_path.read_text(encoding="utf-8") if insights_path.exists() else _INSIGHTS_TEMPLATE
            insight_row = (
                f"| {date} | {values['phase']} | execution-deviation | {values['confidence']} | "
                f"{values['trigger']} - {values['why_wrong']} | {values['counter_action']} |"
            )
            updated_insights = _section_insert(insight_content, "Execution Deviations", insight_row)
        if dry_run:
            return _mutation_payload(
                operation="record-backtrack", root=root, insights_path=insights_path, backtracks_path=backtracks_path,
                revision_before=revision_before, changed=True,
                files=[backtracks_path.relative_to(root).as_posix()] + ([insights_path.relative_to(root).as_posix()] if promote else []),
                details={"preview": updated_backtracks, "phase": values["phase"], "promote": promote}, dry_run=True,
            )
        atomic_write_with_backup(backtracks_path, updated_backtracks)
        files = [backtracks_path.relative_to(root).as_posix()]
        if updated_insights is not None:
            atomic_write_with_backup(insights_path, updated_insights)
            files.append(insights_path.relative_to(root).as_posix())
        return _mutation_payload(
            operation="record-backtrack", root=root, insights_path=insights_path, backtracks_path=backtracks_path,
            revision_before=revision_before, changed=True, files=files,
            details={"phase": values["phase"], "promote": promote},
        )
