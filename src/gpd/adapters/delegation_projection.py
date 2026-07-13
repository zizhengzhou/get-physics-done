"""Runtime-neutral projection of canonical GPD delegation declarations."""

from __future__ import annotations

import re
from dataclasses import dataclass

from gpd.adapters.install_utils import (
    _markdown_fence_marker,
    render_markdown_frontmatter,
    split_markdown_frontmatter,
)
from gpd.adapters.runtime_catalog import RuntimeCapabilityPolicy

_TASK_CALL_START_RE = re.compile(r"\btask\(\s*(?=(?:prompt|subagent_type)\s*=)")
_DELEGATION_NOTE_RE = re.compile(r"<runtime_delegation>\n.*?</runtime_delegation>\n*", re.DOTALL)
_QUOTED_ARGUMENT_VALUE = r'(?:(?:"(?:\\.|[^"\\])*")|(?:\'(?:\\.|[^\'\\])*\')|(?:[^,\n)]+))'


@dataclass(frozen=True, slots=True)
class DelegationCall:
    start: int
    end: int
    text: str


def project_delegation_for_runtime(content: str, capabilities: RuntimeCapabilityPolicy) -> str:
    """Project canonical task calls into semantic runtime handoffs."""
    calls = _find_task_calls(content)
    has_legacy_prose = any(
        marker in content
        for marker in (
            "task()",
            "task(...)",
            "subagent_type",
            "readonly=false",
            "run_in_background=true",
        )
    )
    if not calls and not has_legacy_prose:
        return content

    projected = content
    for call in reversed(calls):
        rewritten = _project_task_call(call.text)
        projected = projected[: call.start] + rewritten + projected[call.end :]

    projected = _rewrite_legacy_delegation_prose(projected)
    projected = _downgrade_handoff_fences(projected)
    note = _delegation_note(capabilities)
    return _prepend_delegation_note(projected, note)


def _find_task_calls(content: str) -> tuple[DelegationCall, ...]:
    calls: list[DelegationCall] = []
    cursor = 0
    while match := _TASK_CALL_START_RE.search(content, cursor):
        start = match.start()
        index = content.find("(", start) + 1
        depth = 1
        quote: str | None = None
        escaped = False
        while index < len(content):
            char = content[index]
            if quote is not None:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == quote:
                    quote = None
            elif char in {'"', "'"}:
                quote = char
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    end = index + 1
                    calls.append(DelegationCall(start=start, end=end, text=content[start:end]))
                    cursor = end
                    break
            index += 1
        else:
            cursor = match.end()
    return tuple(calls)


def _project_task_call(call: str) -> str:
    projected = re.sub(r"^task\(", "handoff(", call, count=1)
    projected = re.sub(r"\bsubagent_type\s*=", "role=", projected)
    projected = re.sub(
        rf"\bmodel[ \t]*=[ \t]*{_QUOTED_ARGUMENT_VALUE}[ \t]*,?",
        'model_policy="runtime-default",',
        projected,
    )
    projected = re.sub(r"\breadonly\s*=\s*false\s*,?", 'write_scope="scoped-write",', projected)
    projected = re.sub(r"\brun_in_background\s*=\s*true\s*,?", "parallelizable=true,", projected)
    return projected


def _rewrite_legacy_delegation_prose(content: str) -> str:
    projected = content.replace("`task(...)`", "`runtime handoff declaration`")
    projected = projected.replace("task(...)", "runtime handoff declaration")
    projected = projected.replace("`task()`", "`runtime handoff`")
    projected = projected.replace("task()", "runtime handoff")
    projected = projected.replace("subagent_type", "role brief")
    projected = projected.replace("readonly=false", "scoped write access")
    projected = projected.replace("run_in_background=true", "parallelizable handoff")
    projected = projected.replace("`model=`", "`runtime model policy`")
    return projected


def _delegation_note(capabilities: RuntimeCapabilityPolicy) -> str:
    if capabilities.delegation_surface == "none":
        route = "No native child-agent surface is declared; execute sequentially in the main context."
    else:
        route = "Use the runtime's available child-agent surface; do not infer unsupported API parameters."
    return (
        "<runtime_delegation>\n"
        f"{route} Each handoff uses a fresh context, the named role brief, scoped writable paths, the local artifact "
        "gate, and the required structured return. The runtime chooses the model.\n"
        "</runtime_delegation>\n\n"
    )


def _prepend_delegation_note(content: str, note: str) -> str:
    preamble, frontmatter, separator, body = split_markdown_frontmatter(content)
    if not frontmatter:
        return note + _DELEGATION_NOTE_RE.sub("", content)
    body = _DELEGATION_NOTE_RE.sub("", body)
    return render_markdown_frontmatter(preamble, frontmatter, separator, note + body)


def _downgrade_handoff_fences(content: str) -> str:
    rendered: list[str] = []
    active_marker: str | None = None
    opening_line = ""
    body_lines: list[str] = []
    for line in content.splitlines(keepends=True):
        marker = _markdown_fence_marker(line.lstrip())
        if active_marker is None:
            if marker is None:
                rendered.append(line)
                continue
            active_marker = marker
            opening_line = line
            body_lines = []
            continue
        if marker == active_marker:
            body = "".join(body_lines)
            rendered.append(_text_fence(opening_line, active_marker) if "handoff(" in body else opening_line)
            rendered.append(body)
            rendered.append(line)
            active_marker = None
            opening_line = ""
            body_lines = []
            continue
        body_lines.append(line)
    if active_marker is not None:
        rendered.append(opening_line)
        rendered.extend(body_lines)
    return "".join(rendered)


def _text_fence(opening_line: str, marker: str) -> str:
    stripped = opening_line.lstrip()
    indent = opening_line[: len(opening_line) - len(stripped)]
    eol = "\n" if opening_line.endswith("\n") else ""
    return f"{indent}{marker}text{eol}"
