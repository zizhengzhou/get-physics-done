"""Prompt and authority contracts for lean plan-phase."""

from __future__ import annotations

from pathlib import Path

from gpd.core.frontmatter import extract_frontmatter
from gpd.core.workflow_staging import load_workflow_stage_manifest
from tests.prompt_metrics_support import expanded_prompt_text, measure_prompt_surface

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMAND = REPO_ROOT / "src" / "gpd" / "commands" / "plan-phase.md"
WORKFLOW = REPO_ROOT / "src" / "gpd" / "specs" / "workflows" / "plan-phase" / "phase-bootstrap.md"
SOURCE_ROOT = REPO_ROOT / "src" / "gpd"


def test_plan_phase_command_stays_thin_and_has_no_planner_binding() -> None:
    command_text = COMMAND.read_text(encoding="utf-8")
    metadata, _ = extract_frontmatter(command_text)
    metrics = measure_prompt_surface(COMMAND, src_root=SOURCE_ROOT, path_prefix="/runtime/")

    assert metrics.raw_include_count == 1
    assert metrics.expanded_char_count < 8_000
    assert "@{GPD_INSTALL_DIR}/workflows/plan-phase/phase-bootstrap.md" in command_text
    assert "agent" not in metadata
    assert "Do not\ninvoke a planner" in command_text
    assert "final user approval" in command_text

    expanded = expanded_prompt_text(COMMAND, src_root=SOURCE_ROOT, path_prefix="/runtime/")
    assert "templates/planner-subagent-prompt.md" not in expanded
    assert "Planner prompt:" not in expanded


def test_plan_phase_registers_only_current_thread_authority() -> None:
    manifest = load_workflow_stage_manifest("plan-phase")

    assert manifest.stage_ids() == ("phase_bootstrap",)
    stage = manifest.stages[0]
    assert stage.loaded_authorities == ("workflows/plan-phase/phase-bootstrap.md",)
    assert stage.next_stages == ()
    assert "templates/planner-subagent-prompt.md" in stage.must_not_eager_load
    assert "workflows/plan-phase/planner-authoring.md" in stage.must_not_eager_load


def test_plan_phase_keeps_method_freedom_and_user_acceptance() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")

    assert "Fixed requirements" in workflow
    assert "Suggested approach" in workflow
    assert "Do not spawn a planner" in workflow
    assert "Plan checking is not automatic" in workflow
    assert "run exactly one risk-matched check" in workflow
    assert "The user, not a checker, decides whether the plan passes" in workflow
    assert "Do not commit before A" in workflow
    assert "gpd commit" in workflow
