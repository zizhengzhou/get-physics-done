# Codex Quickstart for GPD

Use this if you are a physics researcher and want GPD inside the OpenAI Codex
CLI.

The legacy adapter install below remains the supported default. Codex Desktop
and Codex CLI can also load the opt-in plugin preview described later in this
guide. The preview uses the same generated skill projection, but its install,
cache, and task-restart lifecycle belongs to Codex rather than the GPD adapter.

This guide uses the simplest path to get started. OpenAI's official Codex docs
may list additional install, auth, or platform-specific options.

Back to the onboarding hub: [GPD Onboarding Hub](./README.md).

## Choose this runtime if

Use Codex if you want GPD inside the OpenAI Codex CLI and are comfortable with
the `$gpd-...` command style.

The official Codex CLI docs list macOS, Windows, and Linux support. On Windows,
run Codex natively in PowerShell with the Windows sandbox for the normal path,
or use WSL2 when your repository or tools need a Linux-native environment.

## What must already be true

* You already have Codex installed and can launch `codex` from your normal
  terminal.
* Node.js 20+ and Python 3.11+ with `venv` are installed.
* You are in the folder where you want this research project to live.
* This guide uses `--local`, so GPD is installed only for the current folder.

## 1) Confirm `codex` works

From your normal terminal:

```bash
codex --help
```

If that prints help text, Codex is installed and launchable.
If `codex` is missing, install the runtime first with:

```bash
npm install -g @openai/codex
```

## 2) Install, start, and use GPD

<!-- markdownlint-disable MD013 -->
<!-- gpd-public-surface:runtime-quickstart-codex:start -->
From your normal terminal:

```bash
npx -y get-physics-done --codex --local
codex
```

Inside Codex:

```text
$gpd-help
$gpd-start
$gpd-tour
$gpd-new-project --minimal
$gpd-map-research
$gpd-resume-work
```

Suggested order for beginners: `$gpd-help`, `$gpd-start`, `$gpd-tour`, then either `$gpd-new-project --minimal`, `$gpd-map-research`, or `$gpd-resume-work`.

Return to work from your normal terminal with `gpd resume` or `gpd resume --recent`, then reopen `codex` in the right folder and run `$gpd-resume-work`.

After your first successful start or later, use `$gpd-settings` to review autonomy, workflow defaults, model-cost posture, runtime permission sync, and preset/tier overrides. The safest starting point is `review` plus runtime defaults. Favor scientific rigor and explicit uncertainty over agreement-seeking, and keep missing evidence or artifacts explicit instead of inventing them.
<!-- gpd-public-surface:runtime-quickstart-codex:end -->
<!-- markdownlint-enable MD013 -->

The first time you run Codex, it should prompt you to sign in with your
ChatGPT account or an API key.

## Opt-In Plugin Preview

The plugin preview is for maintainers and evaluators. It does not replace the
legacy installer yet. Build it from a source checkout with:

```bash
uv run python scripts/build_codex_plugin.py --force
```

The command creates `dist/codex-plugin-preview` and the deterministic archive
`dist/get-physics-done-codex-plugin-preview.zip`. The directory is a local
Codex marketplace, so install it with:

```bash
codex plugin marketplace add ./dist/codex-plugin-preview
codex plugin add get-physics-done@gpd-preview
```

Start a new Codex task after installation or reinstall. A running task does not
reload newly installed skills or MCP configuration.

The preview has these deliberate limits:

<!-- markdownlint-disable MD004 -->

* It requires an installed GPD Python runtime whose `gpd` and `gpd-mcp-*`
  entry points are available on `PATH`.
* It contains all 71 public GPD skills and their Codex UI metadata.
* It enables six non-optional core MCP servers. It omits the redundant
  `gpd-skills` server and the optional arXiv bridge.
* It does not install hooks, register agent role files, or change Codex
  approval, sandbox, filesystem, or network settings.
* The `gpd-update` and `gpd-reapply-patches` skills use the Codex plugin
  lifecycle instead of the legacy adapter patch directory.

<!-- markdownlint-enable MD004 -->

Before launching Codex, verify the runtime dependency from the same terminal:

```bash
gpd --help
gpd-mcp-state --help
```

Update a rebuilt local preview with:

```bash
uv run python scripts/build_codex_plugin.py --force \
  --cachebuster "local-$(date -u +%Y%m%d-%H%M%S)"
codex plugin add get-physics-done@gpd-preview
```

Remove the preview without touching a legacy GPD install with:

```bash
codex plugin remove get-physics-done@gpd-preview
codex plugin marketplace remove gpd-preview
```

See [Codex Plugin Preview Distribution RFC](./dev/codex-plugin-distribution-rfc.md)
for the artifact contract, permission boundary, and promotion gates.

## What success looks like

You are in the right place when:

* `codex --help` works.
* `npx -y get-physics-done --codex --local` finishes without errors.
* Inside Codex, `$gpd-help` shows the GPD command list.
* `$gpd-start` routes a beginner to the right entry point.
* `$gpd-tour` gives a read-only walkthrough of the main commands.
* `$gpd-new-project --minimal`, `$gpd-map-research`, or `$gpd-resume-work`
  starts the right GPD flow for new work, existing research, or an existing
  GPD project.

## Quick troubleshooting

* If a command is missing, make sure you are typing it inside Codex, not in
  your normal terminal.
* If `codex` is not found, install or relaunch Codex first.
* If Codex says you are not signed in, finish the Codex login flow, then
  rerun `$gpd-help`.

## Official docs

* OpenAI: [Codex CLI docs](https://developers.openai.com/codex/cli)
* OpenAI: [Codex authentication](https://developers.openai.com/codex/auth)
* OpenAI: [Codex Windows setup](https://developers.openai.com/codex/windows)
