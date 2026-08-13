---
template_version: 2
type: summary-template
---

# Summary Template

Use this template for each plan SUMMARY. A SUMMARY is a compact result and
provenance record for downstream GPD operations; it is not the human-readable
phase narrative.

If the source PLAN contains a `contract:` block, read
`{GPD_INSTALL_DIR}/templates/contract-results-schema.md` immediately before
writing frontmatter and treat that canonical schema as the single detailed rule
source, including its exact list-trimming semantics. Include
its canonical `plan_contract_ref`, `contract_results`, `comparison_verdicts`,
and `uncertainty_markers` fields. `suggested_contract_checks` is verification
only. Do not invent non-canonical frontmatter aliases. Otherwise keep
frontmatter minimal.

```markdown
# Plan Summary: Title

## Question Addressed

[The bounded scientific question answered or advanced.]

## Assumptions and Conventions Used

- [Assumption, definition, units, sign, normalization, or regime]

## Work Performed

[Concise account of the method actually used.]

## Research Record

[Only consequential choices, failed approaches, method changes, unexpected
behavior, and observations needed to understand or reproduce the conclusion.]

## Results

- [Derived, computed, observed, or literature-supported result, with uncertainty
  and validity range where applicable]

## Evidence and Reproducibility

- [Source, derivation, command, code path, dataset, comparison, or output]

## Interpretation

[What the results establish, suggest, or fail to establish.]

## Limitations and Unresolved Questions

- [Known approximation, missing check, ambiguity, or open question]

## Files Produced or Changed

- [Relative path]: [scientific purpose]
```

Separate direct calculations, derived estimates, literature claims, numerical
evidence, and conjectures. Passing implementation tests does not by itself
establish a physical claim.
