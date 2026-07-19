<purpose>Execute approved plans with flexible root scheduling; never plan,
automatically verify, or close.</purpose>

<authority>Fixed PLAN requirements bind execution; suggested methods may adapt
to evidence. Ask before changing the research contract.</authority>

<process>

## 1. Resolve and gate

Run `gpd --raw init execute-phase "$PHASE" --stage phase_bootstrap`. Stop on
missing plans, invalid plan contracts, conflicts, or a non-authoritative project
contract. Read approved CONTEXT/PLAN, required results, conventions, and needed
references. Before execution-side computations, dispatches, or writes, run the
focused plan/reference/tool preflight. Route an invalid plan to
`gpd:plan-phase`; route invalid planning back to `gpd:plan-phase`. Do not create
or repair plans inside execute.

Stable knowledge documents are advisory background: they never override direct
evidence, active conventions, decisive prior results, or an explicit approach
lock. Ask before widening scope.

## 2. Choose execution strategy

The current thread owns scheduling and retains flexibility. It may:

- execute ordered, coupled, or small work directly;
- use one child for a bounded task when separate context helps;
- run independent, non-overlapping tasks concurrently;
- regroup or serialize when dependencies change.

Do not impose a fixed wave count or mandatory parallelism. Never invoke `gpd-planner`.
Load only the selected role brief from
`references/orchestration/agent-role-index.md`. Give each child objective,
inputs, allowed paths, required output, safeguards, and stop condition. Children
write exclusive artifacts, but do not write `STATE.md`, `state.json`, `ROADMAP.md`, or Git; they return compact `gpd_return` plus artifact paths.

## 3. Execute and accept artifacts

Run necessary checks with assumptions, signs, normalization, units, uncertainty,
and limits visible. Always validate returned files and scientific claims before accepting them. Apply all accepted child return updates once at a group boundary:

```bash
gpd --raw apply-return-updates RETURN_1.md RETURN_2.md
```

Root alone performs the resulting shared-state write and Git commit. For each
plan, write SUMMARY.md with actual method, result, evidence and limitations,
open questions, and files changed. Separate derived results, numerical evidence,
literature claims, and conjecture. Do not claim verification merely because
tests pass or files exist.

## 4. Completion boundary

When all selected plans have accepted SUMMARY artifacts, report results,
evidence, limits, unfinished work, and useful independent checks. Ask:

```text
Question 1
Topic: Independent post-execution check
Description & target: Decide whether a separate check should precede formal verification.
Options:
A. Run the recommended risk-matched check(s)
B. Choose specific check type(s)
C. Skip for now (Recommended only for low-risk work)
Reason: A separate check should add evidence, not ceremony.
```

For B, offer proof, mathematics, numerical, physics, convention, and regression
options. Confirm the selected set before dispatch; run only it and attach
compact findings to SUMMARY or a required audit artifact.

Regardless of choice, do not invoke `gpd:verify-work`, generate
VERIFICATION.md, mark the phase verified, or close/advance the phase. End with
the choices to run `gpd:verify-work ${PHASE}`, continue, or stop.

</process>

<success_criteria>Root owned state/Git, SUMMARY records evidence and limits, the
user chose any check, and no lifecycle transition was automatic.</success_criteria>
