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


def test_plan_phase_keeps_old_orchestration_out_of_active_prompt() -> None:
    manifest = load_workflow_stage_manifest("plan-phase")
    stage = manifest.stage("phase_bootstrap")
    workflow = BOOTSTRAP_PATH.read_text(encoding="utf-8")

    assert {
        "templates/planner-subagent-prompt.md",
        "workflows/plan-phase/planner-authoring.md",
        "workflows/plan-phase/checker-revision.md",
        "workflows/plan-phase/revision-planner-handoff.md",
    }.issubset(set(stage.must_not_eager_load))
    for authority in stage.must_not_eager_load:
        assert f"@{{GPD_INSTALL_DIR}}/{authority}" not in workflow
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


def test_legacy_plan_stage_files_are_compatibility_only() -> None:
    active = set(load_workflow_stage_manifest("plan-phase").stage("phase_bootstrap").loaded_authorities)
    for relative in (
        "plan-phase/research-routing.md",
        "plan-phase/planner-authoring.md",
        "plan-phase/checker-revision.md",
    ):
        path = WORKFLOWS_DIR / relative
        assert path.is_file()
        assert f"workflows/{relative}" not in active
