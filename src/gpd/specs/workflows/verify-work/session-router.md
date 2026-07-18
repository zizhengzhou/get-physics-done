<purpose>
Verify an executed phase with a user-confirmed, risk-matched set of checks and
write exactly one authoritative VERIFICATION.md.
</purpose>

<scientific_contract>
Verification is independent evidence, not a synonym for completed execution,
passing software tests, or generated files. Check claims against assumptions,
conventions, dimensions, limiting cases, uncertainty, decisive comparisons,
and reproducible artifacts as relevant to the selected scope.
</scientific_contract>

<process>

## 1. Resolve the phase and inventory risk

Resolve the explicit phase or ask the user to choose an executed phase. Use
`gpd --raw init verify-work "$PHASE" --stage session_router` plus the canonical
review/lifecycle preflight. Stop on missing phase artifacts, non-authoritative
project state, or a phase that has not been executed.

Read the phase CONTEXT, PLAN, SUMMARY, existing VERIFICATION if any, referenced
results/code, and active conventions. Build a compact risk inventory:

- claim type: conceptual, derivational, proof-bearing, numerical, empirical;
- sensitivity to signs, normalization, units, limits, convergence, or
  cross-phase conventions;
- evidence already present and evidence still absent;
- cost and expected information gain of each possible check.

Do not run checks yet.

Treat stable knowledge documents as advisory synthesis only. They may guide
check selection, but cannot override direct evidence, primary sources, active
conventions, or contract-critical benchmark/reference anchors. Missing anchor
evidence remains an explicit verification gap.

## 2. User selects verification scope

Present a multi-select question before any verification work:

```text
Question 1
Topic: Verification scope
Description & target: Select all independent checks to include in this phase verification.
Options (select all that apply):
A. Artifact and contract integrity
B. Physics consistency, dimensions, and limiting cases
C. Mathematics or proof audit
D. Numerical convergence, stability, and error control
E. Convention and cross-phase consistency
F. Regression or decisive baseline comparison
Recommended: [letters selected from the risk inventory; normally at least A and B]
Reason: [why each recommended check adds evidence for this phase]
```

Explicit command flags preselect matching options but never bypass
confirmation. `--all` recommends A-F. Accept a free-form addition when a
phase needs a specialized check, but map it to a concrete evidence target.

After the user responds, restate the exact selected set and ask:

```text
Question 2
Topic: Confirm verification run
Description & target: Confirm the checks, evidence targets, and expected cost before execution.
Options:
A. Confirm this selected set (Recommended)
B. Adjust the selection
C. Cancel verification without writing a report
Reason: Verification should not spend tokens or computation on checks the user did not authorize.
```

Do not execute or delegate checks until the user selects A. If B is selected,
return to Question 1; if C is selected, stop without state changes.

## 3. Run only the confirmed checks

The current thread may perform the work directly or dispatch one bounded
verifier/check role when independent context improves reliability. Do not load
all check roles. Do not use MCP as a required path; use local CLI,
`wolframscript`, project tests, or other explicit tools when they provide
reproducible evidence.

Apply these minimum standards to selected checks:

- **A:** required artifacts exist, references resolve, claim/result IDs align,
  and acceptance criteria have evidence rather than prose assertions.
- **B:** signs, dimensions, normalizations, regimes, limiting behavior, and
  physical interpretation are internally consistent.
- **C:** theorem statement, hypotheses, domains/quantifiers, intermediate
  derivation, and conclusion are independently audited; record the proof check
  as passed, failed, blocked, or not selected.
- **D:** resolution or tolerance hierarchy, convergence behavior, numerical
  error, stability, and reproducibility are demonstrated.
- **E:** notation, units, sign conventions, and reused results agree with the
  active project convention authority.
- **F:** the result is compared with the named baseline, previous phase, known
  limit, or experimental/theoretical reference using a decisive verdict.

Record failed and unavailable checks honestly. A missing tool or inconclusive
calculation is a verification gap, not a pass.

## 4. Write one authoritative report

Write or replace only
`GPD/phases/XX-name/XX-VERIFICATION.md`. Do not create competing verifier,
checker, gap-repair, or session reports by default. The report contains:

- verified research question and acceptance criteria;
- user-confirmed check scope;
- evidence and reproducible commands for each selected check;
- claim-by-claim verdicts;
- uncertainty, limitations, and untested areas;
- blocking and non-blocking gaps;
- final status: `passed`, `gaps_found`, `expert_needed`, or `human_needed`.

Use `passed` only when every required acceptance criterion has adequate
evidence and no selected decisive check remains unresolved. Engineering test
success and physics validation must be reported separately.

Run the report validator and commit the single report when project commit
policy enables it. If validation fails, fix factual/schema defects in the
report; do not change the scientific verdict to satisfy validation.

## 5. Route gaps without repairing them

When gaps exist, present them and offer numbered next actions: create a gap
plan, return to execution, request expert input, or stop. Do not invoke a
planner, checker repair loop, gap-repair stage, or execute workflow from inside
verification. Verification ends after the report and routing choice.

</process>

<success_criteria>
- The user selected and then confirmed the check set before work began.
- Only risk-matched confirmed checks ran.
- One VERIFICATION.md is the authoritative result.
- Evidence, uncertainty, unavailable checks, and scientific gaps are explicit.
- Verification did not auto-plan, auto-repair, auto-execute, or auto-close.
</success_criteria>
