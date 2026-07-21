# Pre-NLM Prompt Reduction Audit

Baseline: `origin/main` at `0f417695`.

Method: measure the fully expanded command prompt with the same helper used by
the prompt-reduction gate. The baseline values were measured from
`origin/main@0f417695`; current values include the installed command wrapper
and expanded model-visible includes. Character counts are a stable regression
metric, not a tokenizer-specific token estimate.

| Workflow | Baseline chars | Current chars | Reduction |
| --- | ---: | ---: | ---: |
| `discuss-phase` | 9,815 | 4,652 | 52.6% |
| `plan-phase` | 9,088 | 4,842 | 46.7% |
| `execute-phase` | 5,602 | 4,380 | 21.8% |
| `verify-work` | 8,001 | 5,387 | 32.7% |
| `quick` | 8,746 | 3,325 | 62.0% |

Combined ordinary lifecycle (`discuss`, `plan`, `execute`, `verify`):
`32,506 -> 19,261` characters, a `40.7%` reduction.

Quick path: `8,746 -> 3,325` characters, a `62.0%` reduction.

Interpretation: the approved ordinary-lifecycle gate of at least 40% and quick
gate of at least 60% are both met, with limited margin. Agent role briefs and
the root role index use separate budgets.
