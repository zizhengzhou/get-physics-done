"""Prompt-budget assertions for the lean verify-work surface."""

from __future__ import annotations

from pathlib import Path

from gpd.core.prompt_diagnostics import build_prompt_surface_report, report_to_dict
from tests.prompt_metrics_support import measure_prompt_surface

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMAND = REPO_ROOT / "src" / "gpd" / "commands" / "verify-work.md"
SOURCE_ROOT = REPO_ROOT / "src" / "gpd"


def test_verify_work_first_turn_is_below_lean_budget() -> None:
    metrics = measure_prompt_surface(COMMAND, src_root=SOURCE_ROOT, path_prefix="/runtime/")

    assert metrics.raw_include_count == 1
    assert metrics.expanded_char_count < 10_000


def test_verify_work_diagnostics_report_one_active_stage_without_violation() -> None:
    payload = report_to_dict(
        build_prompt_surface_report(
            REPO_ROOT,
            surfaces=("command",),
            runtime_names=(),
            include_tests=False,
            include_runtime_projections=False,
        )
    )
    matches = [
        item
        for item in payload["stage_diagnostics"]
        if isinstance(item, dict) and item.get("workflow_id") == "verify-work"
    ]

    assert len(matches) == 1
    workflow = matches[0]
    assert workflow["violation_count"] == 0
    stages = workflow["stages"]
    assert isinstance(stages, list)
    assert [stage["stage_id"] for stage in stages] == ["session_router"]
