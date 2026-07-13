# Codex Plugin Preview Distribution RFC

Status: preview implementation for evaluation. The legacy runtime adapter is
the supported default.

## Objective

Distribute the verified Codex skill projection through a native Codex plugin
without changing GPD's physics contracts, project schemas, public command
names, or verification semantics.

The preview must improve discovery and packaging while keeping runtime
installation and permission ownership explicit.

## Decisions

* The preview is opt-in. `npx -y get-physics-done --codex` remains the default
  installation path.
* The plugin owns skill discovery and its declared MCP process configuration.
* The separately installed Python package owns `gpd` and `gpd-mcp-*` entry
  points, deterministic CLI control flow, project state, and physics logic.
* Codex owns plugin caching, marketplace registration, task reload, approvals,
  sandboxing, filesystem access, and network access.
* The plugin does not install hooks or Codex agent role files in this phase.
* A plugin-first migration requires separate acceptance evidence and is not
  implied by shipping this preview.

## Artifact Layout

The builder emits a local marketplace bundle and a deterministic zip:

```text
gpd-codex-plugin-preview/
  .agents/
    plugins/
      marketplace.json
  plugins/
    get-physics-done/
      .codex-plugin/plugin.json
      .mcp.json
      skills/
        gpd-*/
          SKILL.md
          agents/openai.yaml
```

`.agents/plugins/marketplace.json` declares the `gpd-preview` marketplace. The
plugin name, outer directory name, and manifest name are all
`get-physics-done`.

## Build Contract

Run:

```bash
uv run python scripts/build_codex_plugin.py --force
```

The builder must:

* Read the plugin version from `pyproject.toml`.
* Project skills from canonical command Markdown through the Codex adapter's
  verified renderer.
* Use the portable `gpd` launcher instead of a build-machine Python path.
* Generate exactly the canonical public command set and `agents/openai.yaml`
  metadata.
* Keep every skill at or below 500 lines.
* Reject source checkout, staging, or output paths embedded in a skill.
* Reject approval, sandbox, permission, hook, or app controls in the plugin
  manifest and MCP companion file.
* Produce a byte-reproducible zip for the same source tree.

Release and CI builds omit `--cachebuster` so the archive remains
reproducible. Local update testing supplies a unique cache key:

```bash
uv run python scripts/build_codex_plugin.py --force \
  --cachebuster "local-$(date -u +%Y%m%d-%H%M%S)"
```

The resulting version is `<package-version>+codex.<cachebuster>`. The builder
validates the token and replaces the prior suffix instead of stacking suffixes.

The two adapter lifecycle commands are projected specially. `gpd-update` and
`gpd-reapply-patches` route users through the plugin marketplace lifecycle;
they must not mutate a legacy adapter patch directory inside the Codex plugin
cache.

## Runtime Dependency

The plugin does not bootstrap Python. Before installing the plugin, the same
environment that launches Codex must resolve:

```bash
gpd --help
gpd-mcp-state --help
```

Failure to resolve either command is a missing runtime dependency, not a
plugin permission problem. The preview must report this boundary plainly.

## MCP Profile

The preview declares these non-optional core servers:

* `gpd-conventions`
* `gpd-errors`
* `gpd-patterns`
* `gpd-protocols`
* `gpd-state`
* `gpd-verification`

The profile intentionally omits `gpd-skills` because Codex already discovers
the projected skills natively. It also omits `gpd-arxiv`, which requires an
optional Python extra and network-dependent validation.

Server names, Python entry points, tool contracts, and server topology remain
unchanged. The plugin only selects a smaller Codex-native default profile.

## Permission Boundary

The manifest declares capabilities for UI discovery, not authorization. It
must not contain or generate:

* Codex `approval_policy` values
* Codex `sandbox_mode` values
* Filesystem or network grants
* Hook registration
* Agent role registration

Users retain their existing Codex permission configuration. Installing the
plugin must not widen it.

## Install And Rollback

After extracting or building the marketplace bundle:

```bash
codex plugin marketplace add ./dist/codex-plugin-preview
codex plugin add get-physics-done@gpd-preview
```

Start a new Codex task after every install or reinstall. Update by rebuilding
the same local marketplace with a fresh `--cachebuster` and rerunning
`codex plugin add`.

Remove the preview with:

```bash
codex plugin remove get-physics-done@gpd-preview
codex plugin marketplace remove gpd-preview
```

Rollback uses an earlier validated bundle with the same marketplace name.
Plugin removal and rollback must not remove a legacy adapter install or its
project data.

## Release Gates

CI and release preparation must verify:

* Plugin manifest schema and current package version parity
* Exact skill count, minimal skill frontmatter, UI metadata, and line budget
* Exact MCP profile and published console entry point parity
* Absence of build-machine paths and permission controls
* Deterministic archive output
* Windows and POSIX projection tests
* Validation by the current Codex plugin schema helper during local release
  review

The preview zip is a CI or release-preparation artifact. It is not published as
the default npm or PyPI installation surface.

## Promotion Criteria

Plugin-first distribution can be proposed only after evidence covers:

* Clean install with only the Python runtime dependency present
* Reinstall, rollback, and uninstall without cache or marketplace drift
* Codex CLI and Desktop discovery after a new-task boundary
* MCP startup diagnostics for missing runtime entry points
* Forward smoke tasks for planning, execution, verification, and paper writing
* No regression in public command names, physics contracts, or project state
* A migration path for hooks and registered agent roles, or a decision to keep
  those surfaces outside the plugin

Until those gates are approved, documentation must continue to present the
legacy installer first and label the plugin as preview.
