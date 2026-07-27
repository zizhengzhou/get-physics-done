---
name: gpd:discuss-phase
description: Gather user-approved phase decisions through structured adaptive discussion
argument-hint: "<phase> [--auto|--compact]"
context_mode: project-required
allowed-tools:
  - file_read
  - file_write
  - shell
  - find_files
  - search_files
  - ask_user
help:
  group: Planning and execution
  order: 120
  compact_description: Capture phase context before planning
  display_signature: gpd:discuss-phase <number>
---


<objective>Gather approved phase decisions in adaptive topic rounds.</objective>

<execution_context>
@{GPD_INSTALL_DIR}/workflows/discuss-phase.md
</execution_context>

<late_read_authorities>
Read `{GPD_INSTALL_DIR}/templates/context.md` only when writing or updating `{phase}-CONTEXT.md`. Do not load the template during unresolved-scope analysis, user questioning, or compact initial-information collection.
</late_read_authorities>

<context>
Phase number: $ARGUMENTS (required)
</context>

<process>Follow the workflow; write and commit only after approval.</process>

<success_criteria>Structured questions; approved, validated CONTEXT; no rigid
method prescription.</success_criteria>
