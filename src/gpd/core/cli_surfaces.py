"""Small deterministic read/query surfaces used by CLI-first redirects.

These helpers deliberately return plain dictionaries. They are local projections
of existing GPD artifacts, not a second research workflow.
"""

from __future__ import annotations

import html
import re
import zipfile
from datetime import date
from pathlib import Path

from gpd.core.frontmatter import FrontmatterParseError, extract_frontmatter
from gpd.core.patterns import pattern_list, patterns_root


def _string_list(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    if isinstance(value, (list, tuple, set)):
        result: list[str] = []
        for item in value:
            result.extend(_string_list(item))
        return result
    if isinstance(value, dict):
        result: list[str] = []
        for item in value.values():
            result.extend(_string_list(item))
        return result
    return [str(value)]


def _summary_files(cwd: Path) -> list[Path]:
    phases = cwd / "GPD" / "phases"
    if not phases.is_dir():
        return []
    return sorted((path for path in phases.glob("**/*SUMMARY.md") if path.is_file()), key=lambda p: p.as_posix())


def build_dependency_graph(cwd: Path) -> dict[str, object]:
    """Build a compact provider/consumer graph from SUMMARY frontmatter."""

    phases: dict[str, dict[str, object]] = {}
    providers: dict[str, set[str]] = {}
    parsed_files = 0
    warnings: list[str] = []
    for summary in _summary_files(cwd):
        try:
            frontmatter, _body = extract_frontmatter(summary.read_text(encoding="utf-8"))
        except (OSError, FrontmatterParseError) as exc:
            warnings.append(f"{summary.relative_to(cwd).as_posix()}: {exc}")
            continue
        parsed_files += 1
        phase = str(frontmatter.get("phase") or summary.parent.name.split("-", 1)[0])
        dep = frontmatter.get("dependency-graph")
        dep_map = dep if isinstance(dep, dict) else {}
        provides = sorted(set(_string_list(dep_map.get("provides") or frontmatter.get("provides"))))
        requires = sorted(set(_string_list(dep_map.get("requires") or frontmatter.get("requires"))))
        affects = sorted(set(_string_list(dep_map.get("affects") or frontmatter.get("affects"))))
        phases.setdefault(
            phase,
            {
                "phase": phase,
                "name": str(frontmatter.get("name") or summary.parent.name),
                "files": [],
                "provides": set(),
                "requires": set(),
                "affects": set(),
            },
        )
        record = phases[phase]
        record["files"].append(summary.relative_to(cwd).as_posix())
        record["provides"].update(provides)
        record["requires"].update(requires)
        record["affects"].update(affects)
        for item in provides:
            providers.setdefault(item, set()).add(phase)

    edges: list[dict[str, str]] = []
    unsatisfied: list[dict[str, str]] = []
    adjacency: dict[str, set[str]] = {phase: set() for phase in phases}
    for phase, record in phases.items():
        for requirement in sorted(record["requires"]):
            matches = sorted(providers.get(requirement, set()))
            if not matches:
                unsatisfied.append({"phase": phase, "requires": requirement})
            for provider in matches:
                if provider != phase:
                    edges.append({"from": provider, "to": phase, "label": requirement})
                    adjacency.setdefault(provider, set()).add(phase)

    cycles: list[list[str]] = []
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str, trail: list[str]) -> None:
        if node in visiting:
            cycles.append(trail[trail.index(node) :])
            return
        if node in visited:
            return
        visiting.add(node)
        for child in sorted(adjacency.get(node, set())):
            visit(child, [*trail, child])
        visiting.remove(node)
        visited.add(node)

    for phase in sorted(adjacency):
        visit(phase, [phase])

    normalized_phases = []
    for phase in sorted(phases):
        record = phases[phase]
        normalized_phases.append(
            {
                **record,
                "files": sorted(record["files"]),
                "provides": sorted(record["provides"]),
                "requires": sorted(record["requires"]),
                "affects": sorted(record["affects"]),
            }
        )
    return {
        "operation": "graph",
        "parsed_summary_files": parsed_files,
        "phases": normalized_phases,
        "edges": edges,
        "unsatisfied_requirements": unsatisfied,
        "cycles": cycles,
        "warnings": warnings,
    }


def render_dependency_graph(payload: dict[str, object], output_format: str) -> str:
    """Render graph data as Mermaid or a stable terminal listing."""

    if output_format == "mermaid":
        lines = ["flowchart LR"]
        for phase in payload["phases"]:
            node_id = phase["phase"].replace(".", "_")
            label = f'{phase["phase"]}: {phase["name"]}'
            lines.append(f'  P{node_id}["{label}"]')
        for edge in payload["edges"]:
            source = edge["from"].replace(".", "_")
            target = edge["to"].replace(".", "_")
            lines.append(f'  P{source} -->|{edge["label"]}| P{target}')
        return "\n".join(lines) + "\n"
    lines = ["GPD dependency graph"]
    for edge in payload["edges"]:
        lines.append(f'{edge["from"]} -> {edge["to"]} [{edge["label"]}]')
    if payload["unsatisfied_requirements"]:
        lines.append("Unsatisfied requirements:")
        lines.extend(f'{item["phase"]}: {item["requires"]}' for item in payload["unsatisfied_requirements"])
    if not payload["edges"] and not payload["unsatisfied_requirements"]:
        lines.append("No dependency edges recorded.")
    return "\n".join(lines) + "\n"


_TABLE_ROW_RE = re.compile(r"^\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$")


def read_error_patterns(cwd: Path, *, category: str | None = None, domain: str | None = None) -> dict[str, object]:
    """Read project-local ERROR-PATTERNS.md and the global pattern index."""

    local: list[dict[str, str]] = []
    local_path = cwd / "GPD" / "ERROR-PATTERNS.md"
    if local_path.is_file():
        for line in local_path.read_text(encoding="utf-8").splitlines():
            match = _TABLE_ROW_RE.match(line)
            if not match or set(match.group(1).replace("-", "")) == set():
                continue
            row = {"category": match.group(1), "description": match.group(2), "prevention": match.group(3), "phase": match.group(4)}
            if category and row["category"].casefold() != category.casefold():
                continue
            local.append(row)
    global_result = pattern_list(domain=domain, category=category, root=patterns_root())
    global_patterns = [entry.model_dump(mode="json") for entry in global_result.patterns]
    return {
        "operation": "error-patterns",
        "local_path": local_path.relative_to(cwd).as_posix(),
        "local_patterns": local,
        "global_patterns": global_patterns,
        "count": len(local) + len(global_patterns),
    }


def export_results(cwd: Path, *, output_dir: Path, formats: list[str], overwrite: bool, dry_run: bool) -> dict[str, object]:
    """Create conservative HTML/LaTeX/ZIP exports from existing summaries."""

    summaries = _summary_files(cwd)
    if not summaries:
        raise ValueError("No completed SUMMARY.md files found")
    output_dir = output_dir.resolve()
    outputs: list[Path] = []
    project = cwd / "GPD" / "PROJECT.md"
    roadmap = cwd / "GPD" / "ROADMAP.md"
    title = "GPD Research Results"
    if project.is_file():
        first_heading = next((line[2:].strip() for line in project.read_text(encoding="utf-8").splitlines() if line.startswith("# ")), None)
        title = first_heading or title
    rendered_summaries = [(path, path.read_text(encoding="utf-8")) for path in summaries]
    if "html" in formats:
        outputs.append(output_dir / "results.html")
    if "latex" in formats:
        outputs.append(output_dir / "results.tex")
    if "zip" in formats:
        outputs.append(output_dir / "results.zip")
    existing = [path for path in outputs if path.exists()]
    if existing and not overwrite:
        raise FileExistsError("Export exists; pass --overwrite: " + ", ".join(path.as_posix() for path in existing))
    if dry_run:
        return {"operation": "export", "changed": bool(outputs), "dry_run": True, "files": [path.as_posix() for path in outputs]}
    output_dir.mkdir(parents=True, exist_ok=True)
    if "html" in formats:
        sections = "\n".join(f"<h2>{html.escape(path.parent.name)}</h2><pre>{html.escape(text)}</pre>" for path, text in rendered_summaries)
        (output_dir / "results.html").write_text(f"<!doctype html><meta charset='utf-8'><title>{html.escape(title)}</title><h1>{html.escape(title)}</h1>{sections}\n", encoding="utf-8")
    if "latex" in formats:
        body = "\n\n".join("\\section{" + path.parent.name.replace("_", "\\_") + "}\n" + text.replace("%", "\\%") for path, text in rendered_summaries)
        latex_title = title.replace("%", "\\%")
        (output_dir / "results.tex").write_text(f"\\documentclass{{article}}\n\\usepackage{{amsmath}}\n\\begin{{document}}\n\\title{{{latex_title}}}\n\\maketitle\n{body}\n\\end{{document}}\n", encoding="utf-8")
    if "zip" in formats:
        with zipfile.ZipFile(output_dir / "results.zip", "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for source in [project, roadmap, *summaries]:
                if source.is_file():
                    archive.write(source, source.relative_to(cwd).as_posix())
    return {"operation": "export", "changed": True, "files": [path.as_posix() for path in outputs], "formats": formats, "summary_count": len(summaries), "generated": str(date.today())}
