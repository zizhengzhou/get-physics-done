"""Contracts for the user-approved lean core research workflows."""

from __future__ import annotations

from pathlib import Path

from gpd.core.frontmatter import extract_frontmatter
from gpd.core.workflow_staging import load_workflow_stage_manifest
from tests.prompt_metrics_support import measure_prompt_surface

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMANDS = REPO_ROOT / "src" / "gpd" / "commands"
WORKFLOWS = REPO_ROOT / "src" / "gpd" / "specs" / "workflows"
SOURCE_ROOT = REPO_ROOT / "src" / "gpd"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_discuss_is_structured_adaptive_and_commits_only_after_approval() -> None:
    workflow = _read(WORKFLOWS / "discuss-phase.md")
    compact = " ".join(workflow.split())

    for fragment in (
        "Question N",
        "Topic:",
        "Description & target:",
        "Options:",
        "(Recommended)",
        "Reason:",
        "There is no hard limit",
        "Group questions into coherent rounds",
        "Do not write or commit until the user selects A",
        "gpd commit",
    ):
        assert fragment in compact
    assert "maximum eight question rounds" not in workflow


def test_plan_is_current_thread_owned_optional_check_and_user_committed() -> None:
    command = _read(COMMANDS / "plan-phase.md")
    workflow = _read(WORKFLOWS / "plan-phase" / "phase-bootstrap.md")
    metadata, _ = extract_frontmatter(command)

    assert "agent" not in metadata
    assert "Do not spawn a planner" in workflow
    assert "Fixed requirements" in workflow
    assert "Suggested approach" in workflow
    assert "Plan checking is not automatic" in workflow
    assert "run exactly one risk-matched check" in workflow
    assert "The user, not a checker, decides whether the plan passes" in workflow
    assert workflow.index("Do not commit before A") < workflow.index("gpd commit")


def test_execute_keeps_root_flexibility_and_stops_before_verify_or_close() -> None:
    workflow = _read(WORKFLOWS / "execute-phase" / "phase-bootstrap.md")
    compact = " ".join(workflow.split())

    for fragment in (
        "current thread owns scheduling and retains flexibility",
        "execute ordered, coupled, or small work directly",
        "independent, non-overlapping tasks concurrently",
        "Never invoke `gpd-planner`",
        "do not write `STATE.md`, `state.json`, `ROADMAP.md`, or Git",
        "gpd --raw apply-return-updates RETURN_1.md RETURN_2.md",
        "Independent post-execution check",
        "do not invoke `gpd:verify-work`",
        "close/advance the phase",
    ):
        assert fragment in compact


def test_verify_requires_multiselect_and_confirmation_and_writes_one_report() -> None:
    command = _read(COMMANDS / "verify-work.md")
    workflow = _read(WORKFLOWS / "verify-work" / "session-router.md")
    compact = " ".join(workflow.split())

    assert "Options (select all that apply):" in workflow
    assert "Recommended: [letters selected from the risk inventory" in workflow
    assert "Topic: Confirm verification run" in workflow
    assert "Do not execute or delegate checks until the user selects A" in workflow
    assert "write or replace only" in compact.casefold()
    assert "Do not create competing" in compact
    assert "Do not invoke a" in workflow and "gap-repair stage" in workflow
    assert "mcp__gpd_verification" not in command


def test_quick_uses_chat_mini_plan_summary_and_optional_check() -> None:
    command = _read(COMMANDS / "quick.md")
    workflow = _read(WORKFLOWS / "quick" / "task-bootstrap.md")

    assert "in-chat mini-plan" in command
    assert "Do not invoke `gpd-planner`" in workflow
    assert "Do not invoke `gpd-planner` or write PLAN.md" in workflow
    assert "Topic: Quick-task execution" in workflow
    assert "SUMMARY.md" in workflow
    assert "Topic: Optional quick-task check" in workflow
    assert "Do not run full phase verification" in workflow


def test_core_manifests_register_only_active_lean_authorities() -> None:
    assert load_workflow_stage_manifest("plan-phase").stage_ids() == ("phase_bootstrap",)
    assert load_workflow_stage_manifest("execute-phase").stage_ids() == ("phase_bootstrap",)
    assert load_workflow_stage_manifest("verify-work").stage_ids() == ("session_router",)
    assert load_workflow_stage_manifest("quick").stage_ids() == ("task_bootstrap",)


def test_core_first_turn_surfaces_stay_below_lean_budgets() -> None:
    budgets = {
        "discuss-phase": 8_000,
        "plan-phase": 8_000,
        "execute-phase": 8_000,
        "verify-work": 10_000,
        "quick": 8_000,
    }
    for name, budget in budgets.items():
        metrics = measure_prompt_surface(COMMANDS / f"{name}.md", src_root=SOURCE_ROOT, path_prefix="/runtime/")
        assert metrics.expanded_char_count < budget, f"{name}: {metrics.expanded_char_count} >= {budget}"
