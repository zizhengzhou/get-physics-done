<purpose>
Execute user-approved phase plans while letting the current thread choose the
least costly sound execution strategy. Execution never invokes a planner and
never automatically verifies or closes the phase.
</purpose>

<authority>
PLAN.md fixed requirements are binding. Suggested methods and ordering are
adaptable when evidence or repository conditions justify a better route. A
material change to the research question, assumptions, conventions,
deliverables, or pass criteria requires user approval before continuing.
</authority>

<process>

## 1. Resolve and gate

Resolve the phase with
`gpd --raw init execute-phase "$PHASE" --stage phase_bootstrap`. Read the
approved PLAN files, CONTEXT.md, required prior results, conventions, and only
the references needed for the active work. Stop on missing plans, invalid plan
contracts, state/roadmap conflicts, or a non-authoritative project contract.

Before execution-side computations, dispatches, or writes, run the focused
plan contract, reference, and required-tool preflight available in the runtime.
Route an invalid plan to `gpd:plan-phase`; a missing required tool must stop or
use only a fallback already accepted in the plan.

`--gaps-only` selects only approved gap-closure PLAN files. Do not create or
repair plans inside execute; route invalid planning back to `gpd:plan-phase`.

## 2. Choose execution strategy

The current thread owns scheduling and retains flexibility throughout the
phase. It may:

- execute ordered, coupled, or small work directly;
- use one child for a bounded task when separate context improves focus;
- run independent, non-overlapping tasks concurrently;
- regroup or serialize tasks when new dependencies appear.

Do not impose a fixed wave count, one-agent-per-plan rule, or mandatory
parallelism. Never invoke `gpd-planner`. Load only the selected role brief from
`references/orchestration/agent-role-index.md`; the root does not load every
agent brief.

Stable knowledge documents are advisory background and never override the
approved plan, active conventions, direct evidence, or decisive prior results.
Use an explicit approach lock when evidence does not decide between materially
different routes. Do not silently widen scope; ask the user before changing the
research contract.

When dispatching a child, specify objective, inputs, allowed write paths,
required output, scientific safeguards, and stop condition. Children:

- write only mutually exclusive authorized artifacts;
- do not write `STATE.md`, `state.json`, `ROADMAP.md`, or Git;
- return a compact `gpd_return` plus artifact paths, not logs or copied file
  bodies;
- stop at a genuine user decision or failed scientific invariant.

## 3. Execute and validate artifacts

Work from dependencies and scientific risk, not from template ceremony.
During implementation, run the ordinary tests, numerical sanity checks,
dimension checks, or limiting cases needed to establish that each produced
artifact is usable. These implementation checks are part of execution and do
not substitute for the optional independent check offered later.

After each independent group completes, validate returned files and scientific
claims before accepting them. Apply all accepted child return updates once at
the group boundary:

```bash
gpd --raw apply-return-updates RETURN_1.md RETURN_2.md
```

Root alone performs the resulting shared-state write and Git commit. Prefer
the fewest coherent commits compatible with recovery; do not commit empty or
no-op state changes.

For each completed plan, write or update its SUMMARY.md with the actual method,
result, evidence, limitations, unresolved questions, and files changed. A
SUMMARY must distinguish derived results, numerical evidence, literature
claims, and conjecture. Do not claim verification merely because tests pass or
files exist.

## 4. Execution completion boundary

When all selected plans have accepted SUMMARY artifacts, report:

- completed and incomplete plans;
- key results and evidence;
- limitations, uncertainty, and unresolved issues;
- implementation checks already run;
- recommended independent check types, if any.

Then ask:

```text
Question 1
Topic: Independent post-execution check
Description & target: Decide whether to run a separate check before formal phase verification.
Options:
A. Run the recommended risk-matched check(s)
B. Choose specific check type(s)
C. Skip the independent check for now (Recommended only for low-risk work)
Reason: Independent checks are valuable when the result is proof-bearing, numerically sensitive, convention-dependent, or cross-phase; they should not run by default when they add no evidence.
```

If B is selected, offer a lettered multi-select from proof, mathematics,
numerical convergence, physics interpretation, conventions, and regression.
Confirm the selected set before dispatch. Run only those checks and attach
their compact findings to the SUMMARY or a specifically required audit
artifact. The current thread decides whether a separate child is useful.

Convention checks may identify inconsistencies, but execute performs no
automatic notation repair. Route any repair that changes the convention
authority to a separate, user-approved continuation.

Regardless of the selection, do not invoke `gpd:verify-work`, generate
VERIFICATION.md, mark the phase verified, or close/advance the phase inside
execute. End with the explicit next choices: run `gpd:verify-work ${PHASE}`,
do more phase work, or stop.

</process>

<success_criteria>
- Only approved plan scope was executed; material contract changes were
  confirmed by the user.
- The root selected direct or child execution based on actual dependencies.
- No planner ran and no child wrote shared state, roadmap, or Git.
- Accepted child updates were batched at a boundary and SUMMARY artifacts
  report evidence and limitations honestly.
- The user was asked whether to run an independent check.
- Execute did not automatically verify or close the phase.
</success_criteria>
