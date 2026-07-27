"""Focused assertions for the lean quick command contract."""

from __future__ import annotations

from pathlib import Path

from gpd.core.frontmatter import extract_frontmatter
from gpd.core.workflow_staging import load_workflow_stage_manifest

REPO_ROOT = Path(__file__).resolve().parents[2]
QUICK_COMMAND = REPO_ROOT / "src" / "gpd" / "commands" / "quick.md"
QUICK_BOOTSTRAP = REPO_ROOT / "src" / "gpd" / "specs" / "workflows" / "quick" / "task-bootstrap.md"


def test_quick_wrapper_and_manifest_route_only_to_lean_bootstrap() -> None:
    command = QUICK_COMMAND.read_text(encoding="utf-8")
    metadata, _ = extract_frontmatter(command)
    manifest = load_workflow_stage_manifest("quick")

    assert metadata["name"] == "gpd:quick"
    assert "@{GPD_INSTALL_DIR}/workflows/quick/task-bootstrap.md" in command
    assert "@{GPD_INSTALL_DIR}/workflows/quick.md" not in command
    assert "planner" not in str(metadata.get("description", "")).casefold()
    assert manifest.stage_ids() == ("task_bootstrap",)
    assert manifest.stages[0].writes_allowed == ("GPD/quick/NNN-slug/NNN-SUMMARY.md",)


def test_quick_bootstrap_owns_discussion_summary_and_optional_check() -> None:
    bootstrap = QUICK_BOOTSTRAP.read_text(encoding="utf-8")

    assert "brief discussion" in bootstrap.casefold()
    assert "in-chat mini-plan" in bootstrap
    assert "Do not invoke `gpd-planner`" in bootstrap
    assert "Do not invoke `gpd-planner` or write PLAN.md" in bootstrap
    assert "Question 1" in bootstrap
    assert "Question 2" in bootstrap
    assert "SUMMARY.md" in bootstrap
    assert "Optional quick-task check" in bootstrap
