"""Read-only parsing and filtering for the project decision ledger."""

from __future__ import annotations

import re
from pathlib import Path

from gpd.core.constants import ProjectLayout
from gpd.core.root_resolution import RootResolutionPolicy, resolve_project_roots

__all__ = ["query_decisions"]

_PHASE_RE = re.compile(r"^\d+(?:\.\d+)*$")


def _split_markdown_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _ledger_rows(path: Path) -> list[dict[str, str]]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []
    header: list[str] | None = None
    rows: list[dict[str, str]] = []
    for line in lines:
        if not line.lstrip().startswith("|"):
            continue
        cells = _split_markdown_row(line)
        if header is None and {cell.casefold() for cell in cells} >= {"id", "decision", "phase"}:
            header = [cell.casefold().replace(" ", "_") for cell in cells]
            continue
        if header is None or all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        if len(cells) != len(header):
            continue
        rows.append(dict(zip(header, cells, strict=True)))
    return rows


def query_decisions(cwd: Path, query: str | None = None) -> dict[str, object]:
    """Return filtered DECISIONS.md rows without repairing or rewriting state."""

    requested = cwd.expanduser().resolve(strict=False)
    resolution = resolve_project_roots(requested, policy=RootResolutionPolicy.PROJECT_SCOPED)
    root = resolution.project_root if resolution is not None and resolution.has_project_layout else requested
    path = ProjectLayout(root).gpd / "DECISIONS.md"
    rows = _ledger_rows(path)
    normalized = query.strip() if query and query.strip() else None
    mode = "all"
    if normalized is not None:
        folded = normalized.casefold()
        if _PHASE_RE.fullmatch(normalized):
            mode = "phase"
            rows = [row for row in rows if row.get("phase", "").casefold() == folded]
        elif folded in {"high", "medium", "low"}:
            mode = "impact"
            rows = [row for row in rows if row.get("impact", "").casefold() == folded]
        else:
            mode = "keyword"
            rows = [row for row in rows if any(folded in value.casefold() for value in row.values())]
    return {
        "ok": True,
        "project_root": root.as_posix(),
        "path": path.relative_to(root).as_posix(),
        "exists": path.is_file(),
        "filter": {"mode": mode, "value": normalized},
        "count": len(rows),
        "decisions": rows,
    }
