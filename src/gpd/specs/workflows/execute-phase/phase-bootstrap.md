<purpose>Execute approved plans with flexible root scheduling; never plan,
automatically verify, or close.</purpose>

<authority>Fixed PLAN requirements bind execution; suggested methods may adapt
to evidence. Ask before changing the research contract.</authority>

<process>

## 1. Resolve prerequisites

Run `gpd --raw init execute-phase "$PHASE" --stage phase_bootstrap`. Stop on
missing plans, invalid plan contracts, conflicts, or a non-authoritative project
contract. Read approved CONTEXT/PLAN, required results, conventions, and needed
references. Before computation, delegation, or writes, run the focused
plan/reference/tool preflight. Route invalid planning to `gpd:plan-phase`; do
not create or repair plans during execution.

Use `project_contract` only when `project_contract_gate.authoritative` is true;
otherwise stop before computation, delegation, or writes and report the
contract load and validation findings.

Knowledge documents are advisory and never override evidence, conventions,
decisive results, or an explicit approach lock. Ask before widening scope.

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
write exclusive research outputs, but do not write `STATE.md`, `state.json`,
`ROADMAP.md`, or Git; they return compact `gpd_return` plus output paths.

## 3. Execute and assess outputs

Run necessary checks with assumptions, signs, normalization, units,
uncertainty, and limits visible. Validate returned files and claims before
acceptance. Apply accepted child returns once at a group boundary:

```bash
gpd --raw apply-return-updates RETURN_1.md RETURN_2.md
```

Root alone writes shared state and Git. For each plan, write SUMMARY.md with
method, result, evidence, limits, open questions, and changed files. Separate
derivations, numerical evidence, literature claims, and conjecture. Tests or
generated files alone do not establish verification.

## 4. Completion boundary

When all selected plans have accepted SUMMARY files, report results,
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
compact findings to SUMMARY or a required review report.

Regardless of choice, do not invoke `gpd:verify-work`, generate
VERIFICATION.md, mark the phase verified, or close/advance the phase. End with
the choices to run `gpd:verify-work ${PHASE}`, continue, or stop.

</process>

<success_criteria>Root owned state/Git, SUMMARY records evidence and limits, the
user chose any check, and no lifecycle transition was automatic.</success_criteria>
