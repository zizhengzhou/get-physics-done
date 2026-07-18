---
name: gpd:execute-phase
description: Execute approved phase plans with flexible root-owned scheduling
argument-hint: "<phase-number> [--gaps-only]"
context_mode: project-required
requires:
  files: ["GPD/ROADMAP.md"]
allowed-tools:
  - file_read
  - file_write
  - file_edit
  - find_files
  - search_files
  - shell
  - task
  - ask_user
help:
  group: Planning and execution
  order: 190
  compact_description: Run all plans in a phase, or only gap-closure plans
  display_signature: gpd:execute-phase <phase-number> [--gaps-only]
  root_detail_order: 110
---

<objective>
Execute approved plans. The current thread chooses direct, sequential, or
parallel child work from actual dependencies. It never invokes a planner and
does not automatically verify or close the phase.
</objective>

<execution_context>
@{GPD_INSTALL_DIR}/workflows/execute-phase/phase-bootstrap.md
</execution_context>

<arguments>
Phase: $ARGUMENTS

- `--gaps-only`: only gap-closure plans.
</arguments>

<process>
Follow the included authority. Root owns child acceptance, batched shared-state
updates, SUMMARY artifacts, Git, and the post-execution check question.
</process>
