"""Vendor-neutral evidence records and NotebookLM CLI integration.

The evidence directory is deliberately independent from any notebook vendor.
NotebookLM answers are discovery/analysis output; only verified source records
and claim links are eligible for the generated evidence pack.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from gpd.core.errors import ValidationError
from gpd.core.mutation import files_revision
from gpd.core.utils import atomic_write, file_lock

EVIDENCE_DIR = Path("GPD") / "evidence"
SOURCES_FILE = "sources.jsonl"
SCREENING_FILE = "screening.jsonl"
LINKS_FILE = "links.jsonl"
PACK_FILE = "evidence-pack.md"
GRAPH_FILE = "graph.json"
MANIFEST_FILE = "manifest.json"

VALID_SCREENING = {"pending", "selected", "skipped", "duplicate", "out-of-scope"}
VALID_VERIFICATION = {
    "ready",
    "unchecked",
    "failed_import",
    "empty_import",
    "metadata_only",
    "missing_from_notebook",
}
EVIDENCE_SOURCE_STATUSES = {"ready"}
ARXIV_HTML_KINDS = {"arxiv_html_preferred", "arxiv_html_fallback"}
VALID_SUPPORT = {"supports", "contradicts", "qualifies"}
VALID_CONFIDENCE = {"low", "medium", "high"}
_INTERNAL_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")
_KIND_RE = re.compile(r"^[a-z][a-z0-9_]*$")


def evidence_root(project_root: Path) -> Path:
    return project_root / EVIDENCE_DIR


def _revision(root: Path) -> str:
    files = [
        path
        for path in root.rglob("*")
        if path.is_file() and not path.name.endswith(".lock") and path.name != ".mutation"
    ] if root.exists() else []
    return files_revision(files or [root / ".empty"])


def evidence_revision(project_root: Path) -> str:
    """Return the byte revision of evidence records, excluding lock sidecars."""
    return _revision(evidence_root(project_root))


def _now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _canonical_id(prefix: str, values: object) -> str:
    encoded = json.dumps(values, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return f"{prefix}-{hashlib.sha256(encoded).hexdigest()[:16]}"


def _validate_internal_id(value: str, field: str) -> str:
    normalized = value.strip()
    if not _INTERNAL_ID_RE.fullmatch(normalized):
        raise ValidationError(f"{field} must be a non-empty ASCII identifier")
    return normalized


def _json_line(record: dict[str, object]) -> str:
    return json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _read_jsonl(path: Path) -> list[dict[str, object]]:
    if not path.exists():
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValidationError(f"Cannot read evidence file {path}: {exc}") from exc
    records: list[dict[str, object]] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValidationError(f"Invalid JSON in {path.name}:{line_no}: {exc.msg}") from exc
        if not isinstance(item, dict):
            raise ValidationError(f"Evidence record in {path.name}:{line_no} must be an object")
        records.append(item)
    return records


def _write_text_if_changed(path: Path, content: str) -> bool:
    try:
        old = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        old = None
    except (OSError, UnicodeDecodeError) as exc:
        raise ValidationError(f"Cannot read {path}: {exc}") from exc
    if old == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    if old is not None:
        atomic_write(path.with_suffix(path.suffix + ".bak"), old)
    atomic_write(path, content)
    return True


def _write_jsonl(path: Path, records: list[dict[str, object]]) -> bool:
    content = "".join(_json_line(record) + "\n" for record in records)
    with file_lock(path):
        return _write_text_if_changed(path, content)


def _envelope(
    operation: str,
    *,
    root: Path,
    changed: bool,
    files: list[str] | None = None,
    details: dict[str, object] | None = None,
    warnings: list[str] | None = None,
    error: dict[str, object] | None = None,
) -> dict[str, object]:
    before = _revision(root)
    # Callers pass the pre-mutation revision in details when they need exact
    # optimistic concurrency; evidence records otherwise use tree revisions.
    revision_before = (details or {}).pop("revision_before", None)
    revision_after = _revision(root)
    payload: dict[str, object] = {
        "ok": error is None,
        "changed": changed,
        "operation": operation,
        "files": files or [],
        "revision_before": revision_before or before,
        "revision_after": revision_after,
        "warnings": warnings or [],
    }
    if details:
        payload["details"] = details
    if error:
        payload["error"] = error
    return payload


def _records_path(root: Path, filename: str) -> Path:
    return root / filename


def _revision_conflict(root: Path, operation: str, expected_revision: str | None) -> dict[str, object] | None:
    current = _revision(root)
    if expected_revision is None or expected_revision == current:
        return None
    return _envelope(
        operation,
        root=root,
        changed=False,
        details={"revision_before": current},
        error={
            "code": "revision_conflict",
            "message": "Evidence revision does not match --expected-revision",
            "expected_revision": expected_revision,
        },
    )


def _init_evidence_locked(root: Path) -> tuple[bool, list[str]]:
    files = [SOURCES_FILE, SCREENING_FILE, LINKS_FILE, PACK_FILE, GRAPH_FILE, MANIFEST_FILE]
    root.mkdir(parents=True, exist_ok=True)
    changed = False
    for filename in (SOURCES_FILE, SCREENING_FILE, LINKS_FILE):
        path = root / filename
        if not path.exists():
            changed |= _write_text_if_changed(path, "")
    pack_path = root / PACK_FILE
    if not pack_path.exists():
        changed |= _write_text_if_changed(pack_path, "# Evidence Pack\n\nNo verified evidence has been recorded.\n")
    graph_path = root / GRAPH_FILE
    if not graph_path.exists():
        changed |= _write_text_if_changed(graph_path, json.dumps({"nodes": [], "edges": []}, indent=2) + "\n")
    manifest_path = root / MANIFEST_FILE
    if not manifest_path.exists():
        changed |= _write_text_if_changed(
            manifest_path,
            json.dumps({"schema_version": 1, "created_at": _now(), "files": files}, indent=2, ensure_ascii=False) + "\n",
        )
    return changed, files


def init_evidence(
    project_root: Path,
    *,
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    root = evidence_root(project_root)
    before = _revision(root)
    files = [SOURCES_FILE, SCREENING_FILE, LINKS_FILE, PACK_FILE, GRAPH_FILE, MANIFEST_FILE]
    conflict = _revision_conflict(root, "evidence.init", expected_revision)
    if conflict is not None:
        return conflict
    if dry_run:
        changed = not root.exists() or any(not (root / filename).exists() for filename in files)
        return _envelope(
            "evidence.init",
            root=root,
            changed=changed,
            details={"revision_before": before},
            warnings=["dry_run: no files were written"] if changed else [],
        )
    with file_lock(root / ".mutation"):
        conflict = _revision_conflict(root, "evidence.init", expected_revision)
        if conflict is not None:
            return conflict
        before = _revision(root)
        changed, files = _init_evidence_locked(root)
        return _envelope(
            "evidence.init",
            root=root,
            changed=changed,
            files=[f"GPD/evidence/{filename}" for filename in files] if changed else [],
            details={"revision_before": before},
        )


def _ensure_root(project_root: Path) -> Path:
    root = evidence_root(project_root)
    if not (root / MANIFEST_FILE).exists():
        _init_evidence_locked(root)
    return root


def _append_record(
    project_root: Path,
    filename: str,
    record: dict[str, object],
    *,
    dry_run: bool = False,
    expected_revision: str | None = None,
    required_source_id: str | None = None,
) -> dict[str, object]:
    root = evidence_root(project_root)
    if dry_run:
        conflict = _revision_conflict(root, f"evidence.{filename.removesuffix('.jsonl')}.add", expected_revision)
        if conflict is not None:
            return conflict
        if required_source_id is not None and not any(
            str(item.get("source_id")) == required_source_id for item in list_sources(project_root)
        ):
            raise ValidationError(f"Unknown source_id: {required_source_id}")
        return _append_record_locked(root, filename, record, dry_run=True)
    with file_lock(root / ".mutation"):
        before = _revision(root)
        conflict = _revision_conflict(root, f"evidence.{filename.removesuffix('.jsonl')}.add", expected_revision)
        if conflict is not None:
            return conflict
        if not root.exists():
            _ensure_root(project_root)
        if required_source_id is not None and not any(
            str(item.get("source_id")) == required_source_id for item in list_sources(project_root)
        ):
            raise ValidationError(f"Unknown source_id: {required_source_id}")
        return _append_record_locked(root, filename, record, dry_run=False, revision_before=before)


def _append_record_locked(
    root: Path,
    filename: str,
    record: dict[str, object],
    *,
    dry_run: bool,
    revision_before: str | None = None,
) -> dict[str, object]:
    path = _records_path(root, filename)
    before = revision_before or _revision(root)
    records = _read_jsonl(path)
    key = str(record.get("source_id") or record.get("claim_id") or record.get("link_id") or record.get("screening_id"))
    existing = next((item for item in records if str(item.get("source_id") or item.get("claim_id") or item.get("link_id") or item.get("screening_id")) == key), None)
    operation_name = {SOURCES_FILE: "source", SCREENING_FILE: "screen", LINKS_FILE: "link"}.get(filename, filename.removesuffix(".jsonl"))
    if existing is not None:
        comparable_existing = {key: value for key, value in existing.items() if key not in {"recorded_at"}}
        comparable_record = {key: value for key, value in record.items() if key not in {"recorded_at"}}
        if comparable_existing == comparable_record:
            return _envelope(f"evidence.{operation_name}.add", root=root, changed=False, details={"revision_before": before, "record": existing})
        return _envelope(
            f"evidence.{operation_name}.add",
            root=root,
            changed=False,
            details={"revision_before": before},
            error={"code": "schema_error", "message": f"Record {key} already exists with different content"},
        )
    if dry_run:
        return _envelope(f"evidence.{operation_name}.add", root=root, changed=True, details={"revision_before": before, "record": record}, warnings=["dry_run: no files were written"])
    records.append(record)
    _write_jsonl(path, records)
    return _envelope(f"evidence.{operation_name}.add", root=root, changed=True, files=[f"GPD/evidence/{filename}"], details={"revision_before": before, "record": record})


def add_source(
    project_root: Path,
    *,
    locator: str,
    source_id: str | None = None,
    title: str = "",
    kind: str = "other",
    verification_status: str = "unchecked",
    content_verified: bool = False,
    paper_id: str | None = None,
    notebook_id: str | None = None,
    external_source_id: str | None = None,
    notes: str = "",
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    locator = locator.strip()
    if not locator:
        raise ValidationError("source locator must not be empty")
    if verification_status not in VALID_VERIFICATION:
        raise ValidationError(f"verification_status must be one of {sorted(VALID_VERIFICATION)}")
    if verification_status == "ready" and not content_verified:
        raise ValidationError("ready sources require content_verified=true after a non-empty content check")
    if not _KIND_RE.fullmatch(kind):
        raise ValidationError("kind must be a lowercase ASCII enum token")
    if paper_id is not None and (not paper_id.isascii() or not paper_id.strip() or any(ch.isspace() for ch in paper_id)):
        raise ValidationError("paper_id must be a non-empty ASCII identifier when provided")
    resolved_source_id = _validate_internal_id(
        source_id or _canonical_id("src", {"locator": locator, "title": title}),
        "source_id",
    )
    record = {
        "source_id": resolved_source_id,
        "locator": locator,
        "title": title,
        "kind": kind,
        "verification_status": verification_status,
        "content_verified": content_verified,
        "paper_id": paper_id,
        "notebook_id": notebook_id,
        "external_source_id": external_source_id,
        "notes": notes,
        "recorded_at": _now(),
    }
    return _append_record(project_root, SOURCES_FILE, record, dry_run=dry_run, expected_revision=expected_revision)


def list_sources(project_root: Path) -> list[dict[str, object]]:
    return _read_jsonl(evidence_root(project_root) / SOURCES_FILE)


def screen_source(
    project_root: Path,
    source_id: str,
    *,
    status: str,
    reason: str,
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    if status not in VALID_SCREENING:
        raise ValidationError(f"status must be one of {sorted(VALID_SCREENING)}")
    root = evidence_root(project_root)
    if dry_run:
        conflict = _revision_conflict(root, "evidence.screen", expected_revision)
        if conflict is not None:
            return conflict
        return _screen_source_locked(project_root, root, source_id, status=status, reason=reason, dry_run=True)
    if not root.exists():
        raise ValidationError(f"Unknown source_id: {source_id}")
    with file_lock(root / ".mutation"):
        conflict = _revision_conflict(root, "evidence.screen", expected_revision)
        if conflict is not None:
            return conflict
        return _screen_source_locked(project_root, root, source_id, status=status, reason=reason, dry_run=False)


def _screen_source_locked(project_root: Path, root: Path, source_id: str, *, status: str, reason: str, dry_run: bool) -> dict[str, object]:
    sources = list_sources(project_root)
    if not any(str(item.get("source_id")) == source_id for item in sources):
        raise ValidationError(f"Unknown source_id: {source_id}")
    if status != "pending" and not reason.strip():
        raise ValidationError("A reason is required for every non-pending screening decision")
    record = {"screening_id": _canonical_id("screen", {"source_id": source_id}), "source_id": source_id, "status": status, "reason": reason, "recorded_at": _now()}
    path = root / SCREENING_FILE
    records = _read_jsonl(path)
    before = _revision(root)
    previous = next((item for item in records if str(item.get("source_id")) == source_id), None)
    if previous and previous.get("status") == status and previous.get("reason") == reason:
        return _envelope("evidence.screen", root=root, changed=False, details={"revision_before": before, "record": previous})
    records = [item for item in records if str(item.get("source_id")) != source_id]
    if dry_run:
        return _envelope("evidence.screen", root=root, changed=True, details={"revision_before": before, "record": record}, warnings=["dry_run: no files were written"])
    _write_jsonl(path, records + [record])
    return _envelope("evidence.screen", root=root, changed=True, files=["GPD/evidence/screening.jsonl"], details={"revision_before": before, "record": record})


def link_claim(
    project_root: Path,
    *,
    claim_id: str,
    claim: str,
    source_id: str,
    locator: str,
    support: str = "supports",
    confidence: str = "medium",
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    if not claim_id.strip() or not claim.strip() or not locator.strip():
        raise ValidationError("claim_id, claim, and locator are required")
    claim_id = _validate_internal_id(claim_id, "claim_id")
    if support not in VALID_SUPPORT:
        raise ValidationError(f"support must be one of {sorted(VALID_SUPPORT)}")
    if confidence not in VALID_CONFIDENCE:
        raise ValidationError(f"confidence must be one of {sorted(VALID_CONFIDENCE)}")
    record = {"claim_id": claim_id, "claim": claim, "source_id": source_id, "locator": locator, "support": support, "confidence": confidence, "recorded_at": _now()}
    return _append_record(
        project_root,
        LINKS_FILE,
        record,
        dry_run=dry_run,
        expected_revision=expected_revision,
        required_source_id=source_id,
    )


def verify_source(
    project_root: Path,
    source_id: str,
    *,
    verification_status: str,
    content_verified: bool = False,
    notes: str | None = None,
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    """Update verification after checking source presence and content."""
    if verification_status not in VALID_VERIFICATION:
        raise ValidationError(f"verification_status must be one of {sorted(VALID_VERIFICATION)}")
    if verification_status == "ready" and not content_verified:
        raise ValidationError("ready sources require --content-verified after a non-empty content check")
    root = evidence_root(project_root)
    if dry_run:
        conflict = _revision_conflict(root, "evidence.source.verify", expected_revision)
        if conflict is not None:
            return conflict
        return _verify_source_locked(root, source_id, verification_status=verification_status, content_verified=content_verified, notes=notes, dry_run=True)
    if not root.exists():
        raise ValidationError(f"Unknown source_id: {source_id}")
    with file_lock(root / ".mutation"):
        conflict = _revision_conflict(root, "evidence.source.verify", expected_revision)
        if conflict is not None:
            return conflict
        return _verify_source_locked(root, source_id, verification_status=verification_status, content_verified=content_verified, notes=notes, dry_run=False)


def _verify_source_locked(
    root: Path,
    source_id: str,
    *,
    verification_status: str,
    content_verified: bool,
    notes: str | None,
    dry_run: bool,
) -> dict[str, object]:
    path = root / SOURCES_FILE
    records = _read_jsonl(path)
    index = next((index for index, item in enumerate(records) if str(item.get("source_id")) == source_id), None)
    if index is None:
        raise ValidationError(f"Unknown source_id: {source_id}")
    previous = records[index]
    updated = dict(previous)
    updated["verification_status"] = verification_status
    updated["content_verified"] = content_verified
    if notes is not None:
        updated["notes"] = notes
    if updated == previous:
        return _envelope("evidence.source.verify", root=root, changed=False, details={"record": previous})
    before = _revision(root)
    if dry_run:
        return _envelope("evidence.source.verify", root=root, changed=True, details={"revision_before": before, "record": updated}, warnings=["dry_run: no files were written"])
    records[index] = updated
    _write_jsonl(path, records)
    return _envelope("evidence.source.verify", root=root, changed=True, files=["GPD/evidence/sources.jsonl"], details={"revision_before": before, "record": updated})


def _source_is_evidence(source: dict[str, object]) -> bool:
    return (
        source.get("verification_status") in EVIDENCE_SOURCE_STATUSES
        and source.get("content_verified") is True
        and source.get("kind") != "metadata_only"
    )


def _verification_blockers(project_root: Path) -> list[str]:
    root = evidence_root(project_root)
    if not root.exists():
        return []
    sources = list_sources(project_root)
    screening = {str(item.get("source_id")): item for item in _read_jsonl(root / SCREENING_FILE)}
    links = _read_jsonl(root / LINKS_FILE)
    blockers: list[str] = []
    for source in sources:
        sid = str(source.get("source_id"))
        if screening.get(sid, {}).get("status") == "selected" and not _source_is_evidence(source):
            blockers.append(
                f"selected source {sid} is not evidence: verification_status={source.get('verification_status')!r}, "
                f"content_verified={source.get('content_verified')!r}, kind={source.get('kind')!r}"
            )
    selected_arxiv: dict[str, set[str]] = {}
    for source in sources:
        sid = str(source.get("source_id"))
        paper_id = str(source.get("paper_id") or "").strip()
        kind = str(source.get("kind") or "")
        if paper_id and kind.startswith("arxiv_") and screening.get(sid, {}).get("status") == "selected":
            selected_arxiv.setdefault(paper_id, set()).add(kind)
    for paper_id, kinds in selected_arxiv.items():
        if not kinds.intersection(ARXIV_HTML_KINDS):
            blockers.append(f"selected arXiv paper {paper_id} lacks full HTML/ar5iv coverage")
        if "arxiv_pdf" not in kinds:
            blockers.append(f"selected arXiv paper {paper_id} lacks PDF coverage")
    for link in links:
        sid = str(link.get("source_id"))
        source = next((item for item in sources if str(item.get("source_id")) == sid), None)
        if source is None:
            blockers.append(f"claim {link.get('claim_id')} references missing source {sid}")
        elif not _source_is_evidence(source):
            blockers.append(f"claim {link.get('claim_id')} references unverified source {sid}")
        if not str(link.get("locator") or "").strip():
            blockers.append(f"claim {link.get('claim_id')} has no locator")
    return blockers


def check_evidence(project_root: Path) -> dict[str, object]:
    root = evidence_root(project_root)
    if not root.exists():
        return _envelope("evidence.check", root=root, changed=False, details={"sources": 0, "links": 0, "blockers": []})
    blockers = _verification_blockers(project_root)
    return _envelope("evidence.check", root=root, changed=False, details={"sources": len(list_sources(project_root)), "links": len(_read_jsonl(root / LINKS_FILE)), "blockers": blockers}, error={"code": "domain_invariant", "message": "Evidence blockers remain", "blockers": blockers} if blockers else None)


def build_pack(
    project_root: Path,
    *,
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    root = evidence_root(project_root)
    conflict = _revision_conflict(root, "evidence.pack", expected_revision)
    if conflict is not None:
        return conflict
    if dry_run:
        return _build_pack_locked(project_root, dry_run=True)
    if not root.exists():
        return _envelope("evidence.pack", root=root, changed=False, error={"code": "schema_error", "message": "Evidence is not initialized; run evidence init first"})
    with file_lock(root / ".mutation"):
        conflict = _revision_conflict(root, "evidence.pack", expected_revision)
        if conflict is not None:
            return conflict
        return _build_pack_locked(project_root, dry_run=False)


def _build_pack_locked(project_root: Path, *, dry_run: bool) -> dict[str, object]:
    root = evidence_root(project_root)
    if not root.exists():
        return _envelope("evidence.pack", root=root, changed=False, error={"code": "schema_error", "message": "Evidence is not initialized; run evidence init first"})
    sources = list_sources(project_root)
    links = _read_jsonl(root / LINKS_FILE)
    blockers = _verification_blockers(project_root)
    lines = ["# Evidence Pack", "", "This pack contains only claim links to sources marked `ready`.", ""]
    if blockers:
        lines += ["## Blockers", "", *[f"- {item}" for item in blockers], ""]
    eligible = []
    for link in links:
        source = next((item for item in sources if str(item.get("source_id")) == str(link.get("source_id"))), None)
        if source and _source_is_evidence(source) and str(link.get("locator") or "").strip():
            eligible.append((link, source))
    lines += ["## Verified Claims", ""]
    if not eligible:
        lines.append("No verified claims are available.")
    for link, source in eligible:
        lines.append(f"- **{link.get('claim_id')}**: {link.get('claim')}")
        lines.append(f"  - Source: `{source.get('source_id')}` {source.get('title') or source.get('locator')}")
        lines.append(f"  - Locator: {link.get('locator')}")
        lines.append(f"  - Support: {link.get('support', 'supports')}; confidence: {link.get('confidence', 'medium')}")
    content = "\n".join(lines).rstrip() + "\n"
    graph = {
        "schema_version": 1,
        "nodes": [
            {
                "id": str(source.get("source_id")),
                "type": "source",
                "title": source.get("title") or source.get("locator"),
                "locator": source.get("locator"),
                "verification_status": source.get("verification_status"),
                "content_verified": source.get("content_verified"),
                "paper_id": source.get("paper_id"),
            }
            for source in sources
        ]
        + [
            {"id": str(link.get("claim_id")), "type": "claim", "text": link.get("claim")}
            for link, _source in eligible
        ],
        "edges": [
            {
                "from": str(link.get("claim_id")),
                "to": str(link.get("source_id")),
                "locator": link.get("locator"),
                "support": link.get("support", "supports"),
                "confidence": link.get("confidence", "medium"),
            }
            for link, _source in eligible
        ],
    }
    graph_content = json.dumps(graph, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    before = _revision(root)
    if dry_run:
        changed = not (root / PACK_FILE).exists() or (root / PACK_FILE).read_text(encoding="utf-8") != content
        graph_changed = not (root / GRAPH_FILE).exists() or (root / GRAPH_FILE).read_text(encoding="utf-8") != graph_content
    else:
        changed = _write_text_if_changed(root / PACK_FILE, content)
        graph_changed = _write_text_if_changed(root / GRAPH_FILE, graph_content)
    changed_files = []
    if changed:
        changed_files.append("GPD/evidence/evidence-pack.md")
    if graph_changed:
        changed_files.append("GPD/evidence/graph.json")
    return _envelope(
        "evidence.pack",
        root=root,
        changed=changed or graph_changed,
        files=[] if dry_run else changed_files,
        details={"revision_before": before, "verified_claims": len(eligible), "blockers": blockers},
        warnings=["dry_run: no files were written"] if dry_run and (changed or graph_changed) else [],
    )


def nlm_command(args: list[str], *, timeout: float = 120.0, changed_on_success: bool = False) -> dict[str, object]:
    executable = shutil.which("nlm")
    if executable is None:
        return {"ok": False, "changed": False, "operation": "evidence.nlm", "files": [], "revision_before": None, "revision_after": None, "warnings": [], "error": {"code": "external_tool_error", "message": "nlm executable was not found on PATH"}}
    try:
        completed = subprocess.run([executable, *args], capture_output=True, text=True, encoding="utf-8", timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"ok": False, "changed": False, "operation": "evidence.nlm", "files": [], "revision_before": None, "revision_after": None, "warnings": [], "error": {"code": "external_tool_error", "message": str(exc)}}
    stdout = completed.stdout.strip()
    stderr = completed.stderr.strip()
    parsed: object = stdout
    if stdout:
        try:
            parsed = json.loads(stdout)
        except json.JSONDecodeError:
            pass
    if completed.returncode != 0:
        return {"ok": False, "changed": False, "operation": "evidence.nlm", "files": [], "revision_before": None, "revision_after": None, "warnings": [stderr] if stderr else [], "error": {"code": "external_tool_error", "message": stdout or stderr or f"nlm exited with {completed.returncode}", "exit_code": completed.returncode}}
    return {"ok": True, "changed": changed_on_success, "operation": "evidence.nlm", "files": [], "revision_before": None, "revision_after": None, "warnings": [stderr] if stderr else [], "result": parsed}


def nlm_delete_source(source_ids: list[str], *, confirmed: bool) -> dict[str, object]:
    if not confirmed:
        return {"ok": False, "changed": False, "operation": "evidence.nlm.source-delete", "files": [], "revision_before": None, "revision_after": None, "warnings": [], "error": {"code": "schema_error", "message": "Deleting NotebookLM sources requires explicit --confirm"}}
    return nlm_command(["source", "delete", *source_ids, "--confirm"], changed_on_success=True)


def nlm_delete_notebook(notebook_id: str, *, confirmed: bool) -> dict[str, object]:
    if not confirmed:
        return {"ok": False, "changed": False, "operation": "evidence.nlm.notebook-delete", "files": [], "revision_before": None, "revision_after": None, "warnings": [], "error": {"code": "schema_error", "message": "Deleting a NotebookLM notebook requires explicit --confirm"}}
    return nlm_command(["notebook", "delete", notebook_id, "--confirm"], changed_on_success=True)
