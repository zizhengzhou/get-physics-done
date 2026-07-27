"""Focused assertions for workflow artifact gate hardening."""

from __future__ import annotations

from pathlib import Path

from tests.lifecycle_contract_test_support import assert_semantic_contract as _assert_semantic
from tests.lifecycle_contract_test_support import child_output_check_from_text
from tests.workflow_authority_support import workflow_authority_text

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS_DIR = REPO_ROOT / "src/gpd/specs/workflows"


def _read(name: str) -> str:
    if name.removesuffix(".md") in {"plan-phase", "verify-work"}:
        return workflow_authority_text(WORKFLOWS_DIR, name)
    return (WORKFLOWS_DIR / name).read_text(encoding="utf-8")


def _child_output_check(text: str, check_id: str):
    return child_output_check_from_text(text, check_id)


def test_plan_phase_requires_user_approval_and_validation_before_commit() -> None:
    plan_phase = _read("plan-phase.md")

    _assert_semantic(plan_phase, "plan current-thread authoring", "Do not spawn a planner", "Draft the smallest sufficient plan")
    _assert_semantic(plan_phase, "plan approval", "The user, not a checker", "Do not commit before A", "run focused plan validation")
    assert plan_phase.index("Do not commit before A") < plan_phase.index("run focused plan validation") < plan_phase.index("gpd commit")


def test_execute_phase_wave_return_artifacts_surface_only_after_executor_gate() -> None:
    wave_return = _read("execute-phase/wave-return-checkpoint.md")
    gate = _child_output_check(wave_return, "wave_executor_plan_result")

    assert gate.expected_artifacts[0].path == "${SUMMARY_FILE}"
    assert gate.allowed_roots == ("{phase_dir}",)
    assert gate.freshness is not None
    assert gate.freshness.marker == "$EXECUTOR_HANDOFF_STARTED_AT"
    assert any("--require-files-written" in validator for validator in gate.validators)
    assert any('--fresh-after "$EXECUTOR_HANDOFF_STARTED_AT"' in validator for validator in gate.validators)
    assert any(
        all(fragment in validator for fragment in ("proof-redteam artifact", "status: passed", "proof-bearing"))
        for validator in gate.validators
    )
    assert gate.applicator.command == "gpd --raw apply-return-updates ${SUMMARY_FILE}"
    assert gate.applicator.require_passed_true is True

    check_idx = wave_return.index('id: "wave_executor_plan_result"')
    artifact_idx = wave_return.index("## Artifacts: Wave {N}")
    assert check_idx < artifact_idx
    _assert_semantic(
        wave_return,
        "execute-phase artifact surfacing order",
        "artifacts only after",
        "executor gate",
        "applicator",
    )
    _assert_semantic(
        wave_return,
        "execute-phase artifact surfacing authority",
        "artifact-surfacing.md",
        "artifact class",
        "review priority",
    )
    _assert_semantic(
        wave_return,
        "execute-phase acceptance-test subject artifact",
        "contract deliverable",
        "subject",
        "acceptance test",
    )


def test_verify_work_runs_only_user_confirmed_proof_checks() -> None:
    verify_work = _read("verify-work.md")

    _assert_semantic(verify_work, "verify-work proof selection", "C. Mathematics or proof audit", "Confirm verification run")
    _assert_semantic(verify_work, "verify-work proof evidence", "theorem statement", "hypotheses", "domains/quantifiers", "derivation", "conclusion")
    assert "Do not execute or delegate checks until the user selects A" in verify_work
    assert "Do not invoke a planner, checker repair\nloop" in verify_work


def test_validate_conventions_requires_artifact_and_lock_before_success() -> None:
    validate_conventions = _read("validate-conventions.md")

    _assert_semantic(validate_conventions, "validate-conventions one-shot delegation", "one-shot handoff")
    _assert_semantic(
        validate_conventions,
        "validate-conventions completed status and files-written gate",
        "gpd_return.status: completed",
        "gpd_return.files_written",
    )
    _assert_semantic(validate_conventions, "validate-conventions disk artifact gate", "expected artifact", "disk")
    _assert_semantic(
        validate_conventions,
        "validate-conventions convention artifact and lock",
        "GPD/CONVENTIONS.md",
        "gpd convention list",
        "accepting the update",
    )
    _assert_semantic(
        validate_conventions,
        "validate-conventions artifact and lock verification",
        "Convention artifact",
        "lock",
        "before success",
    )
    _assert_semantic(validate_conventions, "validate-conventions checkpoint return", "options", "checkpoint", "return")
