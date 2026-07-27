"""Authority and ownership boundaries for the lean `execute-phase` workflow."""

from __future__ import annotations

from pathlib import Path

from gpd.core.workflow_staging import load_workflow_stage_manifest

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMAND_PATH = REPO_ROOT / "src/gpd/commands/execute-phase.md"
WORKFLOWS_DIR = REPO_ROOT / "src/gpd/specs/workflows"
BOOTSTRAP_PATH = WORKFLOWS_DIR / "execute-phase/phase-bootstrap.md"


def test_execute_phase_registers_one_root_owned_authority() -> None:
    manifest = load_workflow_stage_manifest("execute-phase")
    stage = manifest.stage("phase_bootstrap")

    assert manifest.stage_ids() == ("phase_bootstrap",)
    assert stage.mode_paths == ("workflows/execute-phase/phase-bootstrap.md",)
    assert stage.loaded_authorities == ("workflows/execute-phase/phase-bootstrap.md",)
    assert stage.next_stages == ()
    assert stage.writes_allowed == ("GPD/phases",)
    assert "ask_user" in stage.allowed_tools


def test_execute_phase_command_loads_only_the_active_authority() -> None:
    command = COMMAND_PATH.read_text(encoding="utf-8")

    assert "@{GPD_INSTALL_DIR}/workflows/execute-phase/phase-bootstrap.md" in command
    assert "@{GPD_INSTALL_DIR}/workflows/execute-phase.md" not in command
    assert "current thread chooses direct, sequential, or" in command
    assert "does not automatically verify or close" in command


def test_execute_phase_defers_old_wave_and_closeout_authorities() -> None:
    stage = load_workflow_stage_manifest("execute-phase").stage("phase_bootstrap")
    workflow = BOOTSTRAP_PATH.read_text(encoding="utf-8")
    compact = " ".join(workflow.split())

    assert {
        "workflows/execute-phase/wave-planning.md",
        "workflows/execute-phase/verification-handoff.md",
        "workflows/execute-phase/gap-reverification.md",
        "workflows/execute-phase/closeout.md",
    }.issubset(set(stage.must_not_eager_load))
    for authority in stage.must_not_eager_load:
        assert f"@{{GPD_INSTALL_DIR}}/{authority}" not in workflow
    assert "fixed wave count" in compact
    assert "mandatory parallelism" in compact


def test_execute_phase_preserves_root_flexibility_and_child_boundaries() -> None:
    workflow = BOOTSTRAP_PATH.read_text(encoding="utf-8")

    for fragment in (
        "current thread owns scheduling and retains flexibility",
        "execute ordered, coupled, or small work directly",
        "independent, non-overlapping tasks concurrently",
        "Never invoke `gpd-planner`",
        "do not write `STATE.md`, `state.json`",
        "`ROADMAP.md`, or Git",
        "gpd --raw apply-return-updates RETURN_1.md RETURN_2.md",
        "SUMMARY.md",
    ):
        assert fragment in workflow


def test_execute_phase_stops_before_verification_and_closeout() -> None:
    workflow = BOOTSTRAP_PATH.read_text(encoding="utf-8")

    assert "Topic: Independent post-execution check" in workflow
    assert "Confirm the selected set before dispatch" in workflow
    assert "do not invoke `gpd:verify-work`" in workflow
    assert "mark the phase verified" in workflow
    assert "close/advance the phase" in workflow
    assert "gpd phase complete" not in workflow


def test_legacy_execute_stage_files_are_compatibility_only() -> None:
    active = set(load_workflow_stage_manifest("execute-phase").stage("phase_bootstrap").loaded_authorities)
    for relative in (
        "execute-phase/wave-planning.md",
        "execute-phase/executor-dispatch.md",
        "execute-phase/closeout.md",
    ):
        path = WORKFLOWS_DIR / relative
        assert path.is_file()
        assert f"workflows/{relative}" not in active
