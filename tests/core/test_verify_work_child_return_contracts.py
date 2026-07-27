"""Verification helper and lean routing contracts."""

from __future__ import annotations

from pathlib import Path

from gpd.core.context import (
    _build_proof_redteam_finalizer_bridge,
    _build_verification_report_finalizer_bridge,
    _build_verification_report_skeleton_bridge,
)
from gpd.core.workflow_staging import load_workflow_stage_manifest

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOW_PATH = REPO_ROOT / "src/gpd/specs/workflows/verify-work/session-router.md"


def test_verify_work_inventory_bridge_exposes_writer_command_and_preview_command(tmp_path: Path) -> None:
    phase_info = {
        "directory": "GPD/phases/01-setup",
        "phase_number": "01",
        "plans": ["01-PLAN.md"],
    }

    bridge = _build_verification_report_skeleton_bridge(tmp_path, phase_info)

    assert bridge["skeleton_command"] == (
        f"gpd verification-report skeleton {(tmp_path / 'GPD/phases/01-setup/01-PLAN.md').as_posix()} --format markdown"
    )
    assert bridge["writer_command"] == (
        f"gpd verification-report skeleton {(tmp_path / 'GPD/phases/01-setup/01-PLAN.md').as_posix()} "
        f"--write --output {(tmp_path / 'GPD/phases/01-setup/01-VERIFICATION.md').as_posix()} --force "
        "--body-file BODY.md --validate contract"
    )
    assert bridge["supported_statuses"] == ["gaps_found"]
    assert bridge["gap_report_skeleton_command"] == bridge["skeleton_command"]
    assert bridge["gap_report_writer_command"] == bridge["writer_command"]
    assert "gap-report-only" in str(bridge["status_policy"])
    body_contract = str(bridge["body_contract"])
    for fragment in ("`BODY.md` is body-only Markdown", "fenced executed", "PASS", "FAIL", "INCONCLUSIVE"):
        assert fragment in body_contract
    assert "--raw" not in str(bridge["skeleton_command"])
    assert "preview context only" in str(bridge["fallback_rule"])
    assert "hand-author or reflow VERIFICATION.md frontmatter" in str(bridge["fallback_rule"])


def test_verify_work_finalizer_bridges_expose_helper_commands(tmp_path: Path) -> None:
    phase_info = {
        "directory": "GPD/phases/01-setup",
        "phase_number": "01",
        "plans": ["01-PLAN.md"],
    }

    verification_bridge = _build_verification_report_finalizer_bridge(tmp_path, phase_info)
    proof_bridge = _build_proof_redteam_finalizer_bridge(tmp_path, phase_info)

    assert verification_bridge["command_name"] == "gpd verification-report finalize"
    assert verification_bridge["writer_command_template"] == (
        f"gpd verification-report finalize {(tmp_path / 'GPD/phases/01-setup/01-PLAN.md').as_posix()} "
        f"--patch PATCH.json --body-file BODY.md --output "
        f"{(tmp_path / 'GPD/phases/01-setup/01-VERIFICATION.md').as_posix()} --validate contract --force"
    )
    assert verification_bridge["supported_statuses"] == [
        "passed",
        "gaps_found",
        "expert_needed",
        "human_needed",
    ]
    assert "Do not hand-author VERIFICATION.md YAML" in str(verification_bridge["status_policy"])
    assert proof_bridge["command_name"] == "gpd proof-redteam finalize"
    assert proof_bridge["supported_statuses"] == ["passed"]
    assert "gpd proof-redteam finalize" in str(proof_bridge["writer_command_template"])


def test_verify_work_registers_one_report_authority() -> None:
    manifest = load_workflow_stage_manifest("verify-work")
    stage = manifest.stage("session_router")

    assert manifest.stage_ids() == ("session_router",)
    assert stage.next_stages == ()
    assert stage.writes_allowed == ("GPD/phases/XX-name/XX-VERIFICATION.md",)
    assert stage.produced_state == ("authoritative VERIFICATION.md",)
    assert "workflows/verify-work/gap-repair.md" in stage.must_not_eager_load


def test_verify_work_confirms_scope_before_any_check() -> None:
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")

    select_at = workflow.index("Topic: Verification scope")
    confirm_at = workflow.index("Topic: Confirm verification run")
    run_at = workflow.index("## 3. Run only the confirmed checks")
    assert select_at < confirm_at < run_at
    assert "Options (select all that apply):" in workflow
    assert "Do not execute or delegate checks until the user selects A" in workflow
    assert "Explicit command flags preselect matching options but never bypass" in workflow


def test_verify_work_keeps_scientific_and_engineering_evidence_distinct() -> None:
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    compact = " ".join(workflow.split())

    for fragment in (
        "signs, dimensions, normalizations",
        "theorem statement, hypotheses, domains/quantifiers",
        "convergence behavior, numerical error, stability",
        "notation, units, sign conventions",
        "compared with the named baseline",
        "Engineering test success and physics validation must be reported separately",
    ):
        assert fragment in compact
    assert "A missing tool or inconclusive calculation is a verification gap, not a pass" in compact


def test_verify_work_writes_one_fail_closed_report_without_auto_repair() -> None:
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    compact = " ".join(workflow.split())

    assert "Write or replace only" in compact
    assert "Do not create competing verifier" in compact
    assert "Use `passed` only when every required acceptance criterion" in compact
    assert "Do not invoke a planner, checker repair loop" in compact
    assert "Verification ends after the report and the user's choice of next action" in compact
    assert "gpd --raw state record-verification" not in workflow
    assert "gpd phase complete" not in workflow
