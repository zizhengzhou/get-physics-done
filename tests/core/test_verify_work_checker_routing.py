"""Contracts keeping checker repair loops out of verify-work."""

from pathlib import Path

from tests.workflow_authority_support import workflow_authority_text

REPO_ROOT = Path(__file__).resolve().parents[2]
VERIFY_WORK = REPO_ROOT / "src/gpd/specs/workflows/verify-work.md"


def test_verify_work_routes_on_report_verdicts_not_checker_returns() -> None:
    workflow = workflow_authority_text(VERIFY_WORK.parent, "verify-work")
    compact = " ".join(workflow.split())

    assert "gpd_return.status" not in workflow
    assert "approved_plans" not in workflow
    assert "final status: `passed`, `gaps_found`, `expert_needed`, or `human_needed`" in compact
    assert "Use `passed` only when every required acceptance criterion" in compact


def test_verify_work_reports_gaps_without_starting_gap_checker_loop() -> None:
    workflow = workflow_authority_text(VERIFY_WORK.parent, "verify-work")
    compact = " ".join(workflow.split())

    assert 'id: "verify_work_gap_plan_checker"' not in workflow
    assert "offer numbered next actions: create a gap plan, return to execution, request expert input, or stop" in compact
    assert "Do not invoke a planner, checker repair loop, execute workflow, or phase completion" in compact
    assert "Verification ends after the report and the user's choice of next action" in compact
