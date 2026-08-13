"""Authority boundaries for the lean, current-thread `plan-phase` workflow."""

from __future__ import annotations

from pathlib import Path

from gpd.core.frontmatter import extract_frontmatter
from gpd.core.workflow_staging import load_workflow_stage_manifest

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMAND_PATH = REPO_ROOT / "src/gpd/commands/plan-phase.md"
WORKFLOWS_DIR = REPO_ROOT / "src/gpd/specs/workflows"
BOOTSTRAP_PATH = WORKFLOWS_DIR / "plan-phase/phase-bootstrap.md"


def test_plan_phase_registers_one_current_thread_authority() -> None:
    manifest = load_workflow_stage_manifest("plan-phase")
    stage = manifest.stage("phase_bootstrap")

    assert manifest.stage_ids() == ("phase_bootstrap",)
    assert stage.mode_paths == ("workflows/plan-phase/phase-bootstrap.md",)
    assert stage.loaded_authorities == ("workflows/plan-phase/phase-bootstrap.md",)
    assert stage.next_stages == ()
    assert stage.writes_allowed == ("GPD/phases",)
    assert "ask_user" in stage.allowed_tools


def test_plan_phase_command_has_no_bound_planner() -> None:
    command = COMMAND_PATH.read_text(encoding="utf-8")
    metadata, _ = extract_frontmatter(command)

    assert "agent" not in metadata
    assert "@{GPD_INSTALL_DIR}/workflows/plan-phase/phase-bootstrap.md" in command
    assert "@{GPD_INSTALL_DIR}/workflows/plan-phase.md" not in command
    assert "Create PLAN.md in the current thread" in command


def test_plan_phase_keeps_retired_orchestration_out_of_the_repository() -> None:
    manifest = load_workflow_stage_manifest("plan-phase")
    stage = manifest.stage("phase_bootstrap")
    workflow = BOOTSTRAP_PATH.read_text(encoding="utf-8")

    assert stage.must_not_eager_load == ()
    for relative in (
        "plan-phase/planner-authoring.md",
        "plan-phase/checker-revision.md",
        "plan-phase/revision-planner-handoff.md",
    ):
        assert not (WORKFLOWS_DIR / relative).exists()
    assert "Do not spawn a planner" in workflow
    assert "Do not create a planner-checker repair loop" in workflow


def test_plan_phase_preserves_scientific_contract_and_user_commit_gate() -> None:
    workflow = BOOTSTRAP_PATH.read_text(encoding="utf-8")

    for fragment in (
        "Fixed requirements",
        "Suggested approach",
        "assumptions",
        "conventions",
        "acceptance criteria",
        "Proof work",
        "numerical work",
        "Plan checking is not automatic",
        "The user, not a checker, decides whether the plan passes",
    ):
        assert fragment in workflow
    assert workflow.index("Do not commit before A") < workflow.index("gpd commit")


def test_plan_phase_late_loads_the_plan_template() -> None:
    command = COMMAND_PATH.read_text(encoding="utf-8")
    workflow = BOOTSTRAP_PATH.read_text(encoding="utf-8")

    assert "templates/plan.md" in command
    assert "Immediately before drafting or revising PLAN files" in workflow
    assert "templates/plan-contract-schema.md` only if" in workflow
    for relative in (
        "plan-phase/research-routing.md",
        "plan-phase/planner-authoring.md",
        "plan-phase/checker-revision.md",
    ):
        assert not (WORKFLOWS_DIR / relative).exists()
