---
template_version: 2
type: phase-context-template
---

# Phase Context Template

Use this template for `GPD/phases/XX-name/XX-CONTEXT.md`. Record the approved
scientific decisions that planning must preserve. Do not prescribe an execution
method unless the user explicitly fixed it. Omit empty optional detail rather
than adding formal text.

```markdown
# Phase XX: Title - Context

## Research Question

[The precise question this phase is intended to answer.]

## Scope and Target

[What is included, what is excluded, and the scientific result or deliverable
that ends the phase.]

## Assumptions

- [Assumption]: [justification, validity range, and what would change if false]

## Conventions and Definitions

- [Symbol, normalization, units, sign, coordinate, regulator, or operational
  definition needed to interpret the result]

## Required Evidence and Prior Results

- [Primary source, prior project result, benchmark, dataset, or direct
  calculation that must be read, used, reproduced, or compared]

## Success Criteria

- [Observable conclusion, proof obligation, quantitative comparison, validated
  artifact, or other evidence that would answer the research question]

## User Decisions

- **Fixed:** [Approved scientific requirement or explicitly selected method]
- **Adaptable:** [Area deliberately left to researcher judgment]

## Open and Deferred Questions

- **Open in this phase:** [Question that planning or execution must resolve]
- **Deferred:** [Related question outside the present scope]
```

Keep the user's load-bearing wording recognizable. Distinguish assumptions from
definitions, requested conclusions from established results, and fixed decisions
from adaptable choices. Use `None identified` where an explicit absence matters.
