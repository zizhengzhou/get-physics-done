"""Focused assertions for handoff contract unification."""

from __future__ import annotations

from pathlib import Path

from tests.workflow_authority_support import workflow_authority_text

REPO_ROOT = Path(__file__).resolve().parents[2]
TEMPLATES_DIR = REPO_ROOT / "src/gpd/specs/templates"
WORKFLOWS_DIR = REPO_ROOT / "src/gpd/specs/workflows"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_planner_template_routes_on_typed_gpd_return_status_not_heading_markers() -> None:
    prompt = _read(TEMPLATES_DIR / "planner-subagent-prompt.md")

    assert (
        "The markdown headings `## PLANNING COMPLETE`, `## CHECKPOINT REACHED`, and `## PLANNING INCONCLUSIVE` are human-readable labels only."
        in prompt
    )
    assert "Do not route on them; route on `gpd_return.status` and the artifact gate below." in prompt
    assert "gpd_return.status: completed" in prompt
    assert "gpd_return.status: checkpoint" in prompt
    assert "gpd_return.status: blocked" in prompt
    assert "gpd_return.status: failed" in prompt
    assert "gpd_return.files_written" in prompt


def test_plan_phase_keeps_planner_handoffs_out_of_the_active_route() -> None:
    workflow = workflow_authority_text(WORKFLOWS_DIR, "plan-phase.md")

    assert "Do not spawn a planner" in workflow
    assert "gpd_return.status" not in workflow
    assert "planner-subagent-prompt.md" not in workflow
    assert "Plan checking is not automatic" in workflow
    assert "run exactly one risk-matched check" in workflow
    assert "The user, not a checker, decides whether the plan passes" in workflow


def test_research_phase_routes_on_typed_status_and_expected_artifacts() -> None:
    workflow = workflow_authority_text(WORKFLOWS_DIR, "research-phase")

    assert "Child output validation: apply `references/orchestration/child-output-validation.md`" in workflow
    assert "role=`gpd-phase-researcher`" in workflow
    assert "expected=`{phase_dir}/{phase_number}-RESEARCH.md`" in workflow
    assert "references/orchestration/continuation-boundary.md" in workflow
    assert "gpd_return.status: completed" in workflow
    assert "gpd_return.status: checkpoint" in workflow
    assert "gpd_return.status: blocked` or `failed" in workflow
    assert "gpd_return.files_written" in workflow
    assert "If the file is missing, unreadable, or absent from `gpd_return.files_written`" in workflow


def test_map_research_routes_on_typed_status_and_expected_artifacts() -> None:
    workflow = workflow_authority_text(WORKFLOWS_DIR, "map-research")

    assert "Mapper handoff gate: each mapper is one-shot and file-producing." in workflow
    assert "Route on" in workflow
    assert "`gpd_return.files_written` against expected" in workflow
    assert "artifacts before accepting the run" in workflow
    assert workflow.count("<spawn_contract>") >= 4
    assert "shared_state_policy: return_only" in workflow
    assert "gpd_return.status: completed" in workflow
    assert "gpd_return.files_written" in workflow
    assert "gpd --raw config get research_mode" not in workflow
    assert 'RESEARCH_MODE=$(echo "$BOOTSTRAP_INIT" | gpd json get .research_mode --default balanced)' in workflow


def test_verify_work_uses_user_confirmed_scope_and_canonical_report_status() -> None:
    workflow = workflow_authority_text(WORKFLOWS_DIR, "verify-work")

    assert 'gpd frontmatter get "$file" --field session_status' not in workflow
    assert "Topic: Verification scope" in workflow
    assert "Topic: Confirm verification run" in workflow
    assert "Do not execute or delegate checks until the user selects A" in workflow
    assert "Use final status: `passed`," in workflow
    assert "`gaps_found`, `expert_needed`, or `human_needed`" in workflow
    assert "gpd_return.status" not in workflow
    assert (
        "rg -l '^session_status: (validating|diagnosed)$' GPD/phases/*/*-VERIFICATION.md 2>/dev/null | sort | head-5"
        not in workflow
    )
