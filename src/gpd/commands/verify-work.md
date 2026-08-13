---
name: gpd:verify-work
description: Verify an executed phase with a user-confirmed risk-matched check set
argument-hint: "[phase] [--dimensional] [--limits] [--convergence] [--regression] [--all]"
context_mode: project-required
requires:
  files: ["GPD/ROADMAP.md"]
review-contract:
  review_mode: review
  schema_version: 1
  required_outputs:
    - "GPD/phases/XX-name/XX-VERIFICATION.md"
  required_evidence:
    - roadmap
    - phase summaries
    - artifact files
  blocking_conditions:
    - missing project state
    - missing roadmap
    - missing phase artifacts
    - degraded review integrity
  preflight_checks:
    - command_context
    - project_state
    - roadmap
    - phase_lookup
    - phase_artifacts
    - phase_summaries
    - phase_proof_review
  required_state: phase_executed
allowed-tools:
  - file_read
  - ask_user
  - shell
  - find_files
  - search_files
  - file_edit
  - file_write
  - task
help:
  group: Validation and analysis
  order: 290
  compact_description: Run physics verification checks
  display_signature: gpd:verify-work [phase]
  root_detail_order: 120
---

<objective>After `phase_executed`, run confirmed checks and write one canonical
VERIFICATION.md; do not auto-plan, repair, execute, or close.</objective>

<execution_context>
@{GPD_INSTALL_DIR}/workflows/verify-work/session-router.md
</execution_context>

Read `{GPD_INSTALL_DIR}/templates/verification-report.md` only after the selected
checks have run and immediately before writing the authoritative report.

<context>Phase: $ARGUMENTS (optional; otherwise ask for an executed phase).</context>

<process>Follow the included authority: ask a lettered multi-select, confirm it,
then run the selected local checks.</process>
