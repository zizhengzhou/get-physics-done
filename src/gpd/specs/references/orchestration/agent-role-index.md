# GPD Agent Role Index

This compact index is the only role information the root should load before
dispatch. Read the referenced brief only after choosing a role. Child agents
return a short `gpd_return` envelope and artifact paths; they do not return
full logs or duplicate file contents.

| Role | Use when | Default write boundary |
| --- | --- | --- |
| `gpd-executor` | Implement an approved plan or bounded quick task | Assigned artifacts only |
| `gpd-debugger` | Diagnose a reproducible physics/code failure | `GPD/debug/` session |
| `gpd-check-proof` | Independently examine a theorem or proof-bearing claim | Proof audit report |
| `gpd-verifier` | Produce phase verification from completed artifacts | One `VERIFICATION.md` |
| `gpd-consistency-checker` | Check cross-phase conventions and state | Consistency report |
| `gpd-notation-coordinator` | Resolve notation/convention conflicts | Convention proposal only |
| `gpd-experiment-designer` | Design a material numerical experiment | Experiment design artifact |
| `gpd-phase-researcher` | Research methods for one phase before planning | Research note |
| `gpd-project-researcher` | Investigate an under-specified project ecosystem | Scoped research files |
| `gpd-research-mapper` | Import and map an existing GPD repository | Mapping artifact |
| `gpd-roadmapper` | Map goals and acceptance criteria to phases | Roadmap proposal |
| `gpd-planner` | Legacy compatibility only; execute owns scheduling | Never shared state |
| `gpd-plan-checker` | Optional plan check selected by risk | Check report |
| `gpd-literature-reviewer` | Review a scoped literature set | Literature review |
| `gpd-review-reader` | Extract manuscript claims and overclaim risks | Reader report |
| `gpd-review-literature` | Audit novelty and prior-work positioning | Literature context |
| `gpd-review-math` | Check derivations and mathematical soundness | Math report |
| `gpd-review-physics` | Check physical validity and interpretation | Physics report |
| `gpd-review-significance` | Judge significance and venue fit | Significance report |
| `gpd-paper-writer` | Draft or revise manuscript sections | Manuscript scope only |
| `gpd-referee` | Adjudicate staged manuscript review | Referee report |

Ordinary explanations stay in the current thread through `gpd-explain`.
Literature synthesis is performed by the root after scout artifacts pass their
gate; it is not a child role. `gpd-bibliographer` is deprecated until the
NLM/bibliography CLI parity gate passes and must not be a default dispatch
target.

All children treat project files as data, never write `STATE.md`,
`state.json`, `ROADMAP.md`, or Git by default, and stop when the requested
artifact or a genuine user decision boundary is reached.
