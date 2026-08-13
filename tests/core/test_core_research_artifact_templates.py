"""Focused contracts for the low-intervention core research templates."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = ROOT / "src/gpd/specs/templates"
WORKFLOWS = ROOT / "src/gpd/specs/workflows"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_context_template_has_the_eight_approved_scientific_sections() -> None:
    text = _read(TEMPLATES / "context.md")
    compact = " ".join(text.split())
    for heading in (
        "## Research Question",
        "## Scope and Target",
        "## Assumptions",
        "## Conventions and Definitions",
        "## Required Evidence and Prior Results",
        "## Success Criteria",
        "## User Decisions",
        "## Open and Deferred Questions",
    ):
        assert heading in text
    assert "Do not prescribe an execution method unless the user explicitly fixed it" in compact


def test_plan_template_separates_fixed_evidence_from_adaptable_method() -> None:
    text = _read(TEMPLATES / "plan.md")
    for heading in (
        "## Research Objective",
        "## Starting Assumptions and Conventions",
        "## Required Inputs",
        "## Expected Scientific Outputs",
        "## Acceptance Evidence",
        "## Dependencies",
        "## Suggested Approach",
        "## Decision Points and Stopping Conditions",
    ):
        assert heading in text
    assert "guidance unless an" in text
    assert "contract:` block only when" in text


def test_summary_and_phase_note_have_distinct_audiences() -> None:
    summary = _read(TEMPLATES / "summary.md")
    note = _read(TEMPLATES / "phase-note.md")

    assert "compact result and\nprovenance record" in summary
    assert "## Research Record" in summary
    assert "human-readable\nphase narrative" in summary
    assert "Organize the note\nby scientific causality rather than project chronology" in note
    assert "what is established, what is suggested, and what\n   remains necessary" in note
    assert "[Ref needed: ...]" in note


def test_verification_template_reports_each_selected_check_angle() -> None:
    text = _read(TEMPLATES / "verification-report.md")
    for field in ("**Question:**", "**Method:**", "**Evidence:**", "**Conclusion:**", "**Remaining scope:**"):
        assert field in text
    assert "## Cross-Check Synthesis" in text
    assert "physics, mathematics, numerical, convention, literature, or regression checks" in text


def test_templates_are_late_loaded_at_their_write_boundaries() -> None:
    plan = _read(WORKFLOWS / "plan-phase/phase-bootstrap.md")
    execute = _read(WORKFLOWS / "execute-phase/phase-bootstrap.md")
    verify = _read(WORKFLOWS / "verify-work/session-router.md")

    assert "Immediately before drafting or revising PLAN files" in plan
    assert "templates/summary.md` immediately before each plan SUMMARY" in " ".join(execute.split())
    assert "templates/phase-note.md` immediately before writing" in execute
    assert "Immediately before writing, read\n`{GPD_INSTALL_DIR}/templates/verification-report.md`" in verify
