# GPD on Windows

GPD adds structured physics-research commands to Claude Code, Codex, Gemini
CLI, GitHub Copilot CLI, or OpenCode.

In these docs, "runtime" means the AI terminal app you talk to.

Back to the onboarding hub: [GPD Onboarding Hub](./README.md).

## What you need first

* Windows 10 or 11
* Internet access
* Permission to install software
* Node.js 20 or newer
* Python 3.11 or newer with `venv`
* One supported runtime that already starts from Terminal:
  Claude Code, Codex, Gemini CLI, GitHub Copilot CLI, or OpenCode

## Open a terminal

Use one of these:

* Open the Start menu, type `PowerShell`, then open **Windows PowerShell** or
  **Terminal**
* Right-click the Start button and choose **Terminal**

If you have a choice, use PowerShell.

## Check Node and Python

Run:

```powershell
node --version
npm --version
npx --version
python --version
py --version
python -m venv --help
```

You want:

* Node `20` or newer
* Python `3.11` or newer
* `python -m venv --help` to print help text instead of an error

If `python` is not recognized, try `py`.

## Install or update missing tools

If Node or Python is missing, the simplest path for most beginners is to use
the official installer pages linked below.

If you prefer to install from PowerShell and `winget` is available:

* If Node is missing, run:

```powershell
winget install OpenJS.NodeJS.LTS
```

* If Python is missing, run:

```powershell
winget install Python.Python.3.11
```

After installing either tool, close PowerShell, open a new one, and rerun the
version checks.

## Windows-specific runtime notes

* Claude Code on Windows requires Git for Windows or WSL. If you plan to use
  Claude Code, install Git for Windows first.
* Codex CLI is available on macOS, Windows, and Linux. On Windows, use native
  PowerShell with the Windows sandbox by default; use WSL2 when your workflow
  needs Linux-native tools or already lives in WSL2.
* OpenCode's official docs also recommend WSL for the best Windows experience.

## Make sure your runtime works

Before installing GPD, confirm that your runtime starts from Terminal:

* Claude Code: `claude --version`
* Codex: `codex --help`
* Gemini CLI: `gemini --help`
* GitHub Copilot CLI: `gh copilot --help`
* OpenCode: `opencode --help`

Then use the matching runtime guide:

<!-- markdownlint-disable MD004 -->
<!-- gpd-public-surface:runtime-doc-links:start -->
- [Claude Code quickstart](./claude-code.md)
- [Gemini CLI quickstart](./gemini-cli.md)
- [Codex quickstart](./codex.md)
- [OpenCode quickstart](./opencode.md)
- [GitHub Copilot CLI quickstart](./github-copilot-cli.md)
<!-- gpd-public-surface:runtime-doc-links:end -->
<!-- markdownlint-enable MD004 -->

## Install GPD

Most beginners should install GPD into one runtime at a time and use `--local`.

<!-- gpd-public-surface:os-install-matrix:start -->
| Runtime | Install command |
| --- | --- |
| Claude Code | `npx -y get-physics-done --claude --local` |
| Gemini CLI | `npx -y get-physics-done --gemini --local` |
| Codex | `npx -y get-physics-done --codex --local` |
| OpenCode | `npx -y get-physics-done --opencode --local` |
| GitHub Copilot CLI | `npx -y get-physics-done --copilot --local` |
<!-- gpd-public-surface:os-install-matrix:end -->

## Confirm success

1. In PowerShell, run:

```powershell
gpd --help
```

1. Open your runtime and run the matching GPD help command from the generated
   table:

<!-- markdownlint-disable MD013 -->
<!-- gpd-public-surface:supported-runtimes-table:start -->
| Runtime | `npx` flag | Help | Start | Tour | New work | Existing work | Return later |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claude Code | `--claude` | `/gpd:help` | `/gpd:start` | `/gpd:tour` | `/gpd:new-project --minimal` | `/gpd:map-research` | `/gpd:resume-work` |
| Gemini CLI | `--gemini` | `/gpd:help` | `/gpd:start` | `/gpd:tour` | `/gpd:new-project --minimal` | `/gpd:map-research` | `/gpd:resume-work` |
| Codex | `--codex` | `$gpd-help` | `$gpd-start` | `$gpd-tour` | `$gpd-new-project --minimal` | `$gpd-map-research` | `$gpd-resume-work` |
| OpenCode | `--opencode` | `/gpd-help` | `/gpd-start` | `/gpd-tour` | `/gpd-new-project --minimal` | `/gpd-map-research` | `/gpd-resume-work` |
| GitHub Copilot CLI | `--copilot` | `/gpd-help` | `/gpd-start` | `/gpd-tour` | `/gpd-new-project --minimal` | `/gpd-map-research` | `/gpd-resume-work` |
<!-- gpd-public-surface:supported-runtimes-table:end -->
<!-- markdownlint-enable MD013 -->

If that works, the install is in good shape. If you are not sure what fits this
folder yet, use the runtime-specific `start` command below. If you want a
guided overview first, use the runtime-specific `tour` command below.

## Codex Plugin Preview On Windows

The Codex plugin preview is opt-in and does not replace
`npx -y get-physics-done --codex --local`. Maintainers can build and install the
preview from native PowerShell:

```powershell
uv run python scripts/build_codex_plugin.py --force
gpd --help
Get-Command gpd-mcp-state
codex plugin marketplace add .\dist\codex-plugin-preview
codex plugin add get-physics-done@gpd-preview
```

Open a new Codex task after installation. Codex Desktop and Codex CLI both
need that new-task boundary before newly installed skills and MCP tools are
available.

The preview archive contains regular files and does not require Windows
Developer Mode or symlink privileges. Its MCP entries call the installed
`gpd-mcp-*` console scripts, so the Python environment's `Scripts` directory
must be on `PATH` in the terminal that launches Codex.

When testing an update, rebuild with a fresh cache key before reinstalling:

```powershell
$cachebuster = "local-" + [DateTime]::UtcNow.ToString("yyyyMMdd-HHmmss")
uv run python scripts/build_codex_plugin.py --force --cachebuster $cachebuster
codex plugin add get-physics-done@gpd-preview
```

Roll back by rebuilding or extracting the earlier validated preview version and
reinstalling it. Remove only the plugin preview with:

```powershell
codex plugin remove get-physics-done@gpd-preview
codex plugin marketplace remove gpd-preview
```

Those commands do not uninstall or modify a legacy GPD adapter installation.

## Where to go next

Use the exact command for your runtime:

<!-- markdownlint-disable MD013 -->
<!-- gpd-public-surface:os-next-steps-table:start -->
| What you want to do | Claude Code / Gemini CLI | Codex | OpenCode / GitHub Copilot CLI |
| --- | --- | --- | --- |
| Not sure which path fits this folder | `/gpd:start` | `$gpd-start` | `/gpd-start` |
| Want a guided overview | `/gpd:tour` | `$gpd-tour` | `/gpd-tour` |
| Start a new project | `/gpd:new-project --minimal` | `$gpd-new-project --minimal` | `/gpd-new-project --minimal` |
| Map an existing folder | `/gpd:map-research` | `$gpd-map-research` | `/gpd-map-research` |
| Rediscover the workspace in your normal terminal | `gpd resume` | `gpd resume` | `gpd resume` |
| Continue in the reopened runtime | `/gpd:resume-work` | `$gpd-resume-work` | `/gpd-resume-work` |
<!-- gpd-public-surface:os-next-steps-table:end -->
<!-- markdownlint-enable MD013 -->

Use the generated recovery ladder when you are returning later:

<!-- markdownlint-disable MD013 -->
<!-- gpd-public-surface:recovery-note:start -->
Recovery ladder: use `gpd resume` for the current-workspace read-only recovery snapshot. If that is the wrong workspace, use `gpd resume --recent` to find the workspace first, then continue inside that workspace with `resume-work`. After resuming, `suggest-next` is the fastest next command. Before stepping away mid-phase, run `pause-work` so that ladder has an explicit handoff to restore later. Fresh context resets are for context management, not as a recovery step; run `gpd resume` in your normal terminal only when workspace rediscovery is needed.
<!-- gpd-public-surface:recovery-note:end -->
<!-- markdownlint-enable MD013 -->

## Official docs

* Microsoft: [Install Windows Terminal](https://learn.microsoft.com/windows/terminal/install)
* Node.js: [Download Node.js](https://nodejs.org/en/download)
* Python: [Python downloads](https://www.python.org/downloads/)
* Git for Windows: [Download Git for Windows](https://git-scm.com/downloads/win)
* OpenAI: [Codex Windows setup](https://developers.openai.com/codex/windows)
