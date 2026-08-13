---
template_version: 1
type: phase-plan-template
---

# Phase Plan Template

Use this template for phase PLAN files. The plan fixes the scientific question,
inputs, outputs, and standards of evidence while leaving methods adaptable. Add
a machine-readable `contract:` block only when the work needs stable IDs and
cross-artifact validation; in that case read
`{GPD_INSTALL_DIR}/templates/plan-contract-schema.md` immediately before writing
the frontmatter.

```markdown
# Phase XX: Title - Plan

## Research Objective

[Question advanced by this plan and the bounded result it should establish.]

## Starting Assumptions and Conventions

- [Assumption or convention]: [validity range or source]

## Required Inputs

- [Prior result, source, dataset, code, definition, or parameter set]

## Expected Scientific Outputs

- [Derivation, quantitative result, comparison, dataset, figure, code result,
  or research note]

## Acceptance Evidence

- [Evidence that would support or reject each expected result]
- [Required limiting case, baseline, uncertainty estimate, or independent check]

## Dependencies

- [Required earlier result or ordering relation; use `None` when independent]

## Suggested Approach

[A concise recommended method and ordering. This section is guidance unless an
item is explicitly marked as fixed by the user or another authority.]

## Decision Points and Stopping Conditions

- [Observation that selects between methods, requires user input, changes scope,
  or makes the planned conclusion unsupported]
```

Split a phase into multiple PLAN files only when there are distinct outputs or
real dependencies. Do not expand routine work into administrative subtasks.
