"""Focused assertions for execution return application wiring."""

from pathlib import Path

from tests.workflow_authority_support import workflow_authority_text

ROOT = Path(__file__).resolve().parents[2]
EXECUTE_PHASE = ROOT / "src" / "gpd" / "specs" / "workflows" / "execute-phase.md"
EXECUTE_PLAN = ROOT / "src" / "gpd" / "specs" / "workflows" / "execute-plan.md"


def _read(path: Path) -> str:
    if path == EXECUTE_PHASE:
        return workflow_authority_text(ROOT / "src/gpd/specs/workflows", "execute-phase")
    return path.read_text(encoding="utf-8")


def _section(text: str, start_marker: str, end_marker: str | None = None) -> str:
    start = text.index(start_marker)
    if end_marker is None:
        return text[start:]
    end = text.index(end_marker, start)
    return text[start:end]


def _contains_text(text: str, fragment: str) -> bool:
    return fragment in text


def test_execute_phase_uses_canonical_apply_return_updates_path() -> None:
    text = _read(EXECUTE_PHASE)

    assert "apply-return-updates" in text
    assert "validate-return" not in text
    assert "WARNING: validate-return failed" not in text


def test_execute_phase_keeps_artifact_acceptance_root_owned_without_auto_proof_gate() -> None:
    text = _read(EXECUTE_PHASE)

    assert "proof_redteam_gate" not in text
    assert "gpd-check-proof" not in text
    assert "Validate files and claims" in " ".join(text.split())
    assert "apply-return-updates" in text
    assert "Root alone writes shared state and Git" in text


def test_execute_plan_returns_updates_without_applying_shared_state() -> None:
    text = _read(EXECUTE_PLAN)

    assert "gpd apply-return-updates" not in text
    assert "proposed shared-state\nupdates" in text
    assert "owns the phase NOTE, `STATE.md`, `state.json`,\n`ROADMAP.md`, Git" in text


def test_execute_plan_checkpoint_keeps_scope_change_parent_owned() -> None:
    text = _read(EXECUTE_PLAN)

    assert "stop and return a compact checkpoint" in text
    assert "invalidates a fixed premise" in text
    assert "available choices" in text
