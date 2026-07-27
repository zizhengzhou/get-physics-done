from __future__ import annotations

from pathlib import Path

from tests.workflow_authority_support import workflow_authority_text

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS_DIR = REPO_ROOT / "src" / "gpd" / "specs" / "workflows"


def _workflow(name: str) -> str:
    if name in {"write-paper.md", "literature-review.md"}:
        return workflow_authority_text(WORKFLOWS_DIR, name)
    return (WORKFLOWS_DIR / name).read_text(encoding="utf-8")


def test_write_paper_verifies_citations_in_current_thread() -> None:
    workflow = _workflow("write-paper.md")

    assert "Return BIBLIOGRAPHY UPDATED or CITATION ISSUES FOUND." not in workflow
    assert 'subagent_type="gpd-bibliographer"' not in workflow
    assert "Audit references in the current thread" in workflow
    assert "Do not report `citation_state: verified`" in workflow
    assert "strict review" in workflow
    assert "reproducibility manifest" in workflow
    assert "`${PAPER_DIR}/CITATION-AUDIT.md`" in workflow
    assert "`GPD/references-status.json`" in workflow
    assert "`${PAPER_DIR}/BIBLIOGRAPHY-AUDIT.json`" in workflow


def test_literature_review_verifies_citations_in_current_thread() -> None:
    workflow = _workflow("literature-review.md")

    assert "Return BIBLIOGRAPHY UPDATED or CITATION ISSUES FOUND." not in workflow
    assert 'subagent_type="gpd-bibliographer"' not in workflow
    assert "Verify every citation collected during the review in the current thread" in workflow
    assert "GPD/literature/{slug}-CITATION-AUDIT.md" in workflow
    assert "GPD/literature/{slug}-CITATION-SOURCES.json" in workflow
    assert "gpd --raw evidence check" in workflow
    assert "**If BIBLIOGRAPHY UPDATED:**" not in workflow


def test_explain_bibliographer_step_routes_on_typed_return_contract() -> None:
    workflow = _workflow("explain.md")

    assert "Return `BIBLIOGRAPHY UPDATED` if all references are verified or corrected." not in workflow
    assert "Return `CITATION ISSUES FOUND` if any references remain uncertain or invalid." not in workflow
    assert "Do not invoke a bibliographer child" in workflow
    assert "mark them `unverified`" in workflow
    assert "GPD/evidence/evidence-pack.md" in workflow
