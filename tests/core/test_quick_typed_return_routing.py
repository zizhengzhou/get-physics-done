"""Focused contracts for the lean quick-task route."""

from __future__ import annotations

from pathlib import Path

from gpd.core.workflow_staging import load_workflow_stage_manifest

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS_DIR = REPO_ROOT / "src/gpd/specs/workflows"
WORKFLOW_PATH = WORKFLOWS_DIR / "quick/task-bootstrap.md"


def test_quick_uses_one_active_stage_and_one_default_artifact() -> None:
    manifest = load_workflow_stage_manifest("quick")
    stage = manifest.stage("task_bootstrap")

    assert manifest.stage_ids() == ("task_bootstrap",)
    assert stage.next_stages == ()
    assert stage.writes_allowed == ("GPD/quick/NNN-slug/NNN-SUMMARY.md",)
    assert stage.produced_state == ("quick SUMMARY artifact",)


def test_quick_has_no_required_planner_or_plan_return() -> None:
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")

    assert "Do not invoke `gpd-planner`" in workflow
    assert "Do not invoke `gpd-planner` or write PLAN.md" in workflow
    assert "quick_planner_plan" not in workflow
    assert "quick_executor_summary" not in workflow
    assert "Topic: Quick-task execution" in workflow
    assert "Proceed only after A" in workflow


def test_quick_child_use_is_optional_bounded_and_root_applied() -> None:
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    compact = " ".join(workflow.split())

    assert "may use one bounded child when separate context helps" in compact
    assert "returns compact" in compact
    assert "never writes shared state, ROADMAP, or Git" in compact
    assert "Root applies any child return once" in compact
    assert "commits only real changes" in compact


def test_quick_offers_check_without_starting_full_verification() -> None:
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    compact = " ".join(workflow.split())

    assert "Topic: Optional quick-task check" in compact
    assert "Confirm selected checks before running them" in compact
    assert "Do not run full phase verification" in compact
    assert "SUMMARY" in compact
