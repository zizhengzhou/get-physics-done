"""Focused safety checks for state revisions and no-op writes."""

from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from gpd.cli import app
from gpd.core.state import (
    default_state_dict,
    save_state_json,
    state_patch,
    state_revision,
    state_update,
)

_RUNNER = CliRunner()


def _snapshot(root: Path) -> dict[str, tuple[bytes, int] | None]:
    result: dict[str, tuple[bytes, int] | None] = {}
    for name in ("state.json", "STATE.md", "state.json.bak"):
        path = root / "GPD" / name
        if not path.exists():
            result[name] = None
        else:
            result[name] = (path.read_bytes(), path.stat().st_mtime_ns)
    return result


def test_identical_state_save_preserves_bytes_and_mtime(tmp_path: Path) -> None:
    save_state_json(tmp_path, default_state_dict())
    before = _snapshot(tmp_path)
    revision = state_revision(tmp_path)

    save_state_json(tmp_path, default_state_dict())

    assert _snapshot(tmp_path) == before
    assert state_revision(tmp_path) == revision


def test_expected_revision_conflict_does_not_write(tmp_path: Path) -> None:
    save_state_json(tmp_path, default_state_dict())
    before = _snapshot(tmp_path)

    result = state_update(tmp_path, "Status", "Executing", expected_revision="stale")

    assert result.updated is False
    assert result.reason == "revision_conflict"
    assert _snapshot(tmp_path) == before


def test_dry_run_accepts_utf8_content_without_writing(tmp_path: Path) -> None:
    save_state_json(tmp_path, default_state_dict())
    before = _snapshot(tmp_path)
    revision = state_revision(tmp_path)

    result = state_patch(tmp_path, {"Current focus": "费米子产生"}, dry_run=True, expected_revision=revision)

    assert result.updated == ["Current focus"]
    assert _snapshot(tmp_path) == before
    assert state_revision(tmp_path) == revision


def test_cli_dry_run_emits_stable_envelope(tmp_path: Path) -> None:
    save_state_json(tmp_path, default_state_dict())
    before = _snapshot(tmp_path)

    result = _RUNNER.invoke(
        app,
        ["--cwd", str(tmp_path), "--raw", "--dry-run", "state", "update", "Current focus", "费米子产生"],
    )

    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["ok"] is True
    assert payload["changed"] is True
    assert payload["operation"] == "state.update"
    assert payload["revision_before"] == payload["revision_after"]
    assert "GPD/state.json" in payload["files"]
    assert _snapshot(tmp_path) == before


def test_cli_revision_conflict_uses_exit_code_three(tmp_path: Path) -> None:
    save_state_json(tmp_path, default_state_dict())
    before = _snapshot(tmp_path)

    result = _RUNNER.invoke(
        app,
        [
            "--cwd",
            str(tmp_path),
            "--raw",
            "--expected-revision",
            "stale",
            "state",
            "update",
            "Current focus",
            "new focus",
        ],
    )

    assert result.exit_code == 3
    payload = json.loads(result.stdout)
    assert payload["ok"] is False
    assert payload["error"]["code"] == "revision_conflict"
    assert _snapshot(tmp_path) == before


def test_batch_return_updates_validates_then_commits_once(tmp_path: Path) -> None:
    save_state_json(tmp_path, default_state_dict())
    first = tmp_path / "first.md"
    second = tmp_path / "second.md"
    template = "# Return\n\n```yaml\ngpd_return:\n  status: completed\n  files_written: []\n  issues: []\n  next_actions: []\n  decisions:\n    - summary: {summary}\n```\n"
    first.write_text(template.format(summary="First UTF-8 decision"), encoding="utf-8")
    second.write_text(template.format(summary="Second UTF-8 决策"), encoding="utf-8")
    before_revision = state_revision(tmp_path)

    result = _RUNNER.invoke(
        app,
        ["--cwd", str(tmp_path), "--raw", "apply-return-updates", str(first), str(second)],
    )

    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["ok"] is True
    assert payload["changed"] is True
    assert payload["operation"] == "apply-return-updates"
    assert payload["revision_before"] == before_revision
    assert payload["revision_after"] != before_revision
    state_text = (tmp_path / "GPD" / "STATE.md").read_text(encoding="utf-8")
    assert "First UTF-8 decision" in state_text
    assert "Second UTF-8 决策" in state_text
