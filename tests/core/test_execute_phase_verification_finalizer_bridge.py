"""Boundary tests keeping verification construction out of execute-phase."""

from __future__ import annotations

from pathlib import Path

from gpd.core.context import init_execute_phase
from gpd.core.workflow_staging import load_workflow_stage_manifest

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS_DIR = REPO_ROOT / "src/gpd/specs/workflows"
EXECUTE_PHASE_STAGE_DIR = WORKFLOWS_DIR / "execute-phase"


def _write_phase(root: Path) -> None:
    phase_dir = root / "GPD/phases/01-demo"
    phase_dir.mkdir(parents=True)
    (phase_dir / "01-PLAN.md").write_text("# Plan\n", encoding="utf-8")


def test_execute_phase_bootstrap_does_not_build_verification_bridges(tmp_path: Path) -> None:
    _write_phase(tmp_path)

    payload = init_execute_phase(tmp_path, "1", stage="phase_bootstrap")

    assert "verification_report_skeleton_bridge" not in payload
    assert "verification_report_finalizer_bridge" not in payload
    assert payload["staged_loading"]["stage_id"] == "phase_bootstrap"


def test_execute_phase_manifest_has_no_verification_handoff_stage() -> None:
    manifest = load_workflow_stage_manifest("execute-phase")
    stage = manifest.stage("phase_bootstrap")

    assert manifest.stage_ids() == ("phase_bootstrap",)
    assert "verification_report_skeleton_bridge" not in stage.required_init_fields
    assert "verification_report_finalizer_bridge" not in stage.required_init_fields
    assert "workflows/execute-phase/verification-handoff.md" in stage.must_not_eager_load


def test_execute_phase_routes_verification_to_explicit_user_choice() -> None:
    workflow = (EXECUTE_PHASE_STAGE_DIR / "phase-bootstrap.md").read_text(encoding="utf-8")
    compact = " ".join(workflow.split())

    assert "Topic: Independent post-execution check" in compact
    assert "do not invoke `gpd:verify-work`" in compact
    assert "generate VERIFICATION.md" in compact
    assert "mark the phase verified" in compact
    assert "verification_report_finalizer_bridge" not in workflow
    assert "verify-phase.md" not in workflow


def test_legacy_verification_handoff_is_not_an_active_authority() -> None:
    legacy = EXECUTE_PHASE_STAGE_DIR / "verification-handoff.md"
    loaded = set(load_workflow_stage_manifest("execute-phase").stage("phase_bootstrap").loaded_authorities)

    assert legacy.is_file()
    assert "workflows/execute-phase/verification-handoff.md" not in loaded
