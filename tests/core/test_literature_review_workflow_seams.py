"""Behavior assertions for scoped literature review and optional analyses."""

from __future__ import annotations

from pathlib import Path

from tests.workflow_authority_support import workflow_authority_text

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMANDS_DIR = REPO_ROOT / "src/gpd/commands"
WORKFLOWS_DIR = REPO_ROOT / "src/gpd/specs/workflows"


def test_literature_review_command_stays_thin() -> None:
    command = (COMMANDS_DIR / "literature-review.md").read_text(encoding="utf-8")

    assert "@{GPD_INSTALL_DIR}/workflows/literature-review/review-bootstrap.md" in command
    assert "explicit topic or research question" in command
    assert "review, citation-source sidecar, and citation audit" in command
    assert "Use one literature-reviewer child only when" in command
    assert "gpd-bibliographer" not in command
    assert "gpd commit" not in command


def test_literature_review_asks_before_optional_analyses() -> None:
    workflow = workflow_authority_text(WORKFLOWS_DIR, "literature-review")
    compact = " ".join(workflow.split())

    assert "Options (select all that apply):" in workflow
    for option in (
        "Citation network and intellectual lineages",
        "Active research groups and their current approaches",
        "Complete recent-frontier survey",
        "Evaluate a proposed research idea against prior work",
        "Identify open questions and unresolved disagreements",
        "Compare possible research routes, methods, and feasibility",
        "No additional analysis",
    ):
        assert option in workflow
    assert "Do not run every option by default" in workflow
    assert "ask for confirmation before broadening the search" in compact


def test_literature_review_keeps_nlm_discovery_and_evidence_distinct() -> None:
    workflow = workflow_authority_text(WORKFLOWS_DIR, "literature-review")
    compact = " ".join(workflow.split())

    assert "external `nlm` bridge" in workflow
    assert "their answers are not evidence" in workflow
    assert "supports it at an inspected location" in compact
    assert "GPD/literature/{slug}-REVIEW.md" in workflow
    assert "GPD/literature/{slug}-CITATION-SOURCES.json" in workflow
    assert "GPD/literature/{slug}-CITATION-AUDIT.md" in workflow
    assert "gpd commit" not in workflow
