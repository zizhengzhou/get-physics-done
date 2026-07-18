"""Atomic, no-op preserving configuration updates for CLI commands."""

from __future__ import annotations

import json
from pathlib import Path

from gpd.core.config import apply_config_update, effective_config_value, load_config
from gpd.core.constants import ProjectLayout
from gpd.core.mutation import atomic_write_with_backup, files_revision
from gpd.core.utils import file_lock

__all__ = ["config_revision", "read_config", "update_config"]


def config_revision(cwd: Path) -> str:
    return files_revision((ProjectLayout(cwd).config_json,))


def _read_raw_config(path: Path) -> dict[str, object]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    if not isinstance(raw, dict):
        raise ValueError("config.json must be a JSON object")
    return raw


def read_config(cwd: Path) -> dict[str, object]:
    """Return the effective configuration without creating config files."""

    config = load_config(cwd)
    return {
        "ok": True,
        "project_root": cwd.resolve(strict=False).as_posix(),
        "revision": config_revision(cwd),
        "config": config,
    }


def update_config(
    cwd: Path,
    updates: dict[str, object],
    *,
    operation: str = "config.update",
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    """Apply validated config updates once under a shared file lock."""

    config_path = ProjectLayout(cwd).config_json
    with file_lock(config_path):
        revision_before = config_revision(cwd)
        if expected_revision is not None and expected_revision != revision_before:
            return {
                "ok": False,
                "changed": False,
                "operation": operation,
                "files": [],
                "revision_before": revision_before,
                "revision_after": revision_before,
                "warnings": [],
                "error": {"code": "revision_conflict", "message": "expected revision does not match config.json"},
            }
        raw = _read_raw_config(config_path)
        updated = raw
        canonical_keys: list[str] = []
        for key, value in updates.items():
            updated, canonical_key = apply_config_update(updated, key, value)
            canonical_keys.append(canonical_key)
        changed = updated != raw
        rendered = json.dumps(updated, indent=2, ensure_ascii=False) + "\n"
        if changed and not dry_run:
            atomic_write_with_backup(config_path, rendered)
        revision_after = revision_before if dry_run or not changed else config_revision(cwd)

    effective = load_config(cwd) if not dry_run else None
    effective_values: dict[str, object] = {}
    if effective is not None:
        for key in canonical_keys:
            found, value = effective_config_value(effective, key)
            if found:
                effective_values[key] = value
    return {
        "ok": True,
        "changed": changed,
        "operation": operation,
        "files": [config_path.relative_to(cwd).as_posix(), config_path.with_suffix(".json.bak").relative_to(cwd).as_posix()]
        if changed and not dry_run
        else [],
        "revision_before": revision_before,
        "revision_after": revision_after,
        "warnings": ["dry_run: no files were written"] if dry_run and changed else [],
        "details": {
            "canonical_keys": canonical_keys,
            "effective_values": effective_values,
            "preview": updated if dry_run else None,
        },
    }
