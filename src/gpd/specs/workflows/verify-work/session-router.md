<purpose>Use a user-confirmed, risk-matched check set to verify one executed
phase and write one authoritative VERIFICATION.md.</purpose>

<scientific_contract>Verification is independent evidence, not execution
completion, passing tests, or generated files.</scientific_contract>

<process>

## 1. Resolve and inventory risk

Run `gpd --raw init verify-work "$PHASE" --stage session_router`, or ask the
user to choose an executed phase. Stop on missing research files,
non-authoritative state, or an unexecuted phase. Read CONTEXT, PLAN, SUMMARY,
existing VERIFICATION, results/code, and conventions. Inventory claim type,
sign/unit/limit/convergence risks, evidence gaps, cost, and information gain.
Do not run checks yet.

Use the approved `project_contract` only when
`project_contract_gate.authoritative` is true. Otherwise stop before selecting
or running checks and report the contract load and validation findings.

Knowledge synthesis cannot override direct evidence or primary sources;
missing contract-critical anchors are gaps.

## 2. User selects verification scope

```text
Question 1
Topic: Verification scope
Description & target: Select checks that add evidence here.
Options (select all that apply):
A. Research-file and specification integrity
B. Physics consistency, dimensions, and limiting cases
C. Mathematics or proof audit
D. Numerical convergence, stability, and error control
E. Convention and cross-phase consistency
F. Regression or decisive baseline comparison
Recommended: [letters selected from the risk inventory; normally at least A and B]
Reason: [why each recommendation addresses a concrete risk]
```

Explicit command flags preselect matching options but never bypass
confirmation. Restate the concrete evidence targets and ask:

```text
Question 2
Topic: Confirm verification run
Description & target: Confirm checks, evidence targets, and cost.
Options:
A. Confirm this selected set (Recommended)
B. Adjust the selection
C. Cancel without writing a report
Reason: Do not spend computation or tokens on unauthorized checks.
```

Do not execute or delegate checks until the user selects A.

## 3. Run only the confirmed checks

Work directly or dispatch one bounded verifier when independence helps. Use
local CLI, tests, `wolframscript`, or explicit tools; MCP is never required.
Apply only selected standards:

- **A:** research files, references, IDs, acceptance evidence.
- **B:** signs, dimensions, normalizations, regimes, limits, interpretation.
- **C:** theorem statement, hypotheses, domains/quantifiers, derivation, conclusion.
- **D:** convergence behavior, numerical error, stability, reproducibility.
- **E:** notation, units, sign conventions, cross-phase consistency.
- **F:** result compared with the named baseline, limit, phase, or reference.

Record each proof check as passed, failed, blocked, or not selected. A missing
tool or inconclusive calculation is a verification gap, not a pass. Engineering
test success and physics validation must be reported separately.

## 4. Write one report

Write or replace only `GPD/phases/XX-name/XX-VERIFICATION.md`. Do not create
competing verifier, checker-repair, or session reports. Include criteria,
confirmed scope, reproducible evidence/commands, claim-by-claim verdicts,
uncertainty, untested areas, and blocking and non-blocking gaps. Use final status: `passed`, `gaps_found`, `expert_needed`, or `human_needed`. Use `passed`
only when every required acceptance criterion has evidence and no selected
decisive check is unresolved. Run the report validator and commit the single
report when policy allows.

## 5. Choose the next action for gaps

When gaps exist, offer numbered next actions: create a gap plan, return to
execution, request expert input, or stop. Do not invoke a planner, checker repair
loop, gap-repair stage, execute workflow, or phase completion. Verification
ends after the report and the user's choice of next action.

</process>

<success_criteria>Only confirmed checks ran; report records evidence and
gaps; no automatic repair or transition occurred.</success_criteria>
