"""Small shared primitives for deterministic CLI mutations."""

from __future__ import annotations

import hashlib
from collections.abc import Iterable
from pathlib import Path

from gpd.core.utils import atomic_write

__all__ = [
    "atomic_write_with_backup",
    "files_revision",
    "tree_revision",
]


def files_revision(paths: Iterable[Path]) -> str:
    """Hash exact file bytes and absence markers in a stable path order."""

    digest = hashlib.sha256()
    for path in sorted((item.resolve(strict=False) for item in paths), key=lambda item: item.as_posix()):
        digest.update(path.as_posix().encode("utf-8"))
        digest.update(b"\0")
        try:
            content = path.read_bytes()
        except FileNotFoundError:
            digest.update(b"missing")
        else:
            digest.update(b"present\0")
            digest.update(content)
        digest.update(b"\0")
    return digest.hexdigest()


def tree_revision(root: Path, *, patterns: tuple[str, ...] = ("*",)) -> str:
    """Hash matching files below *root* without creating the directory."""

    files: list[Path] = []
    if root.is_dir():
        for pattern in patterns:
            files.extend(path for path in root.rglob(pattern) if path.is_file())
    if not files:
        return files_revision((root / ".empty",))
    return files_revision(dict.fromkeys(files))


def atomic_write_with_backup(path: Path, content: str) -> bool:
    """Write changed UTF-8 text atomically and preserve the previous bytes."""

    try:
        existing = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        existing = None
    if existing == content:
        return False
    if existing is not None:
        atomic_write(path.with_suffix(path.suffix + ".bak"), existing)
    atomic_write(path, content)
    return True
