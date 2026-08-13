---
template_version: 2
type: verification-report-template
---

# Verification Report Template

Use this template for the single phase `XX-VERIFICATION.md`. Organize the report
by the distinct check angles selected by the user. Each angle must state what
was checked, how it was checked, the evidence obtained, its conclusion, and the
scope that remains untested. The report is the decisive readout of the selected
checks, not a restatement of execution completion.

If the source PLAN contains a `contract:` block, read
`{GPD_INSTALL_DIR}/templates/contract-results-schema.md` immediately before
writing frontmatter and apply it literally as the single detailed rule source.
Use only its canonical `plan_contract_ref`, `contract_results`,
`comparison_verdicts`, `uncertainty_markers`, and
`suggested_contract_checks` fields. Keep uncertainty explicit and record
unresolved decisive work as structured suggested checks rather than padding
prose. Keep the body organized by scientific checks rather than schema fields.

```markdown
# Phase XX: Verification

## Verification Scope

- **Claims or results examined:** [list]
- **Assumptions and validity regime:** [list]
- **Selected check angles:** [user-confirmed set]
- **Not selected or out of scope:** [list]

## [Check Angle: Physics Consistency / Mathematics / Numerical Reliability / ...]

- **Question:** [What possible error or unsupported inference was tested?]
- **Method:** [Independent derivation, dimensional analysis, limiting case,
  convergence study, baseline comparison, source inspection, etc.]
- **Evidence:** [Reproducible calculation, command, source locator, table, or file]
- **Conclusion:** [passed / failed / inconclusive / not applicable]
- **Remaining scope:** [What this check did not establish]

[Repeat once for each selected angle.]

## Cross-Check Synthesis

[Explain whether the different checks agree, conflict, or leave a common gap.
Give claim-by-claim conclusions when several claims were examined.]

## Final Assessment

**Status:** [`passed` | `gaps_found` | `expert_needed` | `human_needed`]

- **Established:** [claims supported by the completed checks]
- **Not established:** [claims beyond the evidence]
- **Required further work:** [specific missing evidence or check]
```

`status: passed` is strict: use `passed` only when every required acceptance criterion has evidence and no
selected decisive check or required decisive comparison remains unresolved;
in contract-backed frontmatter this is `status: passed` only under that strict
condition. A missing tool or inconclusive
calculation is a gap, not a pass. Report engineering validation separately from
physics, mathematics, numerical, convention, literature, or regression checks.
