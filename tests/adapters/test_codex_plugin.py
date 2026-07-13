from __future__ import annotations

import hashlib
import json
import tomllib
import zipfile
from pathlib import Path

import pytest
import yaml

from scripts.build_codex_plugin import (
    MARKETPLACE_NAME,
    MAX_SKILL_LINES,
    PLUGIN_ARCHIVE_ROOT,
    PLUGIN_MCP_SERVER_NAMES,
    PLUGIN_NAME,
    build_codex_plugin,
    validate_codex_plugin_bundle,
)
from tests.assertion_taxonomy_support import assert_prompt_contracts, machine_exact

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def built_plugin(tmp_path_factory: pytest.TempPathFactory):
    root = tmp_path_factory.mktemp("codex-plugin")
    return build_codex_plugin(
        repo_root=REPO_ROOT,
        output_dir=root / "preview",
        archive_path=root / "preview.zip",
    )


def test_plugin_template_version_matches_python_package() -> None:
    manifest = json.loads(
        (REPO_ROOT / "src/gpd/specs/plugin/codex/.codex-plugin/plugin.json").read_text(encoding="utf-8")
    )
    project = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]

    observed = {
        key: manifest[key]
        for key in ("name", "version", "skills", "mcpServers")
    }
    expected = {
        "name": PLUGIN_NAME,
        "version": project["version"],
        "skills": "./skills/",
        "mcpServers": "./.mcp.json",
    }
    mismatches = {key: (observed[key], value) for key, value in expected.items() if observed[key] != value}
    assert not mismatches
    assert "hooks" not in manifest
    assert "apps" not in manifest

    package_json = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
    assert package_json["gpdCodexPluginPreview"] == {
        "status": "preview",
        "buildCommand": "python scripts/build_codex_plugin.py",
        "artifact": "dist/get-physics-done-codex-plugin-preview.zip",
        "requiresPythonRuntime": True,
    }


def test_plugin_build_is_valid_and_portable(built_plugin) -> None:
    output_dir = Path(built_plugin.output_dir)
    plugin_root = Path(built_plugin.plugin_root)
    manifest = json.loads((plugin_root / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    marketplace = json.loads((output_dir / ".agents/plugins/marketplace.json").read_text(encoding="utf-8"))
    mcp = json.loads((plugin_root / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]

    assert validate_codex_plugin_bundle(output_dir, repo_root=REPO_ROOT) == ()
    assert built_plugin.skill_count == 71
    assert built_plugin.mcp_server_count == 6
    assert marketplace["name"] == MARKETPLACE_NAME
    assert marketplace["plugins"][0]["source"]["path"] == f"./plugins/{PLUGIN_NAME}"
    assert manifest["interface"]["capabilities"] == ["Skills", "MCP"]
    assert tuple(sorted(mcp)) == tuple(sorted(PLUGIN_MCP_SERVER_NAMES))
    assert "gpd-skills" not in mcp
    assert "gpd-arxiv" not in mcp
    assert all(entry["command"] == f"gpd-mcp-{name.removeprefix('gpd-')}" for name, entry in mcp.items())


def test_plugin_skills_keep_codex_projection_contract(built_plugin) -> None:
    plugin_root = Path(built_plugin.plugin_root)
    skill_dirs = sorted((plugin_root / "skills").iterdir())

    assert len(skill_dirs) == 71
    for skill_dir in skill_dirs:
        content = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        frontmatter_text = content.split("---", 2)[1]
        frontmatter = yaml.safe_load(frontmatter_text)
        metadata = yaml.safe_load((skill_dir / "agents/openai.yaml").read_text(encoding="utf-8"))
        assert set(frontmatter) == {"name", "description"}
        assert frontmatter["name"] == skill_dir.name
        assert len(content.splitlines()) <= MAX_SKILL_LINES
        assert metadata["interface"]["display_name"].startswith("GPD ")
        assert str(REPO_ROOT).casefold() not in content.casefold()

    update_skill = (plugin_root / "skills/gpd-update/SKILL.md").read_text(encoding="utf-8")
    patches_skill = (plugin_root / "skills/gpd-reapply-patches/SKILL.md").read_text(encoding="utf-8")
    assert_prompt_contracts(update_skill.casefold(), machine_exact("plugin update lifecycle", "plugin preview"))
    assert_prompt_contracts(patches_skill.casefold(), machine_exact("plugin patch lifecycle", "plugin cache"))
    assert "GPD_INSTALL_DIR=" not in update_skill


def test_plugin_archive_is_deterministic_and_contains_marketplace_root(built_plugin, tmp_path: Path) -> None:
    second = build_codex_plugin(
        repo_root=REPO_ROOT,
        output_dir=tmp_path / "preview",
        archive_path=tmp_path / "preview.zip",
    )
    first_archive = Path(built_plugin.archive)
    second_archive = Path(second.archive)

    assert hashlib.sha256(first_archive.read_bytes()).digest() == hashlib.sha256(second_archive.read_bytes()).digest()
    with zipfile.ZipFile(first_archive) as archive:
        names = set(archive.namelist())
    assert f"{PLUGIN_ARCHIVE_ROOT}/.agents/plugins/marketplace.json" in names
    assert f"{PLUGIN_ARCHIVE_ROOT}/plugins/{PLUGIN_NAME}/.codex-plugin/plugin.json" in names


def test_plugin_build_refuses_to_replace_outputs_without_force(built_plugin) -> None:
    with pytest.raises(FileExistsError, match="pass --force"):
        build_codex_plugin(
            repo_root=REPO_ROOT,
            output_dir=Path(built_plugin.output_dir),
            archive_path=Path(built_plugin.archive),
        )


def test_plugin_build_supports_explicit_cachebuster(tmp_path: Path) -> None:
    result = build_codex_plugin(
        repo_root=REPO_ROOT,
        output_dir=tmp_path / "preview",
        archive_path=None,
        cachebuster="local-20260714-120000",
    )
    output_dir = Path(result.output_dir)
    manifest = json.loads(
        (Path(result.plugin_root) / ".codex-plugin/plugin.json").read_text(encoding="utf-8")
    )
    base_version = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]

    assert result.version == f"{base_version}+codex.local-20260714-120000"
    assert manifest["version"] == result.version
    assert validate_codex_plugin_bundle(
        output_dir,
        repo_root=REPO_ROOT,
        expected_version=result.version,
    ) == ()
