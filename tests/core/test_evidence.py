from __future__ import annotations

import json
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

from typer.testing import CliRunner

from gpd.cli import app
from gpd.core.evidence import (
    add_source,
    build_pack,
    check_evidence,
    evidence_revision,
    evidence_root,
    init_evidence,
    link_claim,
    nlm_command,
    nlm_delete_notebook,
    nlm_delete_source,
    screen_source,
    verify_source,
)

RUNNER = CliRunner()


def test_evidence_records_are_utf8_and_verified_claims_enter_pack(tmp_path: Path) -> None:
    assert init_evidence(tmp_path)["ok"] is True
    source_result = add_source(
        tmp_path,
        source_id="src-cn",
        locator="https://example.org/论文",
        title="中文标题",
    )
    assert source_result["changed"] is True
    assert screen_source(tmp_path, "src-cn", status="selected", reason="Directly in scope")["ok"] is True
    assert verify_source(tmp_path, "src-cn", verification_status="ready", content_verified=True)["changed"] is True
    assert link_claim(
        tmp_path,
        claim_id="claim-1",
        claim="A precise claim",
        source_id="src-cn",
        locator="p. 4, Eq. (2)",
    )["changed"] is True
    checked = check_evidence(tmp_path)
    assert checked["ok"] is True
    packed = build_pack(tmp_path)
    assert packed["changed"] is True
    content = (evidence_root(tmp_path) / "evidence-pack.md").read_text(encoding="utf-8")
    assert "A precise claim" in content
    assert "Eq. (2)" in content
    assert build_pack(tmp_path)["changed"] is False


def test_noop_source_add_does_not_change_bytes_or_mtime(tmp_path: Path) -> None:
    init_evidence(tmp_path)
    add_source(tmp_path, source_id="src-1", locator="https://example.org", title="Example")
    path = evidence_root(tmp_path) / "sources.jsonl"
    before = (path.read_bytes(), path.stat().st_mtime_ns)
    result = add_source(tmp_path, source_id="src-1", locator="https://example.org", title="Example")
    after = (path.read_bytes(), path.stat().st_mtime_ns)
    assert result["ok"] is True
    assert result["changed"] is False
    assert after == before


def test_repeated_init_is_a_true_noop(tmp_path: Path) -> None:
    init_evidence(tmp_path)
    manifest = evidence_root(tmp_path) / "manifest.json"
    before = (manifest.read_bytes(), manifest.stat().st_mtime_ns)
    result = init_evidence(tmp_path)
    assert result["changed"] is False
    assert (manifest.read_bytes(), manifest.stat().st_mtime_ns) == before


def test_internal_ids_remain_ascii_while_research_text_can_be_chinese(tmp_path: Path) -> None:
    init_evidence(tmp_path)
    result = RUNNER.invoke(
        app,
        [
            "--raw",
            "--cwd",
            str(tmp_path),
            "evidence",
            "source",
            "add",
            "--source-id",
            "来源一",
            "--locator",
            "本地/论文.pdf",
            "--title",
            "中文研究资料",
        ],
        catch_exceptions=False,
    )
    assert result.exit_code == 2
    assert json.loads(result.output)["error"]["code"] == "schema_error"


def test_unverified_sources_cannot_support_claims(tmp_path: Path) -> None:
    init_evidence(tmp_path)
    add_source(tmp_path, source_id="src-1", locator="https://example.org")
    link_claim(tmp_path, claim_id="claim-1", claim="Unsupported", source_id="src-1", locator="abstract")
    result = check_evidence(tmp_path)
    assert result["ok"] is False
    assert result["error"]["code"] == "domain_invariant"  # type: ignore[index]
    assert "unverified source" in " ".join(result["details"]["blockers"])  # type: ignore[index]


def test_read_only_check_does_not_initialize_missing_directory(tmp_path: Path) -> None:
    result = check_evidence(tmp_path)
    assert result["ok"] is True
    assert not evidence_root(tmp_path).exists()


def test_dry_run_source_add_does_not_initialize_missing_directory(tmp_path: Path) -> None:
    result = add_source(tmp_path, locator="https://example.org", dry_run=True)
    assert result["ok"] is True
    assert result["changed"] is True
    assert result["files"] == []
    assert result["revision_before"] == result["revision_after"]
    assert not evidence_root(tmp_path).exists()


def test_evidence_init_is_idempotent_and_never_erases_records(tmp_path: Path) -> None:
    init_evidence(tmp_path)
    add_source(tmp_path, source_id="src-keep", locator="https://example.org/keep")

    result = init_evidence(tmp_path)

    assert result["ok"] is True
    assert result["changed"] is False
    sources = (evidence_root(tmp_path) / "sources.jsonl").read_text(encoding="utf-8")
    assert "src-keep" in sources


def test_expected_revision_is_checked_inside_evidence_mutation_lock(tmp_path: Path, monkeypatch) -> None:
    from gpd.core import evidence

    init_evidence(tmp_path)
    expected = evidence_revision(tmp_path)
    root = evidence_root(tmp_path)
    real_file_lock = evidence.file_lock
    injected = False

    @contextmanager
    def inject_before_mutation(path: Path):
        nonlocal injected
        with real_file_lock(path):
            if path.name == ".mutation" and not injected:
                record = {
                    "source_id": "src-concurrent",
                    "locator": "https://example.org/concurrent",
                    "title": "",
                    "kind": "other",
                    "verification_status": "unchecked",
                    "content_verified": False,
                    "paper_id": None,
                    "notebook_id": None,
                    "external_source_id": None,
                    "notes": "",
                    "recorded_at": "2026-01-01T00:00:00Z",
                }
                (root / "sources.jsonl").write_text(
                    json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
                    encoding="utf-8",
                )
                injected = True
            yield

    monkeypatch.setattr(evidence, "file_lock", inject_before_mutation)
    result = add_source(
        tmp_path,
        source_id="src-requested",
        locator="https://example.org/requested",
        expected_revision=expected,
    )

    assert result["ok"] is False
    assert result["error"]["code"] == "revision_conflict"
    sources = (root / "sources.jsonl").read_text(encoding="utf-8")
    assert "src-concurrent" in sources
    assert "src-requested" not in sources


def test_cli_expected_revision_rejects_stale_evidence_mutation(tmp_path: Path) -> None:
    init = RUNNER.invoke(app, ["--raw", "--cwd", str(tmp_path), "evidence", "init"], catch_exceptions=False)
    assert init.exit_code == 0
    payload = json.loads(init.output)
    revision = payload["revision_after"]
    add = RUNNER.invoke(
        app,
        ["--raw", "--cwd", str(tmp_path), "evidence", "source", "add", "--locator", "https://example.org"],
        catch_exceptions=False,
    )
    assert add.exit_code == 0
    stale = RUNNER.invoke(
        app,
        [
            "--raw",
            "--cwd",
            str(tmp_path),
            "--expected-revision",
            revision,
            "evidence",
            "source",
            "add",
            "--locator",
            "https://example.net",
        ],
        catch_exceptions=False,
    )
    assert stale.exit_code == 3
    assert json.loads(stale.output)["error"]["code"] == "revision_conflict"


def test_notebooklm_delete_requires_explicit_confirmation() -> None:
    result = nlm_delete_source(["source-1"], confirmed=False)
    assert result["ok"] is False
    assert result["error"]["code"] == "schema_error"  # type: ignore[index]
    notebook_result = nlm_delete_notebook("notebook-1", confirmed=False)
    assert notebook_result["ok"] is False
    assert notebook_result["error"]["code"] == "schema_error"  # type: ignore[index]


def test_missing_nlm_is_a_recoverable_external_error(monkeypatch) -> None:
    monkeypatch.setattr("gpd.core.evidence.shutil.which", lambda _name: None)
    result = nlm_command(["source", "list", "notebook"])
    assert result["ok"] is False
    assert result["error"]["code"] == "external_tool_error"  # type: ignore[index]


def test_nlm_bridge_does_not_write_local_evidence_files(tmp_path: Path, monkeypatch) -> None:
    import gpd.core.evidence as evidence

    monkeypatch.setattr(evidence.shutil, "which", lambda _name: "nlm.exe")
    monkeypatch.setattr(
        evidence.subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(returncode=0, stdout='{"answer":"discovery"}', stderr=""),
    )

    result = evidence.nlm_command(["notebook", "query", "nb-1", "question", "--json"])

    assert result["ok"] is True
    assert result["changed"] is False
    assert result["files"] == []
    assert not (tmp_path / "GPD" / "evidence").exists()


def test_ready_requires_nonempty_content_check_and_metadata_is_never_evidence(tmp_path: Path) -> None:
    init_evidence(tmp_path)
    invalid = RUNNER.invoke(
        app,
        [
            "--raw",
            "--cwd",
            str(tmp_path),
            "evidence",
            "source",
            "add",
            "--locator",
            "https://arxiv.org/abs/1234.5678",
            "--verification-status",
            "ready",
        ],
        catch_exceptions=False,
    )
    assert invalid.exit_code == 2
    add_source(
        tmp_path,
        source_id="metadata",
        locator="https://arxiv.org/abs/1234.5678",
        kind="metadata_only",
        verification_status="ready",
        content_verified=True,
    )
    link_claim(tmp_path, claim_id="claim-metadata", claim="Metadata claim", source_id="metadata", locator="abstract")
    assert check_evidence(tmp_path)["ok"] is False


def test_selected_arxiv_work_requires_html_and_pdf_coverage(tmp_path: Path) -> None:
    init_evidence(tmp_path)
    add_source(
        tmp_path,
        source_id="html",
        locator="https://arxiv.org/html/1234.5678",
        kind="arxiv_html_preferred",
        paper_id="1234.5678",
        verification_status="ready",
        content_verified=True,
    )
    screen_source(tmp_path, "html", status="selected", reason="Key paper")
    assert "lacks PDF coverage" in " ".join(check_evidence(tmp_path)["details"]["blockers"])  # type: ignore[index]
    add_source(
        tmp_path,
        source_id="pdf",
        locator="https://arxiv.org/pdf/1234.5678",
        kind="arxiv_pdf",
        paper_id="1234.5678",
        verification_status="ready",
        content_verified=True,
    )
    screen_source(tmp_path, "pdf", status="selected", reason="Full-text fallback")
    assert check_evidence(tmp_path)["ok"] is True
