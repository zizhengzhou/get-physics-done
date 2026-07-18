<purpose>
Create one or more user-approved PLAN.md files from the phase context. The
current thread owns planning; do not invoke `gpd-planner`.
</purpose>

<scientific_contract>
Plans fix the research objective, assumptions, conventions, deliverables,
dependencies, evidence, and acceptance criteria. They may recommend methods,
checks, tools, or ordering, but must leave these adaptable unless the user or
scientific contract explicitly requires them.
</scientific_contract>

<process>

## 1. Resolve and preflight

Resolve the requested or next unplanned phase with
`gpd --raw init plan-phase "$PHASE" --stage phase_bootstrap`. Stop on missing
project state, an invalid/non-authoritative project contract, roadmap/state
conflict, or convention conflict. Inspect the worktree and never overwrite,
stash, reset, or hide user changes.

Read only the phase's ROADMAP entry, approved CONTEXT.md, relevant prior
SUMMARY/VERIFICATION artifacts, active conventions, and explicitly required
references. If material decisions remain unresolved, route back to
`gpd:discuss-phase`; do not invent user choices.

Treat stable knowledge documents as advisory background: they may identify
methods or references, but never override the approved context, active
conventions, direct evidence, or a stronger primary source. Surface required
prior outputs, benchmark/reference anchors, and fast falsifiers in the plan.

`--research` permits bounded method/literature research before planning.
`--skip-research` uses existing evidence. `--gaps` plans only documented
verification gaps. `--light` requests a shorter plan. These flags change
breadth, not the scientific acceptance contract.

## 2. Build the plan in the current thread

Do not spawn a planner. Use the repository context and current model judgment
to draft the smallest plan that can achieve the phase objective.

Separate two classes visibly:

1. **Fixed requirements**: user decisions, assumptions, conventions, required
   inputs, deliverables, decisive comparisons, forbidden proxies, and pass
   criteria.
2. **Suggested approach**: plausible methods, task ordering, tools, numerical
   strategy, or optional subagent boundaries. State why the suggestion is
   useful and when execution may adapt it.

Split work only where outputs or dependencies are genuinely distinct. Do not
invent a fully specified task graph merely to satisfy a template. For each
planned unit, state the goal, inputs, output artifact, dependencies, validation
evidence, and stopping condition. Proof-bearing work must state the theorem or
claim, parameters, hypotheses, domains/quantifiers, intended conclusion, and
independent audit requirement. Numerical work must state convergence/error
evidence and relevant limiting cases.

Check that required tools are available or name an accepted fallback before
execution. Prefer prior decisive evidence when it already selects an approach;
otherwise keep alternatives open unless the user explicitly locks one. Do not
silently widen scope; route scope changes to the user.

Write the draft PLAN.md in English unless the user explicitly requested
Chinese research artifacts. Internal IDs, keys, enums, slugs, and filenames
remain English ASCII.

## 3. Optional plan check

Plan checking is not automatic. After presenting the draft, ask:

```text
Question 1
Topic: Plan review route
Description & target: Decide whether this PLAN is ready or needs an independent check.
Options:
A. Review the plan now and decide without a separate checker (Recommended for routine work)
B. Run one targeted plan check before the final decision
C. Revise the plan first
Reason: A avoids a redundant checker loop; B is appropriate for proof-bearing, high-cost, or high-blast-radius work.
```

If B is selected, run exactly one risk-matched check. Use `gpd-plan-checker`
only when an independent context is useful; otherwise perform an equivalent
main-thread audit. Do not start a planner-checker repair loop. Present findings,
revise only accepted issues, then ask for final approval.

## 4. User acceptance and commit

The user, not a checker, decides whether the plan passes. Ask:

```text
Question 2
Topic: Final PLAN approval
Description & target: Confirm that the PLAN captures the fixed research contract while leaving the suggested method adaptable.
Options:
A. Approve the PLAN and commit it (Recommended)
B. Request specific revisions
C. Return to phase discussion
Reason: Execution may begin only from a plan the user has accepted.
```

Do not commit before A. If B or C is selected, revise or route back and ask
again after the issue is resolved. Once approved, run focused plan validation
and commit only the approved PLAN files:

```bash
gpd commit "docs(${PHASE}): add approved phase plan" --files "${PLAN_FILES[@]}"
```

If validation fails, report the actual contract gap and return to the user;
never add formal text with no scientific meaning merely to satisfy a check.
End by offering `gpd:execute-phase ${PHASE}`.

</process>

<success_criteria>
- The current thread authored the plan without `gpd-planner`.
- Fixed requirements and suggested methods are visibly distinct.
- Assumptions, conventions, outputs, dependencies, evidence, and pass criteria
  are sufficient for execution while method choice remains adaptable.
- Any independent check was user-selected and ran once.
- The user explicitly approved the final PLAN before its Git commit.
</success_criteria>
