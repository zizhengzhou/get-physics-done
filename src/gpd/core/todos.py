"""Deterministic project todo storage for the CLI-first surface."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from pathlib import Path

import yaml

from gpd.core.constants import PLANNING_DIR_NAME, TODOS_DIR_NAME
from gpd.core.context import init_todos
from gpd.core.mutation import tree_revision
from gpd.core.root_resolution import RootResolutionPolicy, resolve_project_roots
from gpd.core.utils import atomic_write, file_lock, normalize_ascii_slug

__all__ = ["add_todo", "list_todos"]


def _todo_root(cwd: Path) -> Path:
    requested = cwd.expanduser().resolve(strict=False)
    resolution = resolve_project_roots(requested, policy=RootResolutionPolicy.PROJECT_SCOPED)
    if resolution is not None and resolution.has_project_layout:
        return resolution.project_root
    return requested


def _todo_revision(root: Path) -> str:
    return tree_revision(root / PLANNING_DIR_NAME / TODOS_DIR_NAME, patterns=("*.md",))


def list_todos(cwd: Path, *, area: str | None = None) -> dict[str, object]:
    """Return a read-only pending todo inventory and its exact revision."""

    root = _todo_root(cwd)
    payload = init_todos(root, area=area)
    payload["revision"] = _todo_revision(root)
    payload["ok"] = True
    return payload


def _todo_markdown(*, title: str, area: str, context: str | None, created: str) -> str:
    metadata = yaml.safe_dump(
        {"title": title, "area": area, "created": created, "status": "pending"},
        allow_unicode=True,
        sort_keys=False,
    ).strip()
    body = [f"# {title}", "", "## Context", "", context.strip() if context and context.strip() else title]
    return f"---\n{metadata}\n---\n\n" + "\n".join(body).rstrip() + "\n"


def add_todo(
    cwd: Path,
    title: str,
    *,
    area: str = "general",
    context: str | None = None,
    allow_duplicate: bool = False,
    dry_run: bool = False,
    expected_revision: str | None = None,
) -> dict[str, object]:
    """Create one todo under a common lock, preserving duplicate no-ops."""

    clean_title = " ".join(title.split())
    clean_area = normalize_ascii_slug(area) or "general"
    if not clean_title:
        return {"ok": False, "changed": False, "error": {"code": "schema_error", "message": "title required"}}

    root = _todo_root(cwd)
    todo_root = root / PLANNING_DIR_NAME / TODOS_DIR_NAME
    pending_dir = todo_root / "pending"
    lock_target = todo_root / ".todos"
    with file_lock(lock_target):
        revision_before = _todo_revision(root)
        if expected_revision is not None and expected_revision != revision_before:
            return {
                "ok": False,
                "changed": False,
                "operation": "todo.add",
                "files": [],
                "revision_before": revision_before,
                "revision_after": revision_before,
                "warnings": [],
                "error": {"code": "revision_conflict", "message": "expected revision does not match todo ledger"},
            }

        inventory = init_todos(root)
        duplicate = next(
            (
                item
                for item in inventory.get("todos", [])
                if isinstance(item, dict) and str(item.get("title", "")).casefold() == clean_title.casefold()
            ),
            None,
        )
        if duplicate is not None and not allow_duplicate:
            return {
                "ok": True,
                "changed": False,
                "operation": "todo.add",
                "files": [],
                "revision_before": revision_before,
                "revision_after": revision_before,
                "warnings": ["duplicate todo already exists"],
                "details": {"duplicate": duplicate},
            }

        now = datetime.now(UTC)
        slug = normalize_ascii_slug(clean_title)
        if slug is None:
            slug = "todo-" + hashlib.sha256(clean_title.encode("utf-8")).hexdigest()[:10]
        suffix = ""
        candidate = pending_dir / f"{now:%Y-%m-%d}-{slug}.md"
        index = 2
        while candidate.exists():
            suffix = f"-{index}"
            candidate = pending_dir / f"{now:%Y-%m-%d}-{slug}{suffix}.md"
            index += 1
        content = _todo_markdown(
            title=clean_title,
            area=clean_area,
            context=context,
            created=now.isoformat(),
        )
        if not dry_run:
            atomic_write(candidate, content)
        revision_after = revision_before if dry_run else _todo_revision(root)
        relative_path = candidate.relative_to(root).as_posix()
        return {
            "ok": True,
            "changed": True,
            "operation": "todo.add",
            "files": [] if dry_run else [relative_path],
            "revision_before": revision_before,
            "revision_after": revision_after,
            "warnings": ["dry_run: no files were written"] if dry_run else [],
            "details": {"path": relative_path, "title": clean_title, "area": clean_area, "preview": content if dry_run else None},
        }
