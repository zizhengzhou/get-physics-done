from pathlib import Path

from tests.assertion_taxonomy_support import assert_prompt_contracts, machine_exact, semantic_concept

TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "src" / "gpd" / "specs" / "templates"


def test_verification_report_strict_pass_mentions_required_reference_coverage() -> None:
    verification_report = (TEMPLATES_DIR / "verification-report.md").read_text(encoding="utf-8")

    assert_prompt_contracts(
        verification_report,
        machine_exact(
            "verification report status schema fields",
            (
                "`status: passed` is strict",
                "comparison_verdicts",
                "suggested_contract_checks",
                "contract_results",
            ),
        ),
        *semantic_concept(
            "verification report strict pass status semantics",
            required=(
                "every required acceptance criterion has evidence",
                "required decisive comparison remains unresolved",
                "A missing tool or inconclusive calculation is a gap",
                "engineering validation separately from physics",
            ),
        ),
    )
