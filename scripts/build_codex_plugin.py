#!/usr/bin/env python3
"""Build and validate the opt-in GPD Codex plugin preview bundle."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
import tomllib
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path

import yaml

if __package__ in {None, ""}:
    _repo_root = Path(__file__).resolve().parent.parent
    sys.path[:0] = [str(_repo_root), str(_repo_root / "src")]

from gpd.adapters.codex import project_codex_plugin_skills
from gpd.core.frontmatter import extract_frontmatter
from gpd.mcp.builtin_servers import build_public_descriptor

PLUGIN_NAME = "get-physics-done"
MARKETPLACE_NAME = "gpd-preview"
PLUGIN_TEMPLATE_RELPATH = Path("src/gpd/specs/plugin/codex")
DEFAULT_OUTPUT_RELPATH = Path("dist/codex-plugin-preview")
DEFAULT_ARCHIVE_RELPATH = Path("dist/get-physics-done-codex-plugin-preview.zip")
PLUGIN_ARCHIVE_ROOT = "gpd-codex-plugin-preview"
MAX_SKILL_LINES = 500
PLUGIN_MCP_SERVER_NAMES = (
    "gpd-conventions",
    "gpd-errors",
    "gpd-patterns",
    "gpd-protocols",
    "gpd-state",
    "gpd-verification",
)
FORBIDDEN_CONTROL_KEYS = frozenset({"approval_policy", "sandbox_mode", "permissions", "hooks", "apps"})
PLUGIN_LIFECYCLE_SKILL_BODIES = {
    "gpd-update": """# Update GPD Plugin Preview

This command is running from the opt-in Codex plugin preview. The legacy
adapter update workflow must not mutate files inside the plugin cache.

1. Confirm the Python runtime with `gpd --version`.
2. Rebuild the configured `gpd-preview` marketplace source with a fresh
   `--cachebuster local-<UTC timestamp>` value.
3. Run `codex plugin add get-physics-done@gpd-preview` from the normal terminal.
4. Start a new Codex task so skills and MCP tools are reloaded.

Do not report the update complete until the reinstall command succeeds and a
new task can invoke `$gpd-help`.
""",
    "gpd-reapply-patches": """# Reapply GPD Patches Before Rebuilding

The plugin preview does not own the legacy adapter patch directory. Reapply
source patches in the GPD checkout before building a new preview artifact,
then reinstall `get-physics-done@gpd-preview` and start a new Codex task.

Do not create or modify a patch directory inside the plugin cache.
""",
}


@dataclass(frozen=True)
class CodexPluginBuildResult:
    output_dir: str
    plugin_root: str
    archive: str | None
    version: str
    skill_count: int
    mcp_server_count: int


def _read_json(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _rewrite_plugin_lifecycle_skills(plugin_root: Path) -> None:
    """Replace legacy adapter lifecycle commands with plugin-aware guidance."""

    for skill_name, body in PLUGIN_LIFECYCLE_SKILL_BODIES.items():
        skill_path = plugin_root / "skills" / skill_name / "SKILL.md"
        content = skill_path.read_text(encoding="utf-8")
        frontmatter_end = content.find("\n---", 4)
        if not content.startswith("---\n") or frontmatter_end == -1:
            raise ValueError(f"cannot preserve frontmatter for plugin lifecycle skill: {skill_name}")
        skill_path.write_text(content[: frontmatter_end + 4] + "\n\n" + body, encoding="utf-8")


def _project_version(repo_root: Path) -> str:
    payload = tomllib.loads((repo_root / "pyproject.toml").read_text(encoding="utf-8"))
    return str(payload["project"]["version"])


def _plugin_version(repo_root: Path, cachebuster: str | None) -> str:
    version = _project_version(repo_root)
    if cachebuster is None:
        return version
    if re.fullmatch(r"[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*", cachebuster) is None:
        raise ValueError("cachebuster must contain only ASCII letters, digits, hyphens, and dots")
    return f"{version}+codex.{cachebuster}"


def _expected_skill_names(gpd_root: Path) -> tuple[str, ...]:
    commands_root = gpd_root / "commands"
    return tuple(
        sorted(
            "gpd-" + "-".join(path.relative_to(commands_root).with_suffix("").parts)
            for path in commands_root.rglob("*.md")
        )
    )


def _marketplace_payload() -> dict[str, object]:
    return {
        "name": MARKETPLACE_NAME,
        "interface": {"displayName": "GPD Codex Preview"},
        "plugins": [
            {
                "name": PLUGIN_NAME,
                "source": {"source": "local", "path": f"./plugins/{PLUGIN_NAME}"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Productivity",
            }
        ],
    }


def _walk_mapping_keys(value: object) -> set[str]:
    keys: set[str] = set()
    if isinstance(value, dict):
        for key, child in value.items():
            keys.add(str(key))
            keys.update(_walk_mapping_keys(child))
    elif isinstance(value, list):
        for child in value:
            keys.update(_walk_mapping_keys(child))
    return keys


def validate_codex_plugin_bundle(
    output_dir: Path,
    *,
    repo_root: Path,
    forbidden_paths: tuple[Path, ...] = (),
    expected_version: str | None = None,
) -> tuple[str, ...]:
    """Return validation errors for a built local marketplace bundle."""

    errors: list[str] = []
    plugin_root = output_dir / "plugins" / PLUGIN_NAME
    manifest_path = plugin_root / ".codex-plugin" / "plugin.json"
    mcp_path = plugin_root / ".mcp.json"
    marketplace_path = output_dir / ".agents" / "plugins" / "marketplace.json"
    for required in (manifest_path, mcp_path, marketplace_path):
        if not required.is_file():
            errors.append(f"missing required file: {required.relative_to(output_dir).as_posix()}")
    if errors:
        return tuple(errors)

    manifest = _read_json(manifest_path)
    mcp_manifest = _read_json(mcp_path)
    marketplace = _read_json(marketplace_path)
    version = expected_version or _project_version(repo_root)
    if manifest.get("name") != PLUGIN_NAME:
        errors.append("plugin name does not match the plugin directory")
    if manifest.get("version") != version:
        errors.append("plugin version does not match pyproject.toml")
    if manifest.get("skills") != "./skills/" or manifest.get("mcpServers") != "./.mcp.json":
        errors.append("plugin component paths are not canonical")
    forbidden_keys = _walk_mapping_keys(manifest) | _walk_mapping_keys(mcp_manifest)
    leaked_controls = sorted(FORBIDDEN_CONTROL_KEYS & forbidden_keys)
    if leaked_controls:
        errors.append(f"plugin must not configure runtime controls: {', '.join(leaked_controls)}")

    if marketplace != _marketplace_payload():
        errors.append("marketplace.json does not match the preview distribution contract")

    servers = mcp_manifest.get("mcpServers")
    if not isinstance(servers, dict):
        errors.append(".mcp.json mcpServers must be an object")
        servers = {}
    if tuple(sorted(servers)) != tuple(sorted(PLUGIN_MCP_SERVER_NAMES)):
        errors.append("plugin MCP profile does not match the core non-redundant server set")
    for name in PLUGIN_MCP_SERVER_NAMES:
        entry = servers.get(name)
        descriptor = build_public_descriptor(name)
        expected_entry = {
            "command": descriptor["command"],
            "args": [],
            "env": {"LOG_LEVEL": "WARNING"},
        }
        if entry != expected_entry:
            errors.append(f"plugin MCP entry is stale or invalid: {name}")

    skills_root = plugin_root / "skills"
    expected_skills = _expected_skill_names(repo_root / "src" / "gpd")
    actual_skills = tuple(sorted(path.name for path in skills_root.iterdir() if path.is_dir())) if skills_root.is_dir() else ()
    if actual_skills != expected_skills:
        errors.append("projected skill set does not match canonical commands")

    normalized_forbidden = {
        form.casefold()
        for path in (repo_root, *forbidden_paths)
        for form in (str(path.resolve(strict=False)), path.resolve(strict=False).as_posix())
    }
    for skill_name in actual_skills:
        skill_root = skills_root / skill_name
        skill_path = skill_root / "SKILL.md"
        metadata_path = skill_root / "agents" / "openai.yaml"
        if not skill_path.is_file() or not metadata_path.is_file():
            errors.append(f"skill projection is incomplete: {skill_name}")
            continue
        content = skill_path.read_text(encoding="utf-8")
        if len(content.splitlines()) > MAX_SKILL_LINES:
            errors.append(f"skill exceeds {MAX_SKILL_LINES} lines: {skill_name}")
        frontmatter, _body = extract_frontmatter(content)
        if set(frontmatter) != {"name", "description"} or frontmatter.get("name") != skill_name:
            errors.append(f"skill frontmatter is not Codex-minimal: {skill_name}")
        metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
        if not isinstance(metadata, dict) or not isinstance(metadata.get("interface"), dict):
            errors.append(f"skill UI metadata is invalid: {skill_name}")
        normalized_content = content.casefold().replace("\\", "/")
        for forbidden in normalized_forbidden:
            if forbidden.replace("\\", "/") in normalized_content:
                errors.append(f"skill contains a build-machine path: {skill_name}")
                break

    return tuple(errors)


def _assert_safe_replace(path: Path, *, repo_root: Path) -> None:
    resolved = path.resolve(strict=False)
    protected = {repo_root.resolve(), repo_root.resolve().parent, Path.home().resolve(), Path(resolved.anchor)}
    if resolved in protected:
        raise ValueError(f"refusing to replace protected path: {resolved}")


def _write_deterministic_zip(output_dir: Path, archive_path: Path) -> None:
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(candidate for candidate in output_dir.rglob("*") if candidate.is_file()):
            relative = path.relative_to(output_dir).as_posix()
            info = zipfile.ZipInfo(f"{PLUGIN_ARCHIVE_ROOT}/{relative}", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def build_codex_plugin(
    *,
    repo_root: Path,
    output_dir: Path,
    archive_path: Path | None,
    force: bool = False,
    cachebuster: str | None = None,
) -> CodexPluginBuildResult:
    """Build one validated plugin marketplace bundle and optional zip."""

    repo_root = repo_root.resolve()
    output_dir = output_dir.resolve(strict=False)
    archive_path = archive_path.resolve(strict=False) if archive_path is not None else None
    template_root = repo_root / PLUGIN_TEMPLATE_RELPATH
    if not template_root.is_dir():
        raise FileNotFoundError(f"missing Codex plugin template: {template_root}")
    for existing in (output_dir, archive_path):
        if existing is not None and existing.exists() and not force:
            raise FileExistsError(f"output already exists: {existing}; pass --force to replace it")

    output_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".gpd-codex-plugin-", dir=output_dir.parent) as raw_staging:
        staging_dir = Path(raw_staging) / "bundle"
        plugin_root = staging_dir / "plugins" / PLUGIN_NAME
        shutil.copytree(template_root, plugin_root)
        manifest_path = plugin_root / ".codex-plugin" / "plugin.json"
        manifest = _read_json(manifest_path)
        version = _plugin_version(repo_root, cachebuster)
        manifest["version"] = version
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        marketplace_path = staging_dir / ".agents" / "plugins" / "marketplace.json"
        marketplace_path.parent.mkdir(parents=True, exist_ok=True)
        marketplace_path.write_text(
            json.dumps(_marketplace_payload(), indent=2) + "\n",
            encoding="utf-8",
        )
        skill_names = project_codex_plugin_skills(repo_root / "src" / "gpd", plugin_root / "skills")
        _rewrite_plugin_lifecycle_skills(plugin_root)
        errors = validate_codex_plugin_bundle(
            staging_dir,
            repo_root=repo_root,
            forbidden_paths=(staging_dir, output_dir),
            expected_version=version,
        )
        if errors:
            raise ValueError("Codex plugin validation failed:\n" + "\n".join(f"* {error}" for error in errors))

        if output_dir.exists():
            _assert_safe_replace(output_dir, repo_root=repo_root)
            shutil.rmtree(output_dir)
        staging_dir.replace(output_dir)

    if archive_path is not None:
        if archive_path.exists():
            _assert_safe_replace(archive_path, repo_root=repo_root)
            archive_path.unlink()
        _write_deterministic_zip(output_dir, archive_path)

    return CodexPluginBuildResult(
        output_dir=str(output_dir),
        plugin_root=str(output_dir / "plugins" / PLUGIN_NAME),
        archive=str(archive_path) if archive_path is not None else None,
        version=version,
        skill_count=len(skill_names),
        mcp_server_count=len(PLUGIN_MCP_SERVER_NAMES),
    )


def main(argv: list[str] | None = None) -> int:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=repo_root)
    parser.add_argument("--output-dir", type=Path, default=repo_root / DEFAULT_OUTPUT_RELPATH)
    parser.add_argument("--archive", type=Path, default=repo_root / DEFAULT_ARCHIVE_RELPATH)
    parser.add_argument("--no-archive", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--cachebuster")
    args = parser.parse_args(argv)
    result = build_codex_plugin(
        repo_root=args.repo,
        output_dir=args.output_dir,
        archive_path=None if args.no_archive else args.archive,
        force=args.force,
        cachebuster=args.cachebuster,
    )
    print(json.dumps(asdict(result), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
