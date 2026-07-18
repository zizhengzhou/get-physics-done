"""Typed staged-init contract tests for active workflow stages."""

from __future__ import annotations

import pytest

from gpd.core.workflow_init_specs import (
    WORKFLOW_INIT_SPECS,
    StagedInitPayloadValidationError,
    StagedInitSpecLookupError,
    get_staged_init_spec,
    validate_staged_init_payload,
)
from gpd.core.workflow_staging import load_workflow_stage_manifest


def _quick_bootstrap_payload() -> dict[str, object]:
    return {
        "commit_docs": True,
        "next_num": 1,
        "slug": "dimensional-check",
        "description": "Check dimensions",
        "date": "2026-07-18",
        "quick_dir": "GPD/quick",
        "task_dir": "GPD/quick/1-dimensional-check",
        "project_exists": True,
        "planning_exists": True,
        "platform": "windows",
        "project_contract_gate": {"authoritative": True},
        "project_contract_load_info": {"status": "loaded"},
        "project_contract_validation": {"valid": True},
    }


def test_registered_specs_match_active_manifest_stages() -> None:
    manifest = load_workflow_stage_manifest("quick")
    registry_keys = {(spec.workflow_id, spec.stage_id, spec.init_spec_id) for spec in WORKFLOW_INIT_SPECS}

    assert registry_keys == {("quick", "task_bootstrap", "quick.task_bootstrap.v1")}
    spec = get_staged_init_spec("quick", "task_bootstrap", "quick.task_bootstrap.v1")
    assert spec.field_names == manifest.stage("task_bootstrap").required_init_fields


def test_removed_quick_stage_specs_are_not_registered() -> None:
    for stage_id in ("task_authoring", "reference_context"):
        with pytest.raises(StagedInitSpecLookupError):
            get_staged_init_spec("quick", stage_id, f"quick.{stage_id}.v1")


def test_validate_accepts_quick_bootstrap_payload_without_mutating_it() -> None:
    payload = _quick_bootstrap_payload()
    original = dict(payload)

    validated = validate_staged_init_payload("quick", "task_bootstrap", "quick.task_bootstrap.v1", payload)

    assert validated is payload
    assert payload == original


def test_validate_rejects_missing_active_field() -> None:
    payload = _quick_bootstrap_payload()
    del payload["description"]

    with pytest.raises(StagedInitPayloadValidationError, match="missing field\\(s\\): description"):
        validate_staged_init_payload("quick", "task_bootstrap", "quick.task_bootstrap.v1", payload)


def test_validate_rejects_removed_planner_fields() -> None:
    payload = _quick_bootstrap_payload()
    payload["planner_model"] = "gpt"

    with pytest.raises(StagedInitPayloadValidationError, match="extra field\\(s\\): planner_model"):
        validate_staged_init_payload("quick", "task_bootstrap", "quick.task_bootstrap.v1", payload)


def test_validate_rejects_obvious_type_drift() -> None:
    payload = _quick_bootstrap_payload()
    payload["project_contract_gate"] = ["visible"]

    with pytest.raises(
        StagedInitPayloadValidationError,
        match="field 'project_contract_gate' expected dict, got list",
    ):
        validate_staged_init_payload("quick", "task_bootstrap", "quick.task_bootstrap.v1", payload)


def test_validate_ignores_staged_loading_shape() -> None:
    payload = _quick_bootstrap_payload()
    staged_loading = {"required_init_fields": "diagnostic-only"}
    payload["staged_loading"] = staged_loading

    validated = validate_staged_init_payload("quick", "task_bootstrap", "quick.task_bootstrap.v1", payload)

    assert validated["staged_loading"] is staged_loading
