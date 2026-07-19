# Pre-NLM Prompt Reduction Audit

Baseline: `origin/main` at `0f417695`.

Method: for each core workflow, sum UTF-8 character counts for the workflow
root and every authority declared by its stage manifest. The baseline uses the
same manifest-declared paths from `origin/main`; the working tree uses the
single active stage authority. This measures the authority surface loaded for
workflow construction, not runtime tokenization and not static references.

| Workflow | Baseline chars | Current chars | Reduction | Baseline files | Current files |
| --- | ---: | ---: | ---: | ---: | ---: |
| `discuss-phase` | 8,232 | 5,423 | 34.1% | 1 | 1 |
| `plan-phase` | 48,522 | 600 | 98.8% | 9 | 1 |
| `execute-phase` | 94,271 | 689 | 99.3% | 16 | 1 |
| `verify-work` | 37,956 | 457 | 98.8% | 6 | 1 |
| `quick` | 26,335 | 406 | 98.5% | 4 | 1 |

Combined ordinary lifecycle (`discuss`, `plan`, `execute`, `verify`):
`188,981 -> 7,169` characters, a `96.2%` reduction.

Quick path: `26,335 -> 406` characters, a `98.5%` reduction.

Interpretation: the reduction comes primarily from replacing eager multi-stage
authority loading with one active stage per workflow. Legacy stage files remain
available as compatibility references where the manifest no longer routes to
them. The audit does not claim that every installed prompt or agent brief is
below a separate budget; those are measured by the surface audit and role
brief checks.
