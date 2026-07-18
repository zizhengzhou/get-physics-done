"""Focused tests for the read-only surface audit."""

from __future__ import annotations

import json
from pathlib import Path

from scripts.surface_audit import (
    artifact_proxy_counts,
    disposition_for,
    extract_session_mentions,
    render_markdown,
    static_reference_counts,
)


def test_session_mentions_only_count_user_and_assistant_turns(tmp_path: Path) -> None:
    session = tmp_path / "session.jsonl"
    records = [
        {"payload": {"type": "system", "content": "$gpd-quick"}},
        {"payload": {"type": "message", "role": "user", "content": "Use $gpd-quick"}},
        {"payload": {"type": "message", "role": "assistant", "content": "gpd-quick completed"}},
        {"payload": {"type": "message", "role": "developer", "content": "gpd-quick"}},
    ]
    session.write_text("\n".join(json.dumps(record) for record in records), encoding="utf-8")

    counts, projects = extract_session_mentions(session, {"gpd-quick"})

    assert counts["gpd-quick"] == 2
    assert projects == set()


def test_artifact_proxy_counts_are_project_and_file_based(tmp_path: Path) -> None:
    project = tmp_path / "project" / "GPD"
    project.mkdir(parents=True)
    (project / "01-CONTEXT.md").write_text("context", encoding="utf-8")
    (project / "01-SUMMARY.md").write_text("summary", encoding="utf-8")

    result = artifact_proxy_counts([project], {"gpd-discuss-phase", "gpd-execute-phase"})

    assert result["gpd-discuss-phase"]["count"] == 1
    assert result["gpd-discuss-phase"]["projects"] == [str(project)]
    assert result["gpd-execute-phase"]["count"] == 1


def test_static_references_are_not_usage_counts(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "workflow.md").write_text("gpd-quick gpd-quick", encoding="utf-8")

    counts = static_reference_counts(source, {"gpd-quick"})

    assert counts["gpd-quick"] == 2


def test_disposition_policy_and_markdown_rendering() -> None:
    assert disposition_for("gpd-settings") == "CLI"
    assert disposition_for("gpd-discuss-phase") == "KEEP"
    report = {
        "surfaces": {
            "gpd-settings": {
                "kind": "skill",
                "disposition": "CLI",
                "usage": {"direct": 1, "artifact_proxy": 0, "artifact_proxy_projects": []},
                "sizes": {
                    "canonical": {"chars": 10},
                    "expanded": {"chars": 20},
                    "installed_projection": {"chars": 30},
                },
            }
        }
    }
    markdown = render_markdown(report)
    assert "gpd-settings" in markdown
    assert "**CLI**" in markdown
