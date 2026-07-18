"""Read-only structured inspection for one research phase."""

from __future__ import annotations

from pathlib import Path

from gpd.core.commands import cmd_summary_extract
from gpd.core.constants import PLAN_SUFFIX, STANDALONE_PLAN, STANDALONE_SUMMARY, SUMMARY_SUFFIX
from gpd.core.frontmatter import FrontmatterParseError, extract_frontmatter
from gpd.core.phases import find_phase, roadmap_get_phase
from gpd.core.utils import phase_artifact_id
from gpd.core.verification_status import read_verification_status, verification_path_for_phase

__all__ = ["inspect_phase"]


def _file_entry(root: Path, path: Path) -> dict[str, object]:
    stat = path.stat()
    return {
        "path": path.relative_to(root).as_posix(),
        "size": stat.st_size,
        "modified_ns": stat.st_mtime_ns,
    }


def inspect_phase(cwd: Path, phase: str) -> dict[str, object]:
    """Collect phase artifacts, completion, results, and verification state."""

    root = cwd.expanduser().resolve(strict=False)
    info = find_phase(root, phase)
    if info is None:
        return {"ok": False, "error": {"code": "phase_not_found", "message": f"Phase {phase} not found"}}
    phase_dir = root / info.directory
    files = sorted((path for path in phase_dir.iterdir() if path.is_file()), key=lambda path: path.name)
    summary_ids = {phase_artifact_id(name, SUMMARY_SUFFIX, STANDALONE_SUMMARY) for name in info.summaries}
    plans = [
        {
            "path": (Path(info.directory) / name).as_posix(),
            "complete": phase_artifact_id(name, PLAN_SUFFIX, STANDALONE_PLAN) in summary_ids,
        }
        for name in info.plans
    ]

    summaries: list[dict[str, object]] = []
    affects: list[str] = []
    for name in info.summaries:
        path = phase_dir / name
        relative_path = path.relative_to(root).as_posix()
        extracted = cmd_summary_extract(
            root,
            relative_path,
            fields=["one_liner", "key_results", "equations", "key_files"],
        )
        payload = dict(extracted) if isinstance(extracted, dict) else extracted.model_dump(mode="json")
        payload["path"] = relative_path
        summaries.append(payload)
        try:
            meta, _body = extract_frontmatter(path.read_text(encoding="utf-8"))
        except (FileNotFoundError, OSError, UnicodeDecodeError, FrontmatterParseError):
            continue
        raw_affects = meta.get("affects") if isinstance(meta, dict) else None
        if isinstance(raw_affects, list):
            affects.extend(str(item) for item in raw_affects if str(item).strip())
        elif isinstance(raw_affects, str) and raw_affects.strip():
            affects.append(raw_affects.strip())

    verification_path = verification_path_for_phase(root, info.phase_number)
    verification = (
        read_verification_status(verification_path).model_dump()
        if verification_path is not None
        else {"exists": False, "parseable": False, "status": None, "source": "missing", "errors": []}
    )
    return {
        "ok": True,
        "project_root": root.as_posix(),
        "phase": info.model_dump(mode="json"),
        "roadmap": roadmap_get_phase(root, info.phase_number).model_dump(mode="json"),
        "plans": plans,
        "summaries": summaries,
        "verification": verification,
        "affects": list(dict.fromkeys(affects)),
        "files": [_file_entry(root, path) for path in files],
    }
