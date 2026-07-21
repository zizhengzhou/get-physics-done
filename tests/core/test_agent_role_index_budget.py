"""Guard the always-loaded agent role index from context growth."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ROLE_INDEX = REPO_ROOT / "src" / "gpd" / "specs" / "references" / "orchestration" / "agent-role-index.md"
MAX_INDEX_CHARS = 40_000


def test_agent_role_index_stays_below_ten_thousand_token_budget() -> None:
    content = ROLE_INDEX.read_text(encoding="utf-8")
    assert len(content) <= MAX_INDEX_CHARS
