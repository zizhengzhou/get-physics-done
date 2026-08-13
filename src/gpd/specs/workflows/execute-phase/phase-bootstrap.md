<purpose>Execute approved plans flexibly; never plan, verify, or close.</purpose>

<authority>PLAN requirements bind; methods may adapt to evidence. Ask before
changing the research contract.</authority>

<process>

## 1. Resolve prerequisites

Run `gpd --raw init execute-phase "$PHASE" --stage phase_bootstrap`. Stop on
missing plans, invalid plan contracts, conflicts, or a non-authoritative project
contract. Read approved CONTEXT/PLAN and required prior results, conventions,
references, and tools. Route invalid planning to `gpd:plan-phase`; do not repair
it here.

Use `project_contract` only when `project_contract_gate.authoritative` is true;
otherwise stop before work and report why.

Knowledge documents are advisory. Ask before widening scope.

## 2. Choose execution strategy

The current thread owns scheduling and retains flexibility: execute ordered,
coupled, or small work directly; delegate bounded work when useful; run only
independent tasks concurrently; regroup when dependencies change. Do not impose
waves or invoke `gpd-planner`. Load only the selected role brief. Children get
bounded inputs, paths, outputs, and stop conditions, return compact `gpd_return`
records, and never write shared state, ROADMAP, or Git.

## 3. Execute and assess outputs

Keep consequential assumptions and conventions visible. Validate files and
claims, then apply accepted child returns once at a group boundary:

```bash
gpd --raw apply-return-updates RETURN_1.md RETURN_2.md
```

Root alone writes shared state and Git. Read
`{GPD_INSTALL_DIR}/templates/summary.md` immediately before each plan SUMMARY;
tests or generated files alone do not establish a scientific claim.

After the relevant plan summaries are accepted, create or update the phase-wide
`GPD/phases/XX-name/XX-NOTE.md`. Read
`{GPD_INSTALL_DIR}/templates/phase-note.md` immediately before writing. The NOTE
is a human-readable synthesis from phase evidence, not a state ledger,
concatenated summaries, or an administrative history.

## 4. Completion boundary

When SUMMARY files and the phase NOTE are current, report results, evidence,
limits, unfinished work, and useful independent checks. Ask:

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

<success_criteria>Root owns state/Git; SUMMARY records evidence; NOTE presents
the science; check choice and lifecycle transitions remain with the user.</success_criteria>
