"""Stage-manifest assertions for the selectable literature-review workflow."""

from __future__ import annotations

import json
from pathlib import Path

from gpd.core.workflow_staging import validate_workflow_stage_manifest_payload
from tests.prompt_metrics_support import measure_prompt_surface

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMANDS_DIR = REPO_ROOT / "src/gpd/commands"
WORKFLOWS_DIR = REPO_ROOT / "src/gpd/specs/workflows"
SOURCE_ROOT = REPO_ROOT / "src/gpd"


def test_literature_review_manifest_uses_three_confirmed_stages() -> None:
    manifest = validate_workflow_stage_manifest_payload(
        json.loads((WORKFLOWS_DIR / "literature-review-stage-manifest.json").read_text(encoding="utf-8")),
        expected_workflow_id="literature-review",
    )

    assert manifest.stage_ids() == ("review_bootstrap", "review_analysis", "completion")
    bootstrap = manifest.stage("review_bootstrap")
    analysis = manifest.stage("review_analysis")
    completion = manifest.stage("completion")

    assert bootstrap.loaded_authorities == ("workflows/literature-review/review-bootstrap.md",)
    assert "reference_artifacts_content" not in bootstrap.required_init_fields
    assert bootstrap.next_stages == ("review_analysis",)

    assert analysis.loaded_authorities == ("workflows/literature-review/review-analysis.md",)
    assert "reference_artifacts_content" not in analysis.required_init_fields
    assert analysis.next_stages == ("completion",)
    assert set(analysis.writes_allowed) == {
        "GPD/literature/slug-REVIEW.md",
        "GPD/literature/slug-CITATION-SOURCES.json",
        "GPD/literature/slug-CITATION-AUDIT.md",
    }

    assert completion.loaded_authorities == ("workflows/literature-review/completion.md",)
    assert completion.next_stages == ()
    assert completion.writes_allowed == ()


def test_literature_review_command_prompt_budget_stays_bounded() -> None:
    command_path = COMMANDS_DIR / "literature-review.md"
    command_text = command_path.read_text(encoding="utf-8")
    metrics = measure_prompt_surface(command_path, src_root=SOURCE_ROOT, path_prefix="/runtime/")

    assert metrics.raw_include_count == 1
    assert "@{GPD_INSTALL_DIR}/workflows/literature-review/review-bootstrap.md" in command_text
    assert "@{GPD_INSTALL_DIR}/workflows/literature-review.md" not in command_text
    assert metrics.expanded_char_count < 12_000
