"""Focused tests for the first CLI-first replacement surface."""

from __future__ import annotations

import json
import os
import subprocess
from contextlib import contextmanager
from pathlib import Path

from typer.testing import CliRunner

from gpd.adapters.runtime_catalog import iter_runtime_descriptors
from gpd.cli import app
from gpd.core.child_return_application import apply_child_return_updates_batch
from gpd.core.maintenance import reapply_patches
from gpd.core.return_contract import GpdReturnEnvelope
from gpd.core.state import (
    default_state_dict,
    generate_state_markdown,
    save_state_json,
    state_revision,
)

RUNNER = CliRunner()
RUNTIME_NAME = next(iter(iter_runtime_descriptors())).runtime_name


def _payload(result, *, exit_code: int = 0) -> dict[str, object]:
    assert result.exit_code == exit_code, result.output
    value = json.loads(result.output)
    assert isinstance(value, dict)
    return value


def _project_marker(root: Path) -> None:
    planning = root / "GPD"
    planning.mkdir(parents=True, exist_ok=True)
    (planning / "PROJECT.md").write_text("# Project\n", encoding="utf-8")


def _file_snapshot(*paths: Path) -> dict[str, tuple[bytes, int] | None]:
    snapshot: dict[str, tuple[bytes, int] | None] = {}
    for path in paths:
        snapshot[path.as_posix()] = (
            (path.read_bytes(), path.stat().st_mtime_ns) if path.exists() else None
        )
    return snapshot


def _write_state_pair(root: Path) -> tuple[Path, Path]:
    planning = root / "GPD"
    planning.mkdir(parents=True, exist_ok=True)
    state = default_state_dict()
    state_json = planning / "state.json"
    state_md = planning / "STATE.md"
    state_json.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    state_md.write_text(generate_state_markdown(state), encoding="utf-8")
    return state_json, state_md


def test_apply_return_updates_single_noop_uses_unified_envelope_without_writes(tmp_path: Path) -> None:
    state_json, state_md = _write_state_pair(tmp_path)
    return_file = tmp_path / "RETURN.md"
    return_file.write_text(
        "# Return\n\n```yaml\n"
        "gpd_return:\n"
        "  status: completed\n"
        "  files_written: []\n"
        "  issues: []\n"
        "  next_actions: []\n"
        "```\n",
        encoding="utf-8",
    )
    before = _file_snapshot(state_json, state_md)

    payload = _payload(
        RUNNER.invoke(app, ["--raw", "--cwd", str(tmp_path), "apply-return-updates", str(return_file)])
    )

    assert payload["ok"] is True
    assert payload["changed"] is False
    assert payload["operation"] == "apply-return-updates"
    assert payload["files"] == []
    assert payload["revision_before"] == payload["revision_after"]
    assert _file_snapshot(state_json, state_md) == before
    assert not state_json.with_suffix(".json.bak").exists()


def test_apply_return_updates_batch_rejects_state_change_after_preview(tmp_path: Path, monkeypatch) -> None:
    state_json, state_md = _write_state_pair(tmp_path)
    envelope = GpdReturnEnvelope(
        status="completed",
        files_written=[],
        issues=[],
        next_actions=[],
        decisions=[{"summary": "child decision"}],
    )
    from gpd.core import child_return_application as application

    real_file_lock = application.file_lock
    injected = False

    @contextmanager
    def inject_before_commit(path: Path):
        nonlocal injected
        with real_file_lock(path):
            if path.resolve(strict=False) == state_json.resolve(strict=False):
                live = json.loads(state_json.read_text(encoding="utf-8"))
                live["concurrent_marker"] = "must-survive"
                state_json.write_text(json.dumps(live, indent=2) + "\n", encoding="utf-8")
                state_md.write_text(generate_state_markdown(live), encoding="utf-8")
                injected = True
            yield

    monkeypatch.setattr(application, "file_lock", inject_before_commit)
    result = apply_child_return_updates_batch(tmp_path, [envelope])

    assert injected is True
    assert result.passed is False
    assert result.errors == ["revision_conflict"]
    assert json.loads(state_json.read_text(encoding="utf-8"))["concurrent_marker"] == "must-survive"


def test_todo_add_list_duplicate_utf8_and_dry_run_are_deterministic(tmp_path: Path) -> None:
    _project_marker(tmp_path)
    add_args = [
        "--cwd",
        str(tmp_path),
        "--raw",
        "todo",
        "add",
        "中文",
        "收敛检查",
        "--area",
        "numerical",
        "--context",
        "保留 UTF-8 研究上下文",
    ]
    first = _payload(RUNNER.invoke(app, add_args))
    assert first["ok"] is True
    assert first["changed"] is True
    assert first["operation"] == "todo.add"
    todo_path = tmp_path / str(first["details"]["path"])
    assert todo_path.exists()
    assert "中文 收敛检查" in todo_path.read_text(encoding="utf-8")

    before = _file_snapshot(todo_path)
    revision = first["revision_after"]
    duplicate = _payload(RUNNER.invoke(app, add_args))
    assert duplicate["ok"] is True
    assert duplicate["changed"] is False
    assert duplicate["files"] == []
    assert duplicate["revision_before"] == revision
    assert duplicate["revision_after"] == revision
    assert _file_snapshot(todo_path) == before

    listed = _payload(
        RUNNER.invoke(
            app,
            ["--cwd", str(tmp_path), "--raw", "todo", "list", "--area", "numerical"],
        )
    )
    assert listed["ok"] is True
    assert listed["todo_count"] == 1
    assert listed["todos"][0]["title"] == "中文 收敛检查"

    dry_run = _payload(
        RUNNER.invoke(
            app,
            [
                "--cwd",
                str(tmp_path),
                "--raw",
                "--dry-run",
                "todo",
                "add",
                "仅预览",
            ],
        )
    )
    assert dry_run["ok"] is True
    assert dry_run["changed"] is True
    assert "dry_run: no files were written" in dry_run["warnings"]
    assert len(list((tmp_path / "GPD" / "todos" / "pending").glob("*.md"))) == 1


def test_todo_expected_revision_conflict_uses_exit_code_three(tmp_path: Path) -> None:
    _project_marker(tmp_path)
    result = RUNNER.invoke(
        app,
        [
            "--cwd",
            str(tmp_path),
            "--raw",
            "--expected-revision",
            "stale",
            "todo",
            "add",
            "new item",
        ],
    )
    payload = _payload(result, exit_code=3)
    assert payload["ok"] is False
    assert payload["error"]["code"] == "revision_conflict"


def test_decisions_filters_are_read_only_and_utf8_safe(tmp_path: Path) -> None:
    _project_marker(tmp_path)
    ledger = tmp_path / "GPD" / "DECISIONS.md"
    ledger.write_text(
        "# Decisions\n\n"
        "| ID | Decision | Phase | Impact |\n"
        "| --- | --- | --- | --- |\n"
        "| D-01 | Use exact solver | 01 | high |\n"
        "| D-02 | 保留中文约定 | 02 | low |\n",
        encoding="utf-8",
    )
    before = _file_snapshot(ledger)

    all_rows = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "decisions"]))
    assert all_rows["count"] == 2
    assert all_rows["filter"] == {"mode": "all", "value": None}

    phase_rows = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "decisions", "02"]))
    assert phase_rows["filter"]["mode"] == "phase"
    assert phase_rows["decisions"][0]["decision"] == "保留中文约定"

    impact_rows = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "decisions", "high"]))
    assert impact_rows["filter"]["mode"] == "impact"
    assert impact_rows["count"] == 1

    keyword_rows = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "decisions", "solver"]))
    assert keyword_rows["filter"]["mode"] == "keyword"
    assert keyword_rows["count"] == 1
    assert _file_snapshot(ledger) == before


def test_phase_show_reports_artifacts_and_verification_without_writing(tmp_path: Path) -> None:
    _project_marker(tmp_path)
    planning = tmp_path / "GPD"
    (planning / "ROADMAP.md").write_text(
        "## Milestone v1.0: Test\n\n"
        "### Phase 1: Baseline\n"
        "**Goal:** Establish the baseline\n",
        encoding="utf-8",
    )
    phase_dir = planning / "phases" / "01-baseline"
    phase_dir.mkdir(parents=True)
    (phase_dir / "01-PLAN.md").write_text("# Plan\n", encoding="utf-8")
    (phase_dir / "01-SUMMARY.md").write_text(
        "---\n"
        'phase: "01"\n'
        'plan: "01"\n'
        "depth: standard\n"
        "provides: []\n"
        'completed: "2026-07-18"\n'
        "one-liner: Baseline established\n"
        "key-files:\n"
        "  - baseline.dat\n"
        "methods:\n"
        "  added:\n"
        "    - exact-solver\n"
        "patterns-established:\n"
        "  - test-first\n"
        "key-decisions:\n"
        "  - Keep exact solver\n"
        "affects:\n"
        "  - phase-2\n"
        "---\n\n# Summary\n\n## Key Results\n\n- Baseline is stable.\n",
        encoding="utf-8",
    )
    (phase_dir / "01-VERIFICATION.md").write_text(
        "---\nphase: 01-baseline\nstatus: passed\nscore: 1/1\n---\n\n# Verification\n",
        encoding="utf-8",
    )
    before = _file_snapshot(*phase_dir.iterdir(), planning / "ROADMAP.md")

    payload = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "phase", "show", "01"]))
    assert payload["ok"] is True
    assert payload["phase"]["phase_number"] == "01"
    assert payload["plans"] == [{"path": "GPD/phases/01-baseline/01-PLAN.md", "complete": True}]
    assert payload["summaries"][0]["one_liner"] == "Baseline established"
    assert payload["verification"]["status"] == "passed"
    assert payload["affects"] == ["phase-2"]
    assert _file_snapshot(*phase_dir.iterdir(), planning / "ROADMAP.md") == before

    missing = RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "phase", "show", "99"])
    missing_payload = _payload(missing, exit_code=5)
    assert missing_payload["error"]["code"] == "phase_not_found"


def test_settings_batch_profile_noop_dry_run_and_revision_conflict(tmp_path: Path) -> None:
    _project_marker(tmp_path)
    config_path = tmp_path / "GPD" / "config.json"

    initial = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "settings"]))
    assert initial["ok"] is True
    assert "model_profile" in initial["supported_keys"]
    assert not config_path.exists()

    updated = _payload(
        RUNNER.invoke(
            app,
            [
                "--cwd",
                str(tmp_path),
                "--raw",
                "settings",
                "--set",
                "model_profile=deep-theory",
                "--set",
                "parallelization=false",
            ],
        )
    )
    assert updated["ok"] is True
    assert updated["changed"] is True
    saved = json.loads(config_path.read_text(encoding="utf-8"))
    assert saved["model_profile"] == "deep-theory"
    assert saved["parallelization"] is False

    before = _file_snapshot(config_path, config_path.with_suffix(".json.bak"))
    duplicate = _payload(
        RUNNER.invoke(
            app,
            [
                "--cwd",
                str(tmp_path),
                "--raw",
                "config",
                "set-profile",
                "deep-theory",
            ],
        )
    )
    assert duplicate["ok"] is True
    assert duplicate["changed"] is False
    assert duplicate["files"] == []
    assert _file_snapshot(config_path, config_path.with_suffix(".json.bak")) == before

    dry_run = _payload(
        RUNNER.invoke(
            app,
            [
                "--cwd",
                str(tmp_path),
                "--raw",
                "--dry-run",
                "settings",
                "--set",
                "model_profile=review",
            ],
        )
    )
    assert dry_run["ok"] is True
    assert dry_run["changed"] is True
    assert "dry_run: no files were written" in dry_run["warnings"]
    assert _file_snapshot(config_path, config_path.with_suffix(".json.bak")) == before

    conflict = RUNNER.invoke(
        app,
        [
            "--cwd",
            str(tmp_path),
            "--raw",
            "--expected-revision",
            "stale",
            "settings",
            "--set",
            "model_profile=review",
        ],
    )
    conflict_payload = _payload(conflict, exit_code=3)
    assert conflict_payload["error"]["code"] == "revision_conflict"


def test_state_compact_noop_dry_run_and_revision_conflict(
    tmp_path: Path,
    state_project_factory,
    large_state_project_factory,
) -> None:
    state_project_factory(tmp_path)
    planning = tmp_path / "GPD"
    state_files = [planning / "STATE.md", planning / "state.json", planning / "state.json.bak"]
    before = _file_snapshot(*state_files)
    no_op = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "state", "compact"]))
    assert no_op["ok"] is True
    assert no_op["changed"] is False
    assert no_op["reason"] == "within_budget"
    assert no_op["files"] == []
    assert _file_snapshot(*state_files) == before

    dry_root = tmp_path / "dry"
    dry_root.mkdir()
    large_state_project_factory(dry_root, extra_lines=200)
    dry_planning = dry_root / "GPD"
    dry_files = [dry_planning / "STATE.md", dry_planning / "state.json", dry_planning / "state.json.bak"]
    dry_before = _file_snapshot(*dry_files, dry_planning / "STATE-ARCHIVE.md")
    dry_run = _payload(
        RUNNER.invoke(app, ["--cwd", str(dry_root), "--raw", "--dry-run", "state", "compact"])
    )
    assert dry_run["ok"] is True
    assert dry_run["changed"] is True
    assert "dry_run: no files were written" in dry_run["warnings"]
    assert _file_snapshot(*dry_files, dry_planning / "STATE-ARCHIVE.md") == dry_before

    conflict = RUNNER.invoke(
        app,
        [
            "--cwd",
            str(dry_root),
            "--raw",
            "--expected-revision",
            "stale",
            "state",
            "compact",
        ],
    )
    conflict_payload = _payload(conflict, exit_code=3)
    assert conflict_payload["error"]["code"] == "revision_conflict"


def test_state_repair_sync_dry_run_preserves_corrupt_pair_on_disk(tmp_path: Path) -> None:
    _project_marker(tmp_path)
    state = default_state_dict()
    save_state_json(tmp_path, state)
    planning = tmp_path / "GPD"
    (planning / "state.json").write_text("{broken\n", encoding="utf-8")
    before = _file_snapshot(planning / "STATE.md", planning / "state.json", planning / "state.json.bak")
    revision = state_revision(tmp_path)

    dry_run = _payload(
        RUNNER.invoke(
            app,
            [
                "--cwd",
                str(tmp_path),
                "--raw",
                "--dry-run",
                "--expected-revision",
                revision,
                "state",
                "repair-sync",
            ],
        )
    )
    assert dry_run["ok"] is True
    assert dry_run["changed"] is True
    assert dry_run["repaired"] is True
    assert "dry_run: no files were written" in dry_run["warnings"]
    assert _file_snapshot(planning / "STATE.md", planning / "state.json", planning / "state.json.bak") == before


def test_record_insight_is_utf8_safe_deduplicated_and_dry_run_aware(tmp_path: Path) -> None:
    _project_marker(tmp_path)
    args = [
        "--cwd",
        str(tmp_path),
        "--raw",
        "record-insight",
        "中文经验：先做收敛测试",
        "--phase",
        "03-numerics",
        "--category",
        "computational-insight",
        "--confidence",
        "high",
        "--prevention",
        "在主扫描前固定网格收敛检查",
    ]
    first = _payload(RUNNER.invoke(app, args))
    assert first["ok"] is True
    assert first["changed"] is True
    assert first["operation"] == "record-insight"
    insights = tmp_path / "GPD" / "INSIGHTS.md"
    assert "中文经验：先做收敛测试" in insights.read_text(encoding="utf-8")

    before = _file_snapshot(insights, insights.with_suffix(".md.bak"))
    duplicate = _payload(RUNNER.invoke(app, args))
    assert duplicate["ok"] is True
    assert duplicate["changed"] is False
    assert duplicate["files"] == []
    assert duplicate["revision_before"] == duplicate["revision_after"]
    assert _file_snapshot(insights, insights.with_suffix(".md.bak")) == before

    dry_run = _payload(
        RUNNER.invoke(
            app,
            [
                "--cwd",
                str(tmp_path),
                "--raw",
                "--dry-run",
                "record-insight",
                "另一个经验",
                "--phase",
                "03-numerics",
                "--prevention",
                "保留测试",
            ],
        )
    )
    assert dry_run["ok"] is True
    assert dry_run["changed"] is True
    assert "dry_run: no files were written" in dry_run["warnings"]
    assert "另一个经验" not in insights.read_text(encoding="utf-8")


def test_record_backtrack_deduplicates_and_promotes_to_insights(tmp_path: Path) -> None:
    _project_marker(tmp_path)
    args = [
        "--cwd",
        str(tmp_path),
        "--raw",
        "record-backtrack",
        "--phase",
        "04-ohmic",
        "--stage",
        "verify",
        "--trigger",
        "Current sign convention failed",
        "--produced",
        "04-01-SUMMARY.md",
        "--why-wrong",
        "The current used the opposite metric convention",
        "--counter-action",
        "Run convention validation before downstream scans",
        "--category",
        "verification-gap",
        "--confidence",
        "high",
        "--promote",
        "--reverted-commit",
        "abc1234",
    ]
    first = _payload(RUNNER.invoke(app, args))
    assert first["ok"] is True
    assert first["changed"] is True
    backtracks = tmp_path / "GPD" / "BACKTRACKS.md"
    insights = tmp_path / "GPD" / "INSIGHTS.md"
    backtrack_text = backtracks.read_text(encoding="utf-8")
    insight_text = insights.read_text(encoding="utf-8")
    assert "04-ohmic" in backtrack_text
    assert "Current sign convention failed" in backtrack_text
    assert "execution-deviation" in insight_text
    assert "Current sign convention failed - The current used the opposite metric convention" in insight_text

    before = _file_snapshot(backtracks, insights, backtracks.with_suffix(".md.bak"), insights.with_suffix(".md.bak"))
    duplicate = _payload(RUNNER.invoke(app, args))
    assert duplicate["ok"] is True
    assert duplicate["changed"] is False
    assert "backtrack already recorded" in duplicate["warnings"]
    assert _file_snapshot(backtracks, insights, backtracks.with_suffix(".md.bak"), insights.with_suffix(".md.bak")) == before

    conflict = RUNNER.invoke(
        app,
        [
            "--cwd",
            str(tmp_path),
            "--raw",
            "--expected-revision",
            "stale",
            "record-backtrack",
            "--phase",
            "04-ohmic",
            "--stage",
            "verify",
            "--trigger",
            "new trigger",
            "--produced",
            "report",
            "--why-wrong",
            "wrong",
            "--counter-action",
            "fix",
            "--category",
            "verification-gap",
        ],
    )
    conflict_payload = _payload(conflict, exit_code=3)
    assert conflict_payload["error"]["code"] == "revision_conflict"


def _git_test(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, "GIT_CONFIG_NOSYSTEM": "1"},
    )
    return result.stdout.strip()


def test_undo_previews_then_reverts_with_checkpoint_in_clean_temp_repo(tmp_path: Path) -> None:
    _git_test(tmp_path, "init")
    _git_test(tmp_path, "config", "user.email", "gpd-tests@example.invalid")
    _git_test(tmp_path, "config", "user.name", "GPD tests")
    artifact = tmp_path / "GPD" / "phases" / "01-baseline" / "01-SUMMARY.md"
    artifact.parent.mkdir(parents=True)
    artifact.write_text("baseline\n", encoding="utf-8")
    _git_test(tmp_path, "add", ".")
    _git_test(tmp_path, "commit", "-m", "docs(gpd): baseline")
    head_before = _git_test(tmp_path, "rev-parse", "HEAD")

    preview = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "undo"]))
    assert preview["ok"] is True
    assert preview["changed"] is False
    assert preview["details"]["reason"] == "confirmation_required"
    assert _git_test(tmp_path, "rev-parse", "HEAD") == head_before
    assert artifact.exists()

    reverted = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "undo", "--yes"]))
    assert reverted["ok"] is True
    assert reverted["changed"] is True
    assert reverted["details"]["checkpoint"].startswith("gpd-checkpoint-undo-")
    assert not artifact.exists()
    assert _git_test(tmp_path, "log", "-1", "--pretty=%s").startswith("undo: revert docs(gpd): baseline")
    assert _git_test(tmp_path, "tag", "--list", "gpd-checkpoint-undo-*")


def test_undo_rejects_dirty_worktree_without_creating_checkpoint(tmp_path: Path) -> None:
    _git_test(tmp_path, "init")
    _git_test(tmp_path, "config", "user.email", "gpd-tests@example.invalid")
    _git_test(tmp_path, "config", "user.name", "GPD tests")
    tracked = tmp_path / "GPD.md"
    tracked.write_text("v1\n", encoding="utf-8")
    _git_test(tmp_path, "add", ".")
    _git_test(tmp_path, "commit", "-m", "docs(gpd): baseline")
    tracked.write_text("dirty\n", encoding="utf-8")

    result = RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "undo", "--yes"])
    payload = _payload(result, exit_code=5)
    assert payload["error"]["code"] == "domain_invariant"
    assert "dirty" in payload["error"]["message"]
    assert not _git_test(tmp_path, "tag", "--list", "gpd-checkpoint-undo-*")


def test_reapply_patches_requires_explicit_confirmation_and_reports_conflicts(tmp_path: Path) -> None:
    config_dir = tmp_path / "runtime"
    patches_dir = tmp_path / "patches"
    source = patches_dir / "get-physics-done" / "commands" / "custom.md"
    source.parent.mkdir(parents=True)
    source.write_text("patched\n", encoding="utf-8")
    (patches_dir / "backup-meta.json").write_text(
        json.dumps({"from_version": "old", "files": ["get-physics-done/commands/custom.md"]}),
        encoding="utf-8",
    )

    preview = _payload(
        RUNNER.invoke(
            app,
            ["--cwd", str(tmp_path), "--raw", "reapply-patches", "--config-dir", str(config_dir), "--patches-dir", str(patches_dir)],
        )
    )
    assert preview["ok"] is True
    assert preview["changed"] is False
    assert preview["details"]["reason"] == "confirmation_required"
    assert not (config_dir / "get-physics-done" / "commands" / "custom.md").exists()

    dry_run = _payload(
        RUNNER.invoke(
            app,
            ["--cwd", str(tmp_path), "--raw", "--dry-run", "reapply-patches", "--yes", "--config-dir", str(config_dir), "--patches-dir", str(patches_dir)],
        )
    )
    assert dry_run["ok"] is True
    assert dry_run["changed"] is True
    assert "dry_run: no files were written" in dry_run["warnings"]
    assert not (config_dir / "get-physics-done" / "commands" / "custom.md").exists()

    applied = _payload(
        RUNNER.invoke(
            app,
            ["--cwd", str(tmp_path), "--raw", "reapply-patches", "--yes", "--config-dir", str(config_dir), "--patches-dir", str(patches_dir)],
        )
    )
    assert applied["ok"] is True
    assert applied["changed"] is True
    target = config_dir / "get-physics-done" / "commands" / "custom.md"
    assert target.read_text(encoding="utf-8") == "patched\n"

    target.write_text("upstream changed\n", encoding="utf-8")
    conflict = RUNNER.invoke(
        app,
        ["--cwd", str(tmp_path), "--raw", "reapply-patches", "--yes", "--config-dir", str(config_dir), "--patches-dir", str(patches_dir)],
    )
    conflict_payload = _payload(conflict, exit_code=5)
    assert conflict_payload["error"]["code"] == "domain_invariant"
    assert target.read_text(encoding="utf-8") == "upstream changed\n"


def test_reapply_patches_preserves_binary_bytes(tmp_path: Path) -> None:
    config_dir = tmp_path / "runtime"
    patches_dir = tmp_path / "patches"
    rel = Path("get-physics-done") / "assets" / "sample.bin"
    source = patches_dir / rel
    source.parent.mkdir(parents=True)
    expected = b"\x89PNG\r\n\x1a\n\xff\x00"
    source.write_bytes(expected)
    (patches_dir / "backup-meta.json").write_text(
        json.dumps({"from_version": "old", "files": [rel.as_posix()]}),
        encoding="utf-8",
    )

    result = reapply_patches(config_dir=config_dir, patches_dir=patches_dir, confirm=True)

    assert result["ok"] is True
    assert result["changed"] is True
    assert (config_dir / rel).read_bytes() == expected


def test_reapply_patches_restores_all_targets_when_one_write_fails(tmp_path: Path, monkeypatch) -> None:
    from gpd.core import maintenance

    config_dir = tmp_path / "runtime"
    patches_dir = tmp_path / "patches"
    rel_a = Path("get-physics-done") / "assets" / "a.bin"
    rel_b = Path("get-physics-done") / "assets" / "b.bin"
    for rel, content in ((rel_a, b"patch-a"), (rel_b, b"patch-b")):
        source = patches_dir / rel
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(content)
    target_a = config_dir / rel_a
    target_b = config_dir / rel_b
    target_a.parent.mkdir(parents=True, exist_ok=True)
    target_a.write_bytes(b"original-a")
    target_b.write_bytes(b"original-b")
    (patches_dir / "backup-meta.json").write_text(
        json.dumps({"files": [rel_a.as_posix(), rel_b.as_posix()]}),
        encoding="utf-8",
    )
    real_atomic_write_bytes = maintenance.atomic_write_bytes
    failed = False

    def fail_second_target(path: Path, content: bytes) -> None:
        nonlocal failed
        if path == target_b and not failed:
            failed = True
            raise OSError("simulated write failure")
        real_atomic_write_bytes(path, content)

    monkeypatch.setattr(maintenance, "atomic_write_bytes", fail_second_target)
    result = reapply_patches(
        config_dir=config_dir,
        patches_dir=patches_dir,
        confirm=True,
        replace_conflicts=True,
    )

    assert result["ok"] is False
    assert result["error"]["code"] == "filesystem_error"
    assert target_a.read_bytes() == b"original-a"
    assert target_b.read_bytes() == b"original-b"


def test_update_requires_trusted_install_provenance_and_supports_dry_run(tmp_path: Path) -> None:
    config_dir = tmp_path / "runtime"
    config_dir.mkdir()
    missing = RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "update", "--config-dir", str(config_dir)])
    missing_payload = _payload(missing, exit_code=5)
    assert missing_payload["error"]["code"] == "domain_invariant"

    (config_dir / "gpd-file-manifest.json").write_text(
        json.dumps({"runtime": RUNTIME_NAME, "install_scope": "local", "explicit_target": True}),
        encoding="utf-8",
    )
    version_dir = config_dir / "get-physics-done"
    version_dir.mkdir()
    (version_dir / "VERSION").write_text("0.1.0\n", encoding="utf-8")
    preview = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "update", "--config-dir", str(config_dir)]))
    assert preview["ok"] is True
    assert preview["changed"] is False
    assert preview["details"]["reason"] == "confirmation_required"
    dry_run = _payload(
        RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "--dry-run", "update", "--yes", "--config-dir", str(config_dir)])
    )
    assert dry_run["ok"] is True
    assert dry_run["changed"] is True
    assert "dry_run: no files were written" in dry_run["warnings"]


def _write_summary(root: Path, phase: str, name: str, provides: list[str], requires: list[str]) -> Path:
    phase_dir = root / "GPD" / "phases" / f"{phase}-{name.lower()}"
    phase_dir.mkdir(parents=True, exist_ok=True)
    summary = phase_dir / f"{phase}-01-SUMMARY.md"
    summary.write_text(
        "---\n"
        f'phase: "{phase}"\n'
        f"name: {name}\n"
        f"provides: {provides!r}\n"
        f"requires: {requires!r}\n"
        "---\n\n# Summary\n\nResult.\n",
        encoding="utf-8",
    )
    return summary


def test_error_patterns_and_graph_are_read_only_utf8_safe(tmp_path: Path) -> None:
    _project_marker(tmp_path)
    patterns = tmp_path / "GPD" / "ERROR-PATTERNS.md"
    patterns.write_text(
        "# Error Patterns\n\n"
        "| Category | Description | Prevention | Phase |\n"
        "| --- | --- | --- | --- |\n"
        "| sign-error | 中文符号错误 | 先做约定检查 | 01 |\n",
        encoding="utf-8",
    )
    _write_summary(tmp_path, "01", "Baseline", ["baseline"], [])
    _write_summary(tmp_path, "02", "Numerics", ["result"], ["baseline", "missing"])

    before = _file_snapshot(patterns, tmp_path / "GPD" / "ROADMAP.md")
    patterns_payload = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "error-patterns", "sign-error"]))
    assert patterns_payload["count"] == 1
    assert patterns_payload["local_patterns"][0]["description"] == "中文符号错误"

    graph_payload = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "graph", "--format", "mermaid"]))
    assert graph_payload["edges"] == [{"from": "01", "to": "02", "label": "baseline"}]
    assert graph_payload["unsatisfied_requirements"] == [{"phase": "02", "requires": "missing"}]
    assert "flowchart LR" in graph_payload["rendered"]
    assert _file_snapshot(patterns, tmp_path / "GPD" / "ROADMAP.md") == before


def test_tour_is_read_only_and_export_honors_dry_run_and_overwrite_guard(tmp_path: Path) -> None:
    _project_marker(tmp_path)
    _write_summary(tmp_path, "01", "Baseline", ["baseline"], [])

    tour_payload = _payload(RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "tour"]))
    assert tour_payload["operation"] == "tour"
    assert tour_payload["read_only"] is True
    assert "gpd:start" in tour_payload["markdown"]

    export_dir = tmp_path / "exports"
    preview = _payload(
        RUNNER.invoke(
            app,
            ["--cwd", str(tmp_path), "--raw", "--dry-run", "export", "--format", "all", "--output-dir", str(export_dir)],
        )
    )
    assert preview["changed"] is True
    assert preview["dry_run"] is True
    assert not export_dir.exists()

    generated = _payload(
        RUNNER.invoke(app, ["--cwd", str(tmp_path), "--raw", "export", "--format", "html", "--output-dir", str(export_dir)])
    )
    assert generated["changed"] is True
    html_path = export_dir / "results.html"
    assert html_path.exists()
    assert "<h1>Project</h1>" in html_path.read_text(encoding="utf-8")

    collision = RUNNER.invoke(
        app,
        ["--cwd", str(tmp_path), "--raw", "export", "--format", "html", "--output-dir", str(export_dir)],
    )
    assert collision.exit_code == 1
    assert "Export exists" in collision.output
