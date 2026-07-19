---
name: gpd:quick
description: Run one bounded research task with an in-chat mini-plan and SUMMARY
context_mode: project-required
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
  group: Starter commands
  order: 110
  compact_description: Run one small bounded task without the full phase workflow
  display_signature: gpd:quick
---


<objective>Run one bounded task from an approved in-chat mini-plan to one
SUMMARY, with no planner or default PLAN.md.</objective>

<execution_context>
@{GPD_INSTALL_DIR}/workflows/quick/task-bootstrap.md
</execution_context>

<context>
@GPD/STATE.md
</context>

<process>Follow the authority; root owns artifacts, shared state, Git, and
scope promotion.</process>
