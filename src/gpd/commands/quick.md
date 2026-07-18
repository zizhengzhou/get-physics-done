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


<objective>
Execute one small research task after a brief discussion and user-approved
in-chat mini-plan. The current thread normally performs the work directly,
writes one SUMMARY, and asks whether to run an independent check. Do not invoke
a planner or create PLAN.md by default.
</objective>

<execution_context>
@{GPD_INSTALL_DIR}/workflows/quick/task-bootstrap.md
</execution_context>

<context>
@GPD/STATE.md
</context>

<process>Follow the included authority. Root owns execution, optional bounded
child use, SUMMARY validation, shared-state application, Git, and promotion to
a normal phase when quick scope is exceeded.</process>
