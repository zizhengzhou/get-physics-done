<purpose>Create user-approved PLAN.md files in the current thread. Do not
invoke `gpd-planner`.</purpose>

<scientific_contract>Fix objective, assumptions, conventions, outputs,
dependencies, evidence, and acceptance criteria; leave methods adaptable unless
the user or authority fixes them.</scientific_contract>

<process>

## 1. Resolve and preflight

Resolve the requested or next unplanned phase with
`gpd --raw init plan-phase "$PHASE" --stage phase_bootstrap`. Stop on missing
state, a non-authoritative project contract, roadmap/state conflict, convention
conflict, or unresolved user decisions. Never overwrite, stash, reset, or hide
user work.

Treat `project_contract` as approved scope only when
`project_contract_gate.authoritative` is true. Otherwise stop before planning,
surface `project_contract_load_info` and `project_contract_validation`, and ask
for contract repair.

Read the ROADMAP entry, approved CONTEXT.md, required prior outputs,
conventions, relevant SUMMARY/VERIFICATION, anchors, and direct evidence.
Knowledge documents are advisory and never override conventions, context,
direct evidence, or primary sources. Carry decisive comparisons and falsifiers
into the plan.
`--research`, `--skip-research`, `--gaps`, and `--light` change breadth, not the
scientific acceptance contract.

## 2. Draft in the current thread

Do not spawn a planner. Draft the smallest sufficient plan and separate:

Immediately before drafting or revising PLAN files, read
`{GPD_INSTALL_DIR}/templates/plan.md`. Load
`{GPD_INSTALL_DIR}/templates/plan-contract-schema.md` only if this PLAN needs a
machine-readable `contract:` block.

1. **Fixed requirements**: decisions, assumptions, conventions, inputs,
   expected outputs, exclusions, decisive comparisons, acceptance criteria, and
   validation evidence.
2. **Suggested approach**: methods, order, tools, numerical strategy, and
   optional child boundaries; leave these adaptable.

Split only for real dependencies or outputs. Each unit states goal, inputs,
artifact, dependencies, evidence, and stop condition. Proof work states claim,
hypotheses/domain, conclusion, and independent audit; numerical work states
convergence/error evidence and limits. Check tools or a fallback. Let evidence
choose an approach; otherwise keep alternatives open. Ask before widening
scope. Research artifacts default to English; identifiers and filenames remain
English ASCII.

## 3. Optional plan check

Plan checking is not automatic. Ask:

```text
Question 1
Topic: Plan review choice
Description & target: Decide whether the draft needs an independent check.
Options:
A. Review and decide now without a checker (Recommended for routine work)
B. Run one targeted plan check
C. Revise the plan first
Reason: Use a separate check only when independence adds evidence.
```

If B, run exactly one risk-matched check, using `gpd-plan-checker` only when
separate context helps. Do not create a planner-checker repair loop; present
findings and revise only accepted issues.

## 4. User acceptance and commit

The user, not a checker, decides whether the plan passes. Ask:

```text
Question 2
Topic: Final PLAN approval
Description & target: Confirm fixed requirements and adaptable suggestions.
Options:
A. Approve the PLAN and commit it (Recommended)
B. Request specific revisions
C. Return to phase discussion
Reason: Execution begins only from a user-approved plan.
```

Do not commit before A. After A, run focused plan validation and commit only
approved PLAN files:

```bash
gpd commit "docs(${PHASE}): add approved phase plan" --files "${PLAN_FILES[@]}"
```

Report real validation gaps; never add scientifically empty formal text to
pass a check. End with `gpd:execute-phase ${PHASE}`.

</process>

<success_criteria>The approved plan distinguishes binding requirements from
adaptable methods and makes assumptions, conventions, evidence, and pass
criteria explicit.</success_criteria>
