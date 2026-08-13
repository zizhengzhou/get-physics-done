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


def test_execute_phase_has_no_retired_wave_or_closeout_authorities() -> None:
    stage = load_workflow_stage_manifest("execute-phase").stage("phase_bootstrap")
    workflow = BOOTSTRAP_PATH.read_text(encoding="utf-8")
    compact = " ".join(workflow.split())

    assert stage.must_not_eager_load == ()
    for relative in (
        "execute-phase/wave-planning.md",
        "execute-phase/verification-handoff.md",
        "execute-phase/gap-reverification.md",
        "execute-phase/closeout.md",
    ):
        assert not (WORKFLOWS_DIR / relative).exists()
    assert "Do not impose waves" in compact


def test_execute_phase_preserves_root_flexibility_and_child_boundaries() -> None:
    workflow = BOOTSTRAP_PATH.read_text(encoding="utf-8")
    compact = " ".join(workflow.split())

    for fragment in (
        "current thread owns scheduling and retains flexibility",
        "small work directly",
        "run only independent tasks concurrently",
        "invoke `gpd-planner`",
        "never write shared state, ROADMAP, or Git",
        "gpd --raw apply-return-updates RETURN_1.md RETURN_2.md",
        "templates/summary.md",
        "templates/phase-note.md",
    ):
        assert fragment in compact


def test_execute_phase_stops_before_verification_and_closeout() -> None:
    workflow = BOOTSTRAP_PATH.read_text(encoding="utf-8")

    assert "Topic: Independent post-execution check" in workflow
    assert "Confirm the selected set before dispatch" in workflow
    assert "do not invoke `gpd:verify-work`" in workflow
    assert "mark the phase verified" in workflow
    assert "close/advance the phase" in workflow
    assert "gpd phase complete" not in workflow


def test_retired_execute_stage_files_are_deleted() -> None:
    for relative in (
        "execute-phase/wave-planning.md",
        "execute-phase/executor-dispatch.md",
        "execute-phase/closeout.md",
    ):
        assert not (WORKFLOWS_DIR / relative).exists()
