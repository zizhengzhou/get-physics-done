"""GitHub Copilot CLI runtime adapter.

Handles:
- Flat command structure: commands/gpd/help.md -> command/gpd-help.md
- Frontmatter conversion: allowed-tools -> tools map, strip name field
- Tool name mapping (follows OpenCode conventions as Copilot CLI tool
  surface is not yet fully documented)
- Agent file conversion with translated frontmatter
- Full install/uninstall support with file manifest

Assumptions:
- GitHub Copilot CLI uses a .copilot config directory
- Command files use flat naming like OpenCode (command/gpd-help.md)
"""

from __future__ import annotations

import json
import logging
import re
import shutil
from pathlib import Path

from gpd.adapters.base import RuntimeAdapter
from gpd.adapters.command_projection import render_projected_command_shell_fences
from gpd.adapters.flat_command_surface import (
    FlatCommandRenderContext,
    FlatCommandSurfacePolicy,
    load_tracked_generated_command_files,
    missing_flat_command_artifacts,
)
from gpd.adapters.flat_command_surface import (
    copy_flattened_commands as _copy_flattened_commands,
)
from gpd.adapters.install_utils import (
    CACHE_DIR_NAME,
    LEGACY_GPD_MCP_SERVER_KEYS,
    MANIFEST_NAME,
    PATCHES_DIR_NAME,
    UPDATE_CACHE_FILENAME,
    compile_markdown_for_runtime,
    compute_path_prefix,
    convert_tool_references_in_body,
    install_gpd_content,
    managed_hook_paths,
    prune_empty_ancestors,
    remove_empty_json_object_file,
    remove_stale_agents,
    render_markdown_frontmatter,
    rewrite_gpd_cli_invocations_to_runtime_bridge,
    split_markdown_frontmatter,
)
from gpd.adapters.install_utils import (
    write_manifest as _shared_write_manifest,
)
from gpd.adapters.runtime_catalog import get_manifest_metadata_list_policy_key, get_runtime_descriptor
from gpd.adapters.tool_names import build_runtime_alias_map, reference_translation_map, translate_for_runtime
from gpd.command_labels import rewrite_runtime_command_surfaces_to_public, validated_public_command_prefix

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_TOOL_NAME_MAP: dict[str, str] = {
    "file_read": "read_file",
    "file_write": "write_file",
    "file_edit": "edit_file",
    "shell": "shell",
    "search_files": "grep",
    "find_files": "glob",
    "web_search": "web_search",
    "web_fetch": "web_fetch",
    "notebook_edit": "notebook_edit",
    "agent": "agent",
    "ask_user": "ask_user",
    "todo_write": "todo_write",
    "task": "task",
    "slash_command": "skill",
    "tool_search": "tool_search",
}
_TOOL_ALIAS_MAP = build_runtime_alias_map(_TOOL_NAME_MAP)
_TOOL_REFERENCE_MAP = reference_translation_map(_TOOL_NAME_MAP, alias_map=_TOOL_ALIAS_MAP)

_GPD_SLASH_COMMAND_RE = re.compile(r"(?<![A-Za-z0-9/_.-])/gpd:(?P<command>[A-Za-z][A-Za-z0-9-]*)\b")


def _manifest_copilot_generated_command_files_key() -> str:
    """Return the catalog-owned manifest key for generated Copilot commands."""
    return get_manifest_metadata_list_policy_key(
        "copilot-cli",
        value_kind="path_segment",
        item_prefix="gpd-",
        item_suffix=".md",
    )


def _copilot_flat_command_policy() -> FlatCommandSurfacePolicy:
    """Return Copilot CLI's flat command surface policy."""
    return FlatCommandSurfacePolicy(
        runtime="copilot-cli",
        manifest_metadata_key=_manifest_copilot_generated_command_files_key(),
    )


# ---------------------------------------------------------------------------
# Tool name conversion
# ---------------------------------------------------------------------------


def convert_tool_name(tool_name: str) -> str:
    """Convert a canonical GPD tool name or runtime alias to Copilot CLI format.

    Unknown runtime tool labels are preserved, so this never returns ``None``.
    """
    mapped = translate_for_runtime(tool_name, _TOOL_NAME_MAP)
    return mapped if mapped is not None else tool_name


# ---------------------------------------------------------------------------
# Frontmatter conversion
# ---------------------------------------------------------------------------


def convert_to_copilot_frontmatter(content: str, path_prefix: str | None = None) -> str:
    """Convert canonical GPD frontmatter to Copilot CLI format.

    Transformations:
    - Replace tool name references in content
    - Replace /gpd: with /gpd- (flat command structure)
    - Replace bare ~/.claude references with the resolved Copilot CLI config dir
    - Parse YAML frontmatter:
      - Strip name: field (Copilot CLI uses filename for command name)
      - Convert allowed-tools: YAML array to tools: object with {tool: true}
    """
    resolved_config_dir = path_prefix[:-1] if path_prefix and path_prefix.endswith("/") else path_prefix
    if not resolved_config_dir:
        resolved_config_dir = "~/.copilot"

    converted = content
    converted = convert_tool_references_in_body(converted, _TOOL_REFERENCE_MAP)
    public_prefix = validated_public_command_prefix(get_runtime_descriptor("copilot-cli"))
    converted = converted.replace("`gpd:`", f"`{public_prefix}`")
    converted = rewrite_runtime_command_surfaces_to_public(converted, public_prefix=public_prefix)
    converted = _GPD_SLASH_COMMAND_RE.sub(r"/gpd-\g<command>", converted)
    converted = re.sub(r"~/\.claude\b", lambda m: resolved_config_dir, converted)

    preamble, frontmatter, separator, body = split_markdown_frontmatter(converted)
    if not frontmatter:
        return converted

    lines = frontmatter.split("\n")
    new_lines: list[str] = []
    in_allowed_tools = False
    allowed_tools: list[str] = []

    for line in lines:
        trimmed = line.strip()

        # Detect start of allowed-tools array
        if trimmed.startswith("allowed-tools:"):
            in_allowed_tools = True
            continue

        # Detect inline tools: field (comma-separated string)
        if trimmed.startswith("tools:"):
            tools_value = trimmed[6:].strip()
            if tools_value:
                tools = [t.strip() for t in tools_value.split(",") if t.strip()]
                allowed_tools.extend(tools)
            else:
                in_allowed_tools = True
            continue

        # Remove name: field -- Copilot CLI uses filename for command name
        if trimmed.startswith("name:"):
            continue

        # Strip color: field -- Copilot CLI does not support color in frontmatter
        if trimmed.startswith("color:"):
            continue

        # Collect allowed-tools items
        if in_allowed_tools:
            if trimmed.startswith("- "):
                allowed_tools.append(trimmed[2:].strip())
                continue
            elif trimmed and not trimmed.startswith("-"):
                in_allowed_tools = False

        if not in_allowed_tools:
            new_lines.append(line)

    # Add tools object if we had allowed-tools or tools
    if allowed_tools:
        new_lines.append("tools:")
        for tool in allowed_tools:
            new_lines.append(f"  {convert_tool_name(tool)}: true")

    new_frontmatter = "\n".join(new_lines).strip()
    return render_markdown_frontmatter(preamble, new_frontmatter, separator, body)


def _rewrite_gpd_cli_invocations(content: str, bridge_command: str) -> str:
    """Rewrite fenced-shell command-position ``gpd`` calls to the runtime bridge."""
    return rewrite_gpd_cli_invocations_to_runtime_bridge(content, bridge_command)


def _render_copilot_command_markdown(
    content: str,
    *,
    path_prefix: str,
    bridge_command: str | None = None,
) -> str:
    """Render one canonical command markdown source into Copilot CLI command content."""
    if bridge_command:
        content = render_projected_command_shell_fences(content, bridge_command=bridge_command)
    return convert_to_copilot_frontmatter(content, path_prefix)


# ---------------------------------------------------------------------------
# Command copying (flattened structure)
# ---------------------------------------------------------------------------


def copy_flattened_commands(
    src_dir: Path,
    dest_dir: Path,
    prefix: str,
    path_prefix: str,
    workflow_target_dir: Path | None = None,
    gpd_src_root: Path | None = None,
    install_scope: str | None = None,
    bridge_command: str | None = None,
    *,
    explicit_target: bool = False,
    managed_command_files: set[str] | None = None,
) -> int:
    """Copy commands to a flat structure for Copilot CLI.

    Copilot CLI expects: command/gpd-help.md (invoked as /gpd-help)
    Source structure: commands/gpd/help.md

    Returns the count of files written.
    """
    return _copy_flattened_commands(
        src_dir,
        dest_dir,
        _copilot_flat_command_policy(),
        path_prefix=path_prefix,
        workflow_target_dir=workflow_target_dir,
        gpd_src_root=gpd_src_root,
        install_scope=install_scope,
        bridge_command=bridge_command,
        explicit_target=explicit_target,
        managed_command_files=managed_command_files,
        prefix=prefix,
        render_command=_render_copilot_flat_command,
    )


def _render_copilot_flat_command(content: str, context: FlatCommandRenderContext) -> str:
    """Render one flattened Copilot command through the adapter-owned markdown policy."""
    return _render_copilot_command_markdown(
        content,
        path_prefix=context.path_prefix,
        bridge_command=context.bridge_command,
    )


# ---------------------------------------------------------------------------
# Agent copying
# ---------------------------------------------------------------------------


def copy_agents_as_agent_files(
    agents_src: Path,
    agents_dest: Path,
    path_prefix: str,
    gpd_src_root: Path | None = None,
    install_scope: str | None = None,
    bridge_command: str | None = None,
) -> int:
    """Copy agent .md files with Copilot CLI frontmatter conversion.

    Writes new agents first, then removes stale ones (safe order prevents data loss).
    Returns the count of agents written.
    """
    if not agents_src.exists():
        return 0

    agents_dest.mkdir(parents=True, exist_ok=True)
    source_root = gpd_src_root or agents_src.parent / "specs"

    new_agent_names: set[str] = set()
    count = 0

    for entry in sorted(agents_src.iterdir()):
        if not entry.is_file() or not entry.name.endswith(".md"):
            continue

        content = compile_markdown_for_runtime(
            entry.read_text(encoding="utf-8"),
            runtime="copilot-cli",
            path_prefix=path_prefix,
            install_scope=install_scope,
            src_root=source_root,
            protect_agent_prompt_body=True,
        )
        if bridge_command:
            content = _rewrite_gpd_cli_invocations(content, bridge_command)
        content = convert_to_copilot_frontmatter(content, path_prefix)

        (agents_dest / entry.name).write_text(content, encoding="utf-8")
        new_agent_names.add(entry.name)
        count += 1

    remove_stale_agents(agents_dest, new_agent_names)

    return count


# ---------------------------------------------------------------------------
# Config management
# ---------------------------------------------------------------------------


def _write_copilot_config(config_dir: Path, config: dict[str, object]) -> None:
    """Persist Copilot CLI config as normalized JSON."""
    config_dir.mkdir(parents=True, exist_ok=True)
    (config_dir / "copilot.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


def _read_copilot_config(config_dir: Path) -> tuple[dict[str, object] | None, str | None]:
    """Return parsed Copilot CLI config and a malformed marker when parsing fails."""
    config_path = config_dir / "copilot.json"
    if not config_path.exists():
        return None, None
    try:
        raw = config_path.read_text(encoding="utf-8")
        parsed = json.loads(raw)
    except (json.JSONDecodeError, OSError, ValueError):
        return None, "malformed"
    if not isinstance(parsed, dict):
        return None, "malformed"
    return parsed, None


def _cleanup_copilot_config(config_dir: Path) -> list[str]:
    """Remove entries written by legacy GPD MCP projections.

    Returns a list of descriptions of removed entries.
    """
    config, config_parse_error = _read_copilot_config(config_dir)
    if config_parse_error is not None or config is None:
        return []

    removed: list[str] = []
    mcp = config.get("mcp")
    if isinstance(mcp, dict):
        mcp_removed = 0
        for key in list(mcp):
            if key in LEGACY_GPD_MCP_SERVER_KEYS:
                del mcp[key]
                mcp_removed += 1
        if mcp_removed:
            removed.append(f"{mcp_removed} legacy GPD MCP servers from copilot.json")

    if removed:
        if not config.get("mcp"):
            config.pop("mcp", None)
        _write_copilot_config(config_dir, config)
        remove_empty_json_object_file(config_dir / "copilot.json")

    return removed


# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------


def _load_manifest_copilot_generated_command_files(target_dir: Path) -> tuple[str, ...]:
    """Return tracked Copilot CLI command filenames from the local manifest metadata."""
    return load_tracked_generated_command_files(
        target_dir,
        _copilot_flat_command_policy(),
        include_manifest_files_fallback=False,
    )


def _load_manifest_copilot_command_files(target_dir: Path) -> tuple[str, ...]:
    """Return tracked Copilot CLI command filenames, falling back to manifest files entries."""
    return load_tracked_generated_command_files(target_dir, _copilot_flat_command_policy())


def write_manifest(
    config_dir: Path,
    version: str,
    *,
    runtime: str | None = None,
    install_scope: str | None = None,
    explicit_target: bool | None = None,
    managed_command_file_names: tuple[str, ...] | None = None,
) -> dict:
    """Write Copilot CLI's manifest through the shared flat-command writer."""
    command_dir = config_dir / "command"
    if managed_command_file_names is None:
        managed_command_file_names = (
            tuple(
                sorted(
                    entry.name
                    for entry in command_dir.iterdir()
                    if entry.is_file() and entry.name.startswith("gpd-") and entry.suffix == ".md"
                )
            )
            if command_dir.exists()
            else ()
        )

    manifest_metadata: dict[str, object] = {}
    if managed_command_file_names:
        manifest_metadata[_manifest_copilot_generated_command_files_key()] = sorted(
            {
                name
                for name in managed_command_file_names
                if isinstance(name, str) and name.startswith("gpd-") and name.endswith(".md")
            }
        )

    return _shared_write_manifest(
        config_dir,
        version,
        runtime=runtime or "copilot-cli",
        flat_command_file_names=managed_command_file_names,
        include_nested_commands=False,
        include_hooks=False,
        agent_suffixes=(".md",),
        metadata=manifest_metadata or None,
        install_scope=install_scope,
        explicit_target=explicit_target,
    )


# ---------------------------------------------------------------------------
# Uninstall
# ---------------------------------------------------------------------------


def uninstall_copilot_cli(
    target_dir: Path,
    *,
    config_dir: Path,
    allow_empty_config_removal: bool,
) -> dict[str, int]:
    """Uninstall GPD from a Copilot CLI config directory.

    Removes GPD-specific files/directories, preserves user content.
    Returns a dict with counts of removed items.
    """
    counts: dict[str, int] = {
        "commands": 0,
        "agents": 0,
        "hooks": 0,
        "dirs": 0,
        "legacy_mcp_servers": 0,
    }
    managed_hooks = managed_hook_paths(target_dir)
    tracked_command_files = _load_manifest_copilot_command_files(target_dir)

    # 1. Remove command/gpd-*.md files
    command_dir = target_dir / "command"
    if command_dir.exists() and tracked_command_files:
        for name in tracked_command_files:
            command_path = command_dir / name
            if command_path.is_file():
                command_path.unlink()
                counts["commands"] += 1

    # 2. Remove get-physics-done directory
    gpd_dir = target_dir / "get-physics-done"
    if gpd_dir.exists():
        shutil.rmtree(gpd_dir)
        counts["dirs"] += 1

    # 2b. Remove file manifest and local patches
    manifest_file = target_dir / MANIFEST_NAME
    if manifest_file.exists():
        manifest_file.unlink()
    patches_path = target_dir / PATCHES_DIR_NAME
    if patches_path.exists():
        shutil.rmtree(patches_path)

    # 3. Remove GPD agent files (gpd-*.md only)
    agents_dir = target_dir / "agents"
    if agents_dir.exists():
        for f in agents_dir.iterdir():
            if f.name.startswith("gpd-") and f.name.endswith(".md"):
                f.unlink()
                counts["agents"] += 1

    # 4. Remove GPD hooks
    hooks_dir = target_dir / "hooks"
    if hooks_dir.exists():
        for rel_path in sorted(managed_hooks):
            hook_path = target_dir / rel_path
            if hook_path.is_file():
                hook_path.unlink()
                counts["hooks"] += 1

    # 4b. Remove GPD update cache files.
    cache_dir = target_dir / CACHE_DIR_NAME
    for cache_path in (
        cache_dir / UPDATE_CACHE_FILENAME,
        cache_dir / f"{UPDATE_CACHE_FILENAME}.inflight",
    ):
        if cache_path.is_file():
            cache_path.unlink()

    # 5. Remove configuration left by older GPD MCP projections.
    removed_config = _cleanup_copilot_config(config_dir)
    if removed_config:
        counts["legacy_mcp_servers"] += len(removed_config)

    # Prune empty directories
    for path in (
        command_dir,
        agents_dir,
        hooks_dir,
        cache_dir,
        target_dir,
    ):
        prune_empty_ancestors(path, stop_at=target_dir.parent)

    # Remove copilot.json if empty
    if allow_empty_config_removal:
        remove_empty_json_object_file(config_dir / "copilot.json")

    return counts


# ---------------------------------------------------------------------------
# Adapter class
# ---------------------------------------------------------------------------


class CopilotCliAdapter(RuntimeAdapter):
    """Adapter for GitHub Copilot CLI."""

    tool_name_map = _TOOL_NAME_MAP
    strip_sub_tags_in_shared_markdown = True

    @property
    def runtime_name(self) -> str:
        return "copilot-cli"

    def project_markdown_surface(
        self,
        content: str,
        *,
        surface_kind: str,
        path_prefix: str,
        command_name: str | None = None,
        bridge_command: str | None = None,
    ) -> str:
        del command_name
        if surface_kind != "command":
            return super().project_markdown_surface(
                content,
                surface_kind=surface_kind,
                path_prefix=path_prefix,
                bridge_command=bridge_command,
            )
        return _render_copilot_command_markdown(content, path_prefix=path_prefix, bridge_command=bridge_command)

    def translate_shared_command_references(self, content: str) -> str:
        public_prefix = self.public_command_surface_prefix
        content = content.replace("`gpd:`", f"`{public_prefix}`")
        return rewrite_runtime_command_surfaces_to_public(content, public_prefix=public_prefix)

    # --- Template method hooks ---

    def _compute_path_prefix(self, target_dir: Path, is_global: bool) -> str:
        return compute_path_prefix(
            target_dir,
            self.config_dir_name,
            is_global=is_global,
            explicit_target=getattr(self, "_install_explicit_target", False),
        )

    def runtime_install_required_relpaths(self) -> tuple[str, ...]:
        """Return Copilot CLI-owned files required for a complete install."""
        return ()

    def missing_install_artifacts(self, target_dir: Path) -> tuple[str, ...]:
        """Return missing Copilot CLI install artifacts, including the command surface."""
        missing = list(super().missing_install_artifacts(target_dir))
        missing.extend(missing_flat_command_artifacts(target_dir, _copilot_flat_command_policy()))
        return tuple(dict.fromkeys(missing))

    def _install_commands(self, gpd_root: Path, target_dir: Path, path_prefix: str, failures: list[str]) -> int:
        commands_src = gpd_root / "commands"
        command_dir = target_dir / "command"
        command_dir.mkdir(parents=True, exist_ok=True)
        bridge_command = self.runtime_cli_bridge_command(target_dir)
        generated_command_files: set[str] = set()
        count = copy_flattened_commands(
            commands_src,
            command_dir,
            "gpd",
            path_prefix,
            target_dir,
            gpd_root / "specs",
            self._current_install_scope_flag(),
            bridge_command,
            explicit_target=getattr(self, "_install_explicit_target", False),
            managed_command_files=generated_command_files,
        )
        self._generated_command_files = tuple(sorted(generated_command_files))
        if count <= 0 or not self._generated_command_files:
            failures.append("command/gpd-*.md")
        return count

    def _install_content(self, gpd_root: Path, target_dir: Path, path_prefix: str, failures: list[str]) -> None:
        bridge_command = self.runtime_cli_bridge_command(target_dir)

        def _translate(content: str, prefix: str, install_scope: str | None = None) -> str:
            translated = super(CopilotCliAdapter, self).translate_shared_markdown(
                content,
                prefix,
                install_scope=install_scope,
            )
            return _rewrite_gpd_cli_invocations(translated, bridge_command)

        failures.extend(
            install_gpd_content(
                gpd_root / "specs",
                target_dir,
                path_prefix,
                self.runtime_name,
                install_scope=self._current_install_scope_flag(),
                markdown_transform=_translate,
                explicit_target=getattr(self, "_install_explicit_target", False),
            )
        )
        skill_dest = target_dir / "get-physics-done"
        self._gpd_files_count = sum(1 for _ in skill_dest.rglob("*") if _.is_file())

    def _install_agents(self, gpd_root: Path, target_dir: Path, path_prefix: str, failures: list[str]) -> int:
        agents_src = gpd_root / "agents"
        if agents_src.exists():
            agents_dest = target_dir / "agents"
            bridge_command = self.runtime_cli_bridge_command(target_dir)
            return copy_agents_as_agent_files(
                agents_src,
                agents_dest,
                path_prefix,
                gpd_root / "specs",
                self._current_install_scope_flag(),
                bridge_command,
            )
        return 0

    def _install_version(self, target_dir: Path, version: str, failures: list[str]) -> None:
        skill_dest = target_dir / "get-physics-done"
        skill_dest.mkdir(parents=True, exist_ok=True)
        version_dest = skill_dest / "VERSION"
        try:
            version_dest.write_text(version, encoding="utf-8")
        except Exception as exc:
            failures.append(f"VERSION: {exc}")

    def _install_hooks(self, gpd_root: Path, target_dir: Path, failures: list[str]) -> None:
        del gpd_root, target_dir, failures
        # Copilot CLI does not wire any bundled Python hook surface.
        self._hooks_count = 0

    def _configure_runtime(self, target_dir: Path, is_global: bool) -> dict[str, object]:
        del is_global
        legacy_mcp_removed = _cleanup_copilot_config(target_dir)

        return {
            "target": str(target_dir),
            "hooks": getattr(self, "_hooks_count", 0),
            "gpd_files": getattr(self, "_gpd_files_count", 0),
            "legacyMcpConfigRemoved": bool(legacy_mcp_removed),
        }

    def runtime_permissions_status(self, target_dir: Path, *, autonomy: str) -> dict[str, object]:
        """Report Copilot CLI permission status.

        Copilot CLI does not have a documented approval/permission control.
        """
        config_path = target_dir / "copilot.json"
        desired_mode = "yolo" if autonomy == "yolo" else "default"
        return {
            "runtime": self.runtime_name,
            "desired_mode": desired_mode,
            "configured_mode": "default",
            "config_aligned": True,
            "requires_relaunch": False,
            "managed_by_gpd": False,
            "settings_path": str(config_path),
            "message": f"{self.display_name} does not expose a runtime-managed permission surface.",
        }

    def sync_runtime_permissions(self, target_dir: Path, *, autonomy: str) -> dict[str, object]:
        """Copilot CLI does not support runtime permission sync."""
        status = self.runtime_permissions_status(target_dir, autonomy=autonomy)
        return {
            **status,
            "changed": False,
            "sync_applied": False,
        }

    def _cleanup_runtime_config(self, target_dir: Path) -> list[str]:
        return _cleanup_copilot_config(target_dir)

    def _write_manifest(self, target_dir: Path, version: str) -> None:
        write_manifest(
            target_dir,
            version,
            runtime=self.runtime_name,
            install_scope=self._current_install_scope_flag(),
            explicit_target=getattr(self, "_install_explicit_target", False),
            managed_command_file_names=getattr(self, "_generated_command_files", ()),
        )

    def uninstall(self, target_dir: Path) -> dict[str, object]:
        """Remove GPD from a Copilot CLI config directory."""
        from gpd.core.observability import gpd_span

        with gpd_span("adapter.uninstall", runtime=self.runtime_name, target=str(target_dir)) as span:
            self._validate_target_runtime(target_dir, action="uninstall from")
            result = uninstall_copilot_cli(
                target_dir,
                config_dir=target_dir,
                allow_empty_config_removal=self._has_authoritative_install_manifest(target_dir),
            )
            removed: list[str] = []
            if result["commands"]:
                removed.append(f"{result['commands']} GPD commands")
            if result["dirs"]:
                removed.append("get-physics-done/")
            if result["agents"]:
                removed.append(f"{result['agents']} GPD agents")
            if result["hooks"]:
                removed.append(f"{result['hooks']} GPD hooks")
            if result["legacy_mcp_servers"]:
                removed.append("copilot.json legacy GPD MCP servers")

            span.set_attribute("gpd.removed_count", len(removed))
            logger.info("Uninstalled GPD from %s: removed %d items", self.runtime_name, len(removed))

            return {"runtime": self.runtime_name, "target": str(target_dir), "removed": removed}


__all__ = [
    "CopilotCliAdapter",
    "convert_tool_name",
    "convert_to_copilot_frontmatter",
    "copy_flattened_commands",
    "copy_agents_as_agent_files",
    "write_manifest",
    "uninstall_copilot_cli",
]
