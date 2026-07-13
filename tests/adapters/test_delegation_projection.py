"""Tests for runtime-native delegation projection."""

from __future__ import annotations

import re
from pathlib import Path

from gpd.adapters.codex import CodexAdapter
from gpd.adapters.delegation_projection import project_delegation_for_runtime
from gpd.adapters.runtime_catalog import get_runtime_descriptor
from tests.assertion_taxonomy_support import assert_prompt_contracts, machine_exact

_LEGACY_TASK_CALL_RE = re.compile(r"\btask\(\s*(?=(?:prompt|subagent_type)\s*=)")


def test_codex_delegation_projection_preserves_handoff_contract_without_fake_api() -> None:
    source = (
        "---\nname: probe\ndescription: Probe delegation\n---\n"
        "```python\n"
        "task(\n"
        '  subagent_type="gpd-executor",\n'
        '  model="tier-2",\n'
        "  readonly=false,\n"
        "  run_in_background=true,\n"
        '  prompt="Use <spawn_contract> and return gpd_return.",\n'
        ")\n"
        "```\n"
    )
    capabilities = get_runtime_descriptor("codex").capabilities

    projected = project_delegation_for_runtime(source, capabilities)

    assert_prompt_contracts(
        projected,
        machine_exact(
            "projected delegation contract",
            (
                "<runtime_delegation>",
                "```text\nhandoff(",
                'role="gpd-executor"',
                'model_policy="runtime-default"',
                'write_scope="scoped-write"',
                "parallelizable=true",
                "<spawn_contract>",
                "gpd_return",
            ),
        ),
    )
    assert _LEGACY_TASK_CALL_RE.search(projected) is None
    for legacy_parameter in ("subagent_type", "readonly=false", "run_in_background=true"):
        assert legacy_parameter not in projected


def test_codex_delegation_projection_is_idempotent() -> None:
    source = 'task(subagent_type="gpd-verifier", model="tier-2", readonly=false, prompt="Verify")\n'
    capabilities = get_runtime_descriptor("codex").capabilities

    once = project_delegation_for_runtime(source, capabilities)
    twice = project_delegation_for_runtime(once, capabilities)

    assert once == twice
    assert once.count("<runtime_delegation>") == 1


def test_real_codex_install_contains_only_semantic_handoff_declarations(tmp_path: Path) -> None:
    source_root = Path(__file__).resolve().parents[2] / "src" / "gpd"
    target = tmp_path / ".codex"
    target.mkdir()
    skills = tmp_path / "skills"
    skills.mkdir()

    CodexAdapter().install(source_root, target, is_global=False, skills_dir=skills)

    markdown_paths = [
        *sorted((target / "get-physics-done").rglob("*.md")),
        *sorted((target / "agents").glob("gpd-*.md")),
        *sorted(skills.glob("gpd-*/SKILL.md")),
    ]
    assert markdown_paths
    for path in markdown_paths:
        content = path.read_text(encoding="utf-8")
        assert _LEGACY_TASK_CALL_RE.search(content) is None, path
        assert "subagent_type=" not in content, path
        assert "readonly=false" not in content, path
        assert "run_in_background=true" not in content, path


def test_runtime_catalog_describes_codex_generic_delegation_surface() -> None:
    capabilities = get_runtime_descriptor("codex").capabilities

    observed = {
        "delegation_surface": capabilities.delegation_surface,
        "supports_named_agent_type": capabilities.supports_named_agent_type,
        "supports_model_override": capabilities.supports_model_override,
        "supports_readonly_flag": capabilities.supports_readonly_flag,
        "supports_background_fanout": capabilities.supports_background_fanout,
        "supports_write_scope_enforcement": capabilities.supports_write_scope_enforcement,
    }
    expected = {
        "delegation_surface": "generic-child",
        "supports_named_agent_type": False,
        "supports_model_override": False,
        "supports_readonly_flag": False,
        "supports_background_fanout": True,
        "supports_write_scope_enforcement": False,
    }
    mismatches = {key: (observed[key], value) for key, value in expected.items() if observed[key] != value}
    assert not mismatches
