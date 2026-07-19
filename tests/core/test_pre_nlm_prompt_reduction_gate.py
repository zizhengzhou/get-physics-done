"""Prompt-reduction gate against the approved old-main baseline."""

from __future__ import annotations

from pathlib import Path

from tests.prompt_metrics_support import measure_prompt_surface

REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = REPO_ROOT / "src/gpd"
COMMANDS = SOURCE_ROOT / "commands"

# Measured from origin/main@0f417695 with the same expanded-prompt helper.
OLD_MAIN_EXPANDED_CHARS = {
    "discuss-phase": 9_815,
    "plan-phase": 9_088,
    "execute-phase": 5_602,
    "verify-work": 8_001,
    "quick": 8_746,
}


def _expanded_chars(name: str) -> int:
    return measure_prompt_surface(
        COMMANDS / f"{name}.md",
        src_root=SOURCE_ROOT,
        path_prefix="/runtime/",
    ).expanded_char_count


def test_pre_nlm_ordinary_lifecycle_prompt_is_at_least_40_percent_smaller() -> None:
    names = ("discuss-phase", "plan-phase", "execute-phase", "verify-work")
    baseline = sum(OLD_MAIN_EXPANDED_CHARS[name] for name in names)
    current = sum(_expanded_chars(name) for name in names)

    assert current <= baseline * 0.60, f"ordinary lifecycle: current={current}, baseline={baseline}"


def test_pre_nlm_quick_prompt_is_at_least_60_percent_smaller() -> None:
    baseline = OLD_MAIN_EXPANDED_CHARS["quick"]
    current = _expanded_chars("quick")

    assert current <= baseline * 0.40, f"quick: current={current}, baseline={baseline}"
