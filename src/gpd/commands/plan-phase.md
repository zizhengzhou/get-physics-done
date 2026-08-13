---
name: gpd:plan-phase
description: Create a user-approved phase plan with fixed requirements and adaptable methods
argument-hint: "[phase] [--research] [--skip-research] [--gaps] [--skip-verify] [--light] [--inline-discuss]"
context_mode: project-required
requires:
  files: ["GPD/ROADMAP.md", "GPD/STATE.md"]
allowed-tools:
  - file_read
  - file_write
  - shell
  - find_files
  - search_files
  - task
  - ask_user
  - web_fetch
help:
  group: Planning and execution
  order: 180
  compact_description: Build a detailed execution plan for a phase
  display_signature: gpd:plan-phase <number>
  notes:
    - Plan checks are optional and user-selected; proof-bearing work still requires an independent audit before its claim is accepted.
  root_detail_order: 100
---

<objective>Create PLAN.md in the current thread; separate fixed requirements
from adaptable suggestions and do not invoke a planner.</objective>

<execution_context>
@{GPD_INSTALL_DIR}/workflows/plan-phase/phase-bootstrap.md
</execution_context>

Read `{GPD_INSTALL_DIR}/templates/plan.md` only when drafting or revising a PLAN.
Read `{GPD_INSTALL_DIR}/templates/plan-contract-schema.md` only when the PLAN
actually uses a machine-readable `contract:` block.

<context>Phase: $ARGUMENTS (optional). Flags select research intake, documented
gaps, optional plan-check decline, or light form; none waives proof audit.
Proof plans state claim, hypotheses/domain, conclusion, and audit duty.</context>

<process>Follow the authority through drafting, optional one-pass check, user
approval, validation, and commit. When available, use only the compact
`GPD/evidence/evidence-pack.md` for literature evidence; do not load full
NotebookLM history.</process>
