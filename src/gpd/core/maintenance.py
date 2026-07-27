"""Fail-closed maintenance operations used by CLI replacement commands."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from gpd.core.mutation import files_revision
from gpd.core.utils import atomic_write_bytes, file_lock

_GPD_COMMIT_RE = re.compile(
    r"^(?:docs|fix|feat|chore|test)\((?:gpd|phase-[^)]+)\):|^undo:|\((?:gpd|phase-[^)]+)\)",
    re.IGNORECASE,
)


def _git(cwd: Path, args: list[str], *, timeout: int = 60) -> tuple[int, str, str]:
    try:
        result = subprocess.run(
            ["git", *args], cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False
        )
    except (FileNotFoundError, OSError, subprocess.TimeoutExpired) as exc:
        return 4, "", str(exc)
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def _git_revision(cwd: Path) -> str:
    code, stdout, _stderr = _git(cwd, ["rev-parse", "HEAD"])
    return stdout if code == 0 else ""


def _payload(
    *,
    operation: str,
    revision_before: str,
    changed: bool,
    files: list[str] | None = None,
    revision_after: str | None = None,
    warnings: list[str] | None = None,
    details: dict[str, object] | None = None,
    error: dict[str, object] | None = None,
    dry_run: bool = False,
) -> dict[str, object]:
    return {
        "ok": error is None,
        "changed": changed,
        "operation": operation,
        "files": [] if dry_run else (files or []),
        "revision_before": revision_before,
        "revision_after": revision_before if dry_run else (revision_after or revision_before),
        "warnings": [*(warnings or []), *(["dry_run: no files were written"] if dry_run and changed else [])],
        "details": details or {},
        **({"error": error} if error is not None else {}),
    }


def _changed_files(cwd: Path, commit: str) -> list[str]:
    code, stdout, _stderr = _git(cwd, ["diff-tree", "--no-commit-id", "--name-only", "-r", commit])
    return [line for line in stdout.splitlines() if code == 0 and line.strip()]


def _commit_row(cwd: Path, commit: str) -> dict[str, object] | None:
    code, stdout, _stderr = _git(cwd, ["show", "-s", "--format=%H%x00%s%x00%aI", commit])
    if code != 0:
        return None
    fields = stdout.split("\0")
    if len(fields) != 3:
        return None
    parents_code, parents, _ = _git(cwd, ["rev-list", "--parents", "-n", "1", fields[0]])
    parent_count = len(parents.split()) - 1 if parents_code == 0 else 0
    return {
        "hash": fields[0],
        "short_hash": fields[0][:12],
        "subject": fields[1],
        "date": fields[2],
        "merge": parent_count > 1,
        "parent_count": parent_count,
        "files": _changed_files(cwd, fields[0]),
    }


def _last_gpd_commit(cwd: Path) -> dict[str, object] | None:
    code, stdout, _stderr = _git(cwd, ["log", "-20", "--format=%H%x00%s%x00%aI"])
    if code != 0:
        return None
    for line in stdout.splitlines():
        fields = line.split("\0")
        if len(fields) == 3 and _GPD_COMMIT_RE.search(fields[1]):
            return _commit_row(cwd, fields[0])
    return None


def undo_last_gpd_commit(
    cwd: Path,
    *,
    target: str | None = None,
    confirm: bool = False,
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    """Preview or safely revert the latest GPD-related commit."""

    root = cwd.expanduser().resolve(strict=False)
    revision_before = _git_revision(root)
    if expected_revision is not None and expected_revision != revision_before:
        return _payload(
            operation="undo", revision_before=revision_before, changed=False,
            error={"code": "revision_conflict", "message": "expected revision does not match HEAD"},
        )
    commit = _commit_row(root, target) if target else _last_gpd_commit(root)
    if commit is None:
        return _payload(
            operation="undo", revision_before=revision_before, changed=False,
            error={"code": "domain_invariant", "message": "No GPD-related commit found in the last 20 commits"},
        )
    details = {"target": commit, "checkpoint": None}
    if not bool(commit["subject"] and _GPD_COMMIT_RE.search(str(commit["subject"]))):
        return _payload(
            operation="undo", revision_before=revision_before, changed=False, details=details,
            error={"code": "domain_invariant", "message": "Target commit is not GPD-related"},
        )
    if bool(commit["merge"]):
        return _payload(
            operation="undo", revision_before=revision_before, changed=False, details=details,
            error={"code": "domain_invariant", "message": "Cannot undo merge commits"},
        )
    status_code, status, status_error = _git(root, ["status", "--porcelain"])
    if status_code != 0:
        return _payload(
            operation="undo", revision_before=revision_before, changed=False, details=details,
            error={"code": "external_tool_error", "message": status_error or "git status failed"},
        )
    if status:
        return _payload(
            operation="undo", revision_before=revision_before, changed=False, details=details,
            error={"code": "domain_invariant", "message": "Worktree is dirty; commit or stash changes before undo"},
        )
    if not confirm or dry_run:
        return _payload(
            operation="undo", revision_before=revision_before, changed=confirm,
            details={**details, "reason": "confirmation_required" if not confirm else "preview"}, dry_run=dry_run,
        )

    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    tag = f"gpd-checkpoint-undo-{stamp}"
    suffix = 2
    while _git(root, ["rev-parse", "--verify", f"refs/tags/{tag}"])[0] == 0:
        tag = f"gpd-checkpoint-undo-{stamp}-{suffix}"
        suffix += 1
    tag_code, _tag_out, tag_error = _git(root, ["tag", tag])
    if tag_code != 0:
        return _payload(
            operation="undo", revision_before=revision_before, changed=False, details={**details, "checkpoint": tag},
            error={"code": "external_tool_error", "message": f"failed to create checkpoint tag: {tag_error}"},
        )
    revert_code, _revert_out, revert_error = _git(root, ["revert", "--no-commit", str(commit["hash"])])
    if revert_code != 0:
        _git(root, ["revert", "--abort"])
        return _payload(
            operation="undo", revision_before=revision_before, changed=False, details={**details, "checkpoint": tag},
            warnings=["checkpoint tag was retained"],
            error={"code": "external_tool_error", "message": f"git revert failed: {revert_error}"},
        )
    subject = str(commit["subject"])
    commit_code, _commit_out, commit_error = _git(root, ["commit", "-m", f"undo: revert {subject}"])
    if commit_code != 0:
        return _payload(
            operation="undo", revision_before=revision_before, changed=False, details={**details, "checkpoint": tag},
            warnings=["revert changes remain staged for manual resolution", "checkpoint tag was retained"],
            error={"code": "external_tool_error", "message": f"git commit failed: {commit_error}"},
        )
    warnings = ["STATE.md or state.json was touched; inspect and repair lifecycle state separately"] if any(
        path.casefold() in {"gpd/state.md", "gpd/state.json"} for path in commit["files"]
    ) else []
    return _payload(
        operation="undo", revision_before=revision_before, changed=True, files=list(commit["files"]),
        revision_after=_git_revision(root), details={**details, "checkpoint": tag}, warnings=warnings,
    )


def _maintenance_revision(config_dir: Path, metadata: Path, patches_dir: Path) -> str:
    return files_revision((config_dir / "gpd-file-manifest.json", metadata, patches_dir / "backup-meta.json"))


def _reapply_revision(config_dir: Path, patch_root: Path, paths: list[Path]) -> str:
    revision_paths = [config_dir / "gpd-file-manifest.json", patch_root / "backup-meta.json"]
    revision_paths.extend(patch_root / path for path in paths)
    revision_paths.extend(config_dir / path for path in paths)
    return files_revision(revision_paths)


def _reapply_rows(config_dir: Path, patch_root: Path, paths: list[Path]) -> tuple[list[dict[str, object]], bool]:
    rows: list[dict[str, object]] = []
    conflicts = False
    for rel_path in paths:
        rel = rel_path.as_posix()
        source = patch_root / rel_path
        target = config_dir / rel_path
        if not source.is_file():
            rows.append({"file": rel, "status": "missing_backup"})
            conflicts = True
        elif not target.exists():
            rows.append({"file": rel, "status": "merged", "target": target.as_posix()})
        elif target.read_bytes() == source.read_bytes():
            rows.append({"file": rel, "status": "skipped"})
        else:
            rows.append({"file": rel, "status": "conflict"})
            conflicts = True
    return rows, conflicts


def _restore_patch_targets(snapshots: dict[Path, bytes | None]) -> list[str]:
    errors: list[str] = []
    for target, content in snapshots.items():
        try:
            if content is None:
                target.unlink(missing_ok=True)
            else:
                atomic_write_bytes(target, content)
        except OSError as exc:
            errors.append(f"failed to restore {target}: {exc}")
    return errors


def reapply_patches(
    *,
    config_dir: Path,
    patches_dir: Path | None = None,
    confirm: bool = False,
    replace_conflicts: bool = False,
    clean: bool = False,
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    """Preview or reapply install patches, refusing silent upstream overwrites."""

    from gpd.adapters.install_utils import PATCHES_DIR_NAME

    config_dir = config_dir.expanduser().resolve(strict=False)
    patch_root = (patches_dir or config_dir / PATCHES_DIR_NAME).expanduser().resolve(strict=False)
    metadata = patch_root / "backup-meta.json"
    revision_before = _maintenance_revision(config_dir, metadata, patch_root)
    if not metadata.exists():
        return _payload(
            operation="reapply-patches", revision_before=revision_before, changed=False,
            details={"patches_dir": patch_root.as_posix()},
            warnings=["No local patches found"],
        )
    try:
        payload = json.loads(metadata.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return _payload(
            operation="reapply-patches", revision_before=revision_before, changed=False,
            error={"code": "schema_error", "message": f"invalid backup-meta.json: {exc}"},
        )
    raw_files = payload.get("files") if isinstance(payload, dict) else None
    if not isinstance(raw_files, list) or not all(isinstance(item, str) and item for item in raw_files):
        return _payload(
            operation="reapply-patches", revision_before=revision_before, changed=False,
            error={"code": "schema_error", "message": "backup-meta.json files must be a list of paths"},
        )
    rel_paths: list[Path] = []
    for rel in raw_files:
        rel_path = Path(rel)
        if rel_path.is_absolute() or ".." in rel_path.parts:
            return _payload(
                operation="reapply-patches", revision_before=revision_before, changed=False,
                error={"code": "schema_error", "message": f"unsafe patch path: {rel}"},
            )
        if not (patch_root / rel_path).resolve(strict=False).is_relative_to(patch_root):
            return _payload(
                operation="reapply-patches", revision_before=revision_before, changed=False,
                error={"code": "schema_error", "message": f"patch source escapes patch directory: {rel}"},
            )
        if not (config_dir / rel_path).resolve(strict=False).is_relative_to(config_dir):
            return _payload(
                operation="reapply-patches", revision_before=revision_before, changed=False,
                error={"code": "schema_error", "message": f"patch target escapes runtime directory: {rel}"},
            )
        rel_paths.append(rel_path)
    revision_before = _reapply_revision(config_dir, patch_root, rel_paths)
    if expected_revision is not None and expected_revision != revision_before:
        return _payload(
            operation="reapply-patches", revision_before=revision_before, changed=False,
            error={"code": "revision_conflict", "message": "expected revision does not match patch inputs or targets"},
        )
    rows, conflicts = _reapply_rows(config_dir, patch_root, rel_paths)
    if conflicts and not replace_conflicts:
        return _payload(
            operation="reapply-patches", revision_before=revision_before, changed=False,
            details={"patches_dir": patch_root.as_posix(), "files": rows},
            error={"code": "domain_invariant", "message": "Patch conflicts require explicit --replace"},
        )
    changed_files = [str(row["file"]) for row in rows if row["status"] == "merged" or (row["status"] == "conflict" and replace_conflicts)]
    if not confirm or dry_run:
        return _payload(
            operation="reapply-patches", revision_before=revision_before,
            changed=bool(changed_files) if confirm else False,
            details={"patches_dir": patch_root.as_posix(), "files": rows, "reason": "confirmation_required" if not confirm else "preview"},
            dry_run=dry_run,
        )
    with file_lock(patch_root / ".reapply"):
        current_revision = _reapply_revision(config_dir, patch_root, rel_paths)
        if current_revision != revision_before:
            return _payload(
                operation="reapply-patches", revision_before=revision_before, changed=False,
                revision_after=current_revision,
                error={"code": "revision_conflict", "message": "patch inputs or targets changed after preview"},
            )
        locked_rows, locked_conflicts = _reapply_rows(config_dir, patch_root, rel_paths)
        if locked_conflicts and not replace_conflicts:
            return _payload(
                operation="reapply-patches", revision_before=revision_before, changed=False,
                details={"patches_dir": patch_root.as_posix(), "files": locked_rows},
                error={"code": "domain_invariant", "message": "Patch conflicts require explicit --replace"},
            )
        locked_changed = [
            str(row["file"])
            for row in locked_rows
            if row["status"] == "merged" or (row["status"] == "conflict" and replace_conflicts)
        ]
        snapshots = {config_dir / rel: (config_dir / rel).read_bytes() if (config_dir / rel).exists() else None for rel in locked_changed}
        try:
            for rel in locked_changed:
                atomic_write_bytes(config_dir / rel, (patch_root / rel).read_bytes())
        except OSError as exc:
            restore_errors = _restore_patch_targets(snapshots)
            return _payload(
                operation="reapply-patches", revision_before=revision_before, changed=False,
                warnings=restore_errors,
                error={"code": "filesystem_error", "message": f"failed to apply patches: {exc}"},
            )
        changed_files = locked_changed
        rows = locked_rows
        if clean:
            shutil.rmtree(patch_root)
    return _payload(
        operation="reapply-patches", revision_before=revision_before, changed=bool(changed_files), files=changed_files,
        revision_after=_maintenance_revision(config_dir, metadata, patch_root),
        details={"patches_dir": patch_root.as_posix(), "files": rows, "cleaned": clean},
    )


def update_runtime(
    *,
    config_dir: Path,
    confirm: bool = False,
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    """Run only the trusted update command recorded by an install manifest."""

    config_dir = config_dir.expanduser().resolve(strict=False)
    manifest = config_dir / "gpd-file-manifest.json"
    revision_before = files_revision((manifest, config_dir / "get-physics-done" / "VERSION"))
    if expected_revision is not None and expected_revision != revision_before:
        return _payload(
            operation="update", revision_before=revision_before, changed=False,
            error={"code": "revision_conflict", "message": "expected revision does not match install metadata"},
        )
    from gpd.hooks.install_metadata import installed_update_command

    command = installed_update_command(config_dir)
    if not command:
        return _payload(
            operation="update", revision_before=revision_before, changed=False,
            details={"config_dir": config_dir.as_posix()},
            error={"code": "domain_invariant", "message": "No trusted update command in install provenance"},
        )
    if not confirm or dry_run:
        return _payload(
            operation="update", revision_before=revision_before, changed=confirm,
            details={"config_dir": config_dir.as_posix(), "command": command, "reason": "confirmation_required" if not confirm else "preview"},
            dry_run=dry_run,
        )
    try:
        result = subprocess.run(command, cwd=config_dir, shell=True, capture_output=True, text=True, timeout=900, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return _payload(
            operation="update", revision_before=revision_before, changed=False,
            error={"code": "external_tool_error", "message": str(exc)},
        )
    if result.returncode != 0:
        return _payload(
            operation="update", revision_before=revision_before, changed=False,
            details={"command": command, "stdout": result.stdout, "stderr": result.stderr},
            error={"code": "external_tool_error", "message": f"trusted update command failed with exit code {result.returncode}"},
        )
    try:
        from gpd.hooks.runtime_detect import get_update_cache_files, home_update_cache_file

        cache_files = {*(get_update_cache_files(cwd=config_dir, home=Path.home())), home_update_cache_file(home=Path.home())}
    except Exception:
        cache_files = set()
    for cache_file in cache_files:
        for candidate in (cache_file, cache_file.with_name(f"{cache_file.name}.inflight")):
            try:
                candidate.unlink(missing_ok=True)
            except OSError:
                pass
    return _payload(
        operation="update", revision_before=revision_before, changed=True,
        files=[manifest.as_posix()], revision_after=files_revision((manifest, config_dir / "get-physics-done" / "VERSION")),
        details={"command": command, "stdout": result.stdout, "stderr": result.stderr},
    )
