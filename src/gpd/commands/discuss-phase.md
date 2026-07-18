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


<objective>
Gather user-approved phase decisions before planning. Questions are structured
and grouped into topic rounds, but the discussion has no arbitrary depth or
round cap.
</objective>

<execution_context>
@{GPD_INSTALL_DIR}/workflows/discuss-phase.md
</execution_context>

<late_read_authorities>
Read `{GPD_INSTALL_DIR}/templates/context.md` only when writing or updating `{phase}-CONTEXT.md`. Do not load the template during gray-area discovery, user questioning, or compact-form intake.
</late_read_authorities>

<context>
Phase number: $ARGUMENTS (required)
</context>

<process>
Execute the included workflow. Do not write or commit CONTEXT.md until the user
approves the final decision record. Preserve the late-read template rule.
  </process>

<success_criteria>

- Gray areas identified through intelligent analysis of the physics
- Questions used numbered, lettered options with recommendations and reasons
- Topic rounds remained manageable while follow-up depth stayed adaptive
- Scope creep redirected to deferred ideas
- CONTEXT.md captures decisions, not vague aspirations
- User approved and committed the final context when commit policy enabled it
  </success_criteria>
