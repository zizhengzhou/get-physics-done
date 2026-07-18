"""Focused assertions for the lean verify-work command surface."""

from __future__ import annotations

from pathlib import Path

from gpd.core.frontmatter import extract_frontmatter
from gpd.core.workflow_staging import VERIFY_WORK_STAGE_ALLOWED_TOOLS, load_workflow_stage_manifest
from tests.prompt_metrics_support import measure_prompt_surface

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMAND_PATH = REPO_ROOT / "src" / "gpd" / "commands" / "verify-work.md"
WORKFLOW_PATH = REPO_ROOT / "src" / "gpd" / "specs" / "workflows" / "verify-work" / "session-router.md"
SOURCE_ROOT = REPO_ROOT / "src" / "gpd"


def test_verify_work_wrapper_is_thin_and_mcp_free() -> None:
    text = COMMAND_PATH.read_text(encoding="utf-8")
    metadata, _ = extract_frontmatter(text)
    metrics = measure_prompt_surface(COMMAND_PATH, src_root=SOURCE_ROOT, path_prefix="/runtime/")

    assert text.count("@{GPD_INSTALL_DIR}/workflows/verify-work/session-router.md") == 1
    assert "@{GPD_INSTALL_DIR}/workflows/verify-work.md" not in text
    assert metadata["requires"]["files"] == ["GPD/ROADMAP.md"]
    assert "mcp__gpd_verification" not in text
    assert all(not tool.startswith("mcp__") for tool in VERIFY_WORK_STAGE_ALLOWED_TOOLS)
    assert metrics.expanded_char_count < 10_000


def test_verify_work_registers_one_active_authority() -> None:
    manifest = load_workflow_stage_manifest("verify-work")

    assert manifest.stage_ids() == ("session_router",)
    stage = manifest.stages[0]
    assert stage.loaded_authorities == ("workflows/verify-work/session-router.md",)
    assert stage.writes_allowed == ("GPD/phases/XX-name/XX-VERIFICATION.md",)
    assert stage.next_stages == ()
    assert "workflows/verify-work/gap-repair.md" in stage.must_not_eager_load


def test_verify_work_requires_selection_confirmation_and_one_report() -> None:
    text = WORKFLOW_PATH.read_text(encoding="utf-8")
    compact = " ".join(text.split())

    assert "Options (select all that apply):" in text
    assert "Recommended: [letters selected from the risk inventory" in text
    assert "Topic: Confirm verification run" in text
    assert "Do not execute or delegate checks until the user selects A" in text
    assert "write or replace only" in compact.casefold()
    assert "Do not create competing" in compact
    assert "gap-repair stage" in text
    assert "Do not use MCP as a required path" in text
    assert "Engineering test success and physics validation must be reported separately" in compact
