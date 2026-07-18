"""Prompt and authority contracts for lean execute-phase."""

from __future__ import annotations

from pathlib import Path

from gpd.core.workflow_staging import load_workflow_stage_manifest
from tests.prompt_metrics_support import measure_prompt_surface

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMAND = REPO_ROOT / "src" / "gpd" / "commands" / "execute-phase.md"
WORKFLOW = REPO_ROOT / "src" / "gpd" / "specs" / "workflows" / "execute-phase" / "phase-bootstrap.md"
SOURCE_ROOT = REPO_ROOT / "src" / "gpd"


def test_execute_phase_first_turn_is_thin() -> None:
    command_text = COMMAND.read_text(encoding="utf-8")
    metrics = measure_prompt_surface(COMMAND, src_root=SOURCE_ROOT, path_prefix="/runtime/")

    assert metrics.raw_include_count == 1
    assert metrics.expanded_char_count < 8_000
    assert "@{GPD_INSTALL_DIR}/workflows/execute-phase/phase-bootstrap.md" in command_text
    assert "@{GPD_INSTALL_DIR}/workflows/execute-phase.md" not in command_text
    assert "flexible root-owned scheduling" in command_text


def test_execute_phase_registers_one_active_authority() -> None:
    manifest = load_workflow_stage_manifest("execute-phase")

    assert manifest.stage_ids() == ("phase_bootstrap",)
    stage = manifest.stages[0]
    assert stage.loaded_authorities == ("workflows/execute-phase/phase-bootstrap.md",)
    assert stage.next_stages == ()
    assert "workflows/execute-phase/wave-planning.md" in stage.must_not_eager_load
    assert "workflows/execute-phase/verification-handoff.md" in stage.must_not_eager_load
    assert "workflows/execute-phase/closeout.md" in stage.must_not_eager_load


def test_execute_phase_uses_root_judgment_and_optional_check_boundary() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")

    assert "current thread owns scheduling and retains flexibility" in workflow
    assert "Do not impose a fixed wave count" in workflow
    assert "Never invoke `gpd-planner`" in workflow
    assert "gpd --raw apply-return-updates RETURN_1.md RETURN_2.md" in workflow
    assert "Independent post-execution check" in workflow
    assert "do not invoke `gpd:verify-work`" in workflow
    assert "close/advance the phase" in workflow
