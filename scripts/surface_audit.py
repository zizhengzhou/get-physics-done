"""Reproducible usage and prompt-surface audit for GPD.

The audit deliberately separates three evidence classes:

* ``direct``: an explicit skill reference in a user/assistant session turn;
* ``artifact_proxy``: a durable project artifact that is normally produced by
  a workflow, without claiming that it proves an invocation;
* ``static_reference``: references in canonical source files.

The script is read-only unless ``--output`` is supplied.  It accepts explicit
roots so it never scans a user's home directory by accident.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from gpd.adapters.install_utils import expand_at_includes, project_markdown_for_runtime
from gpd.registry import get_agent, get_command, list_agents, list_commands

SESSION_SKILL_RE = re.compile(r"(?:\$|gpd:)(gpd-[a-z0-9-]+)|\b(gpd-[a-z0-9-]+)\b", re.I)
IGNORED_DIRS = {".git", ".venv", ".pytest_cache", "__pycache__", ".mypy_cache", ".ruff_cache"}
PROXY_PATTERNS: dict[str, tuple[str, ...]] = {
    "gpd-discuss-phase": ("*-CONTEXT.md",),
    "gpd-plan-phase": ("*-PLAN.md",),
    "gpd-execute-phase": ("*-SUMMARY.md",),
    "gpd-verify-work": ("*-VERIFICATION.md",),
    "gpd-quick": ("quick/*-PLAN.md", "quick/*-SUMMARY.md"),
}

# Explicit provisional policy sets for the user review pass.  Usage evidence
# remains separate and is never inferred from these labels.
CLI_DISPOSITION = frozenset(
    {
        "add-todo", "check-todos", "compact-state", "decisions", "settings",
        "set-profile", "set-tier-models", "show-phase", "sync-state", "undo",
        "update", "reapply-patches", "record-backtrack", "record-insight",
        "error-patterns", "graph", "health", "help", "tour", "export", "export-logs",
    }
)
REDIRECT_DISPOSITION = frozenset({"discover", "list-phase-assumptions", "suggest-next", "tangent"})
REVIEW_DISPOSITION = frozenset(
    {
        "new-project", "map-research", "new-milestone", "add-phase", "insert-phase",
        "merge-phases", "remove-phase", "revise-phase", "complete-milestone",
        "audit-milestone", "literature-review", "research-phase", "write-paper",
        "peer-review", "respond-to-referees",
    }
)
AGENT_REDIRECT_DISPOSITION = frozenset({"gpd-explainer", "gpd-research-synthesizer"})
AGENT_REVIEW_DISPOSITION = frozenset({"gpd-bibliographer"})


@dataclass(frozen=True, slots=True)
class SurfaceSize:
    lines: int
    chars: int

    def as_dict(self) -> dict[str, int]:
        return {"lines": self.lines, "chars": self.chars}


def _size(text: str) -> SurfaceSize:
    return SurfaceSize(lines=len(text.splitlines()), chars=len(text))


def _iter_files(root: Path) -> Iterable[Path]:
    if not root.exists():
        return ()
    return (
        path
        for path in root.rglob("*")
        if path.is_file() and not any(part in IGNORED_DIRS for part in path.parts)
    )


def _normalise_name(value: str) -> str:
    return value.strip().casefold().removeprefix("$")


def _skill_name(command_name: str) -> str:
    return command_name if command_name.startswith("gpd-") else f"gpd-{command_name}"


def _command_stem(surface_name: str) -> str:
    return surface_name.removeprefix("gpd-")


def disposition_for(command_name: str) -> str:
    stem = _command_stem(command_name)
    if stem in CLI_DISPOSITION:
        return "CLI"
    if stem in REDIRECT_DISPOSITION:
        return "REDIRECT"
    if stem in REVIEW_DISPOSITION:
        return "REVIEW"
    return "KEEP"


def agent_disposition(agent_name: str) -> str:
    if agent_name in AGENT_REDIRECT_DISPOSITION:
        return "REDIRECT"
    if agent_name in AGENT_REVIEW_DISPOSITION:
        return "REVIEW"
    return "KEEP"


def extract_session_mentions(path: Path, known: set[str]) -> tuple[Counter[str], set[str]]:
    """Extract explicit skill mentions from user/assistant turns only.

    System and developer prompts intentionally do not count: they often list
    every installed skill and would turn discovery metadata into false usage.
    """

    counts: Counter[str] = Counter()
    project_cwds: set[str] = set()
    try:
        with path.open("r", encoding="utf-8") as handle:
            for raw_line in handle:
                try:
                    record = json.loads(raw_line)
                except (UnicodeDecodeError, json.JSONDecodeError):
                    continue
                payload = record.get("payload") if isinstance(record, dict) else None
                if not isinstance(payload, dict):
                    continue
                if payload.get("type") == "message":
                    role = str(payload.get("role", ""))
                    if role not in {"user", "assistant"}:
                        continue
                    text = _message_text(payload.get("content"))
                elif payload.get("type") in {"function_call", "custom_tool_call"}:
                    # Function inputs are useful only when they explicitly name
                    # a skill; ordinary shell commands are not counted here.
                    text = str(payload.get("name", "")) + " " + str(payload.get("input", ""))
                else:
                    continue
                for match in SESSION_SKILL_RE.finditer(text):
                    candidate = _normalise_name(match.group(1) or match.group(2) or "")
                    if candidate in known:
                        counts[candidate] += 1
                cwd = record.get("cwd") or (record.get("payload") or {}).get("cwd")
                if isinstance(cwd, str) and cwd.strip():
                    project_cwds.add(cwd)
    except OSError:
        return Counter(), set()
    return counts, project_cwds


def _message_text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        pieces: list[str] = []
        for item in content:
            if isinstance(item, str):
                pieces.append(item)
            elif isinstance(item, dict):
                for key in ("text", "input_text", "value"):
                    if isinstance(item.get(key), str):
                        pieces.append(item[key])
        return "\n".join(pieces)
    return str(content or "")


def artifact_proxy_counts(project_roots: Iterable[Path], known: set[str]) -> dict[str, dict[str, object]]:
    result: dict[str, dict[str, object]] = {
        skill: {"count": 0, "projects": [], "files": []} for skill in sorted(known)
    }
    for root in project_roots:
        if not root.exists():
            continue
        root_name = str(root)
        for skill, patterns in PROXY_PATTERNS.items():
            if skill not in result:
                continue
            matches: list[Path] = []
            for pattern in patterns:
                if "/" in pattern or "\\" in pattern:
                    base, filename = re.split(r"[/\\]", pattern, maxsplit=1)
                    child = root / base
                    matches.extend(child.rglob(filename) if child.exists() else [])
                else:
                    matches.extend(root.rglob(pattern))
            unique = sorted({path for path in matches if path.is_file()})
            if not unique:
                continue
            result[skill]["count"] += len(unique)
            result[skill]["projects"].append(root_name)
            result[skill]["files"].extend(str(path) for path in unique[:100])
    return result


def static_reference_counts(source_root: Path, known: set[str]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for path in _iter_files(source_root):
        if path.suffix.lower() not in {".md", ".py", ".json", ".toml"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for skill in known:
            counts[skill] += len(re.findall(rf"(?<![A-Za-z0-9_-]){re.escape(skill)}(?![A-Za-z0-9_-])", text))
    return counts


def _surface_sizes(source_root: Path, name: str, *, kind: str) -> dict[str, object]:
    if kind == "command":
        definition = get_command(_command_stem(name))
        path = Path(definition.path)
        raw = path.read_text(encoding="utf-8")
        expanded = expand_at_includes(raw, source_root, "{GPD_INSTALL_DIR}/")
        try:
            projected = project_markdown_for_runtime(
                raw,
                runtime="codex",
                path_prefix="./.codex",
                surface_kind="command",
                src_root=source_root,
                command_name=_command_stem(name),
            )
        except (OSError, ValueError, KeyError) as exc:
            projected = None
            projection_error = str(exc)
        else:
            projection_error = None
    else:
        definition = get_agent(name)
        path = Path(definition.path)
        raw = path.read_text(encoding="utf-8")
        expanded = expand_at_includes(raw, source_root, "{GPD_INSTALL_DIR}/")
        try:
            projected = project_markdown_for_runtime(
                raw,
                runtime="codex",
                path_prefix="./.codex",
                surface_kind="agent",
                src_root=source_root,
                protect_agent_prompt_body=True,
                command_name=name,
            )
        except (OSError, ValueError, KeyError) as exc:
            projected = None
            projection_error = str(exc)
        else:
            projection_error = None
    return {
        "path": str(path),
        "canonical": _size(raw).as_dict(),
        "expanded": _size(expanded).as_dict(),
        "installed_projection": _size(projected).as_dict() if projected is not None else None,
        "projection_error": projection_error,
    }


def build_report(
    *,
    source_root: Path,
    project_roots: list[Path],
    session_roots: list[Path],
) -> dict[str, object]:
    commands = sorted(_skill_name(name) for name in list_commands())
    agents = sorted(list_agents())
    known = set(commands) | set(agents)
    direct: Counter[str] = Counter()
    session_count = 0
    session_project_cwds: dict[str, set[str]] = defaultdict(set)
    for session_root in session_roots:
        for path in _iter_files(session_root):
            if path.suffix.lower() != ".jsonl":
                continue
            counts, cwds = extract_session_mentions(path, known)
            session_count += 1
            for skill, count in counts.items():
                direct[skill] += count
                session_project_cwds[skill].update(cwds)

    proxy = artifact_proxy_counts(project_roots, set(commands))
    refs = static_reference_counts(source_root, known)
    surfaces: dict[str, object] = {}
    for name in commands:
        surfaces[name] = {
            "kind": "skill",
            "disposition": disposition_for(name),
            "usage": {
                "direct": direct[name],
                "direct_session_projects": sorted(session_project_cwds[name]),
                "artifact_proxy": proxy[name]["count"],
                "artifact_proxy_projects": sorted(proxy[name]["projects"]),
                "artifact_proxy_files": proxy[name]["files"],
                "static_reference": refs[name],
            },
            "sizes": _surface_sizes(source_root, name, kind="command"),
        }
    for name in agents:
        surfaces[name] = {
            "kind": "agent",
            "disposition": agent_disposition(name),
            "usage": {
                "direct": direct[name],
                "direct_session_projects": sorted(session_project_cwds[name]),
                "artifact_proxy": 0,
                "artifact_proxy_projects": [],
                "artifact_proxy_files": [],
                "static_reference": refs[name],
            },
            "sizes": _surface_sizes(source_root, name, kind="agent"),
        }
    return {
        "schema_version": 1,
        "evidence_policy": {
            "direct": "explicit skill reference in user/assistant session turns",
            "artifact_proxy": "workflow-shaped durable artifact; not proof of invocation",
            "static_reference": "canonical source reference; never usage evidence",
        },
        "source_root": str(source_root),
        "project_roots": [str(path) for path in project_roots],
        "session_roots": [str(path) for path in session_roots],
        "session_files_scanned": session_count,
        "disposition_policy": {
            "CLI": "deterministic state/config/query/export operation",
            "REDIRECT": "thin conversational router to a workflow or CLI",
            "REVIEW": "research-lifecycle or publication behavior requiring user approval",
            "KEEP": "no planned rewrite until usage or compatibility evidence requires review",
        },
        "surfaces": surfaces,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=Path(__file__).resolve().parents[1] / "src" / "gpd")
    parser.add_argument("--project-root", action="append", type=Path, default=[])
    parser.add_argument("--session-root", action="append", type=Path, default=[])
    parser.add_argument("--output", type=Path, help="Write JSON to this path; stdout remains unchanged")
    parser.add_argument("--markdown-output", type=Path, help="Write a concise Markdown disposition table")
    return parser


def render_markdown(report: dict[str, object]) -> str:
    surfaces = report.get("surfaces", {})
    lines = [
        "# GPD Surface Audit",
        "",
        "Evidence classes are kept separate: direct session mentions, artifact proxies, and static references.",
        "",
        "| Surface | Kind | Disposition | Direct | Artifact proxy | Projects | Canonical chars | Expanded chars | Installed chars |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name in sorted(surfaces):
        item = surfaces[name]
        usage = item["usage"]
        sizes = item["sizes"]
        lines.append(
            f"| `{name}` | {item['kind']} | **{item.get('disposition', 'KEEP')}** | "
            f"{usage['direct']} | {usage['artifact_proxy']} | {len(usage['artifact_proxy_projects'])} | "
            f"{sizes['canonical']['chars']} | {sizes['expanded']['chars']} | "
            f"{(sizes.get('installed_projection') or {}).get('chars', 'n/a')} |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    report = build_report(
        source_root=args.source_root.resolve(),
        project_roots=[path.resolve() for path in args.project_root],
        session_roots=[path.resolve() for path in args.session_root],
    )
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    if args.markdown_output:
        args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_output.write_text(render_markdown(report), encoding="utf-8")
    sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
