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

<objective>
Create an executable, user-approved PLAN.md in the current thread. Do not
invoke a planner. Keep fixed research requirements distinct from suggested
methods that execution may adapt.
</objective>

<execution_context>
@{GPD_INSTALL_DIR}/workflows/plan-phase/phase-bootstrap.md
</execution_context>

<context>
Phase number: $ARGUMENTS (optional; auto-detects the next unplanned phase if omitted)
Every proof-bearing plan must state the theorem/claim, parameters, hypotheses,
domains/quantifiers, conclusion, and independent audit obligation.

**Flags:**

- `--research` -- Re-research even if `RESEARCH.md` exists
- `--skip-research` -- Skip research and plan directly
- `--gaps` -- Gap-closure mode (`VERIFICATION.md`, no research)
- `--skip-verify` -- Compatibility alias for declining an optional plan check; it never waives later proof audit
- `--light` -- Produce contract-plus-constraints plans only

Normalize the phase input before any directory lookups.
</context>

<process>
Follow the included authority. The current thread owns drafting, optional
one-pass checking, final user approval, validation, and commit.
</process>
