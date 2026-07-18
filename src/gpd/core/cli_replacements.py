"""Canonical CLI routes for deterministic GPD command redirects."""

from __future__ import annotations

CLI_REDIRECTS: dict[str, str] = {
    "add-todo": "todo add <title> [--area <ascii-slug>] [--context <text>]",
    "check-todos": "todo list [--area <ascii-slug>]",
    "compact-state": "state compact",
    "decisions": "decisions [phase|impact|keyword]",
    "settings": "settings [--set KEY=VALUE ...]",
    "set-profile": "config set-profile <profile>",
    "set-tier-models": "config set-tier-models --runtime <runtime> [--tier-1 <id>] [--tier-2 <id>] [--tier-3 <id>]",
    "show-phase": "phase show <phase-number>",
    "sync-state": "state repair-sync",
    "undo": "undo [<commit>] [--yes]",
    "update": "update --config-dir <runtime-config-dir> [--yes]",
    "reapply-patches": "reapply-patches --config-dir <runtime-config-dir> [--patches-dir <dir>] [--yes]",
    "record-backtrack": "record-backtrack --phase <id> --stage <stage> --trigger <text> ...",
    "record-insight": "record-insight <description> --phase <id> --prevention <text>",
    "error-patterns": "error-patterns [<category>] [--domain <domain>]",
    "graph": "graph [--format json|mermaid|ascii]",
    "health": "health [--fix]",
    "help": "help [--all] [--command <name>]",
    "tour": "tour [--all|--reference]",
    "export": "export --format html|latex|zip|all [--overwrite] [--commit]",
    "export-logs": "observe export [--format jsonl|json|markdown] [--output-dir <dir>]",
}


def cli_redirect_for(command_name: str) -> str | None:
    """Return the public local-CLI route for a legacy command name."""

    return CLI_REDIRECTS.get(command_name.strip().removeprefix("gpd-"))
