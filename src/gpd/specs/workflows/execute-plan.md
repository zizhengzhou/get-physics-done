<purpose>Execute one approved PLAN or bounded plan segment and return its
scientific results to the root-owned phase workflow.</purpose>

<authority>The PLAN's fixed requirements bind execution. Suggested methods may
adapt to evidence, but a change to the research question, assumptions,
conventions, required outputs, or acceptance criteria requires a checkpoint for
the root and user.</authority>

<process>

## 1. Read the bounded task

Read the assigned PLAN, approved CONTEXT, required prior results, active
conventions, and only the references needed for this task. Honor the invoking
spawn contract and allowed paths. Do not rediscover phase routing or select
other plans.

For a contract-backed PLAN, keep its stable IDs and required comparisons
visible. Run `gpd --raw validate plan-preflight "${PLAN_PATH}"` before substantive
work when tool requirements are declared. A missing required tool, source, or
prior result is a checkpoint, not permission to substitute an unapproved method
or unsupported value.

## 2. Perform the research

Choose the least costly scientifically sound method within the approved scope.
Record assumptions, definitions, signs, normalizations, units, approximation
regimes, uncertainty, and reproducibility information wherever they affect the
result.

Use checks appropriate to the work:

- analytical work: intermediate derivation, dimensions, symmetries, relevant
  limits, and comparison with a known result when available;
- numerical work: convergence, stability, error estimate, seeds and versions,
  and an analytical or published benchmark when available;
- proof work: hypotheses, domains and quantifiers, intermediate implications,
  conclusion clauses, and a simple or adversarial test;
- literature-dependent work: inspected primary source and precise locator.

Do not widen scope, conceal failed calculations, replace missing evidence with
plausible prose, or treat implementation tests as physical verification. If a
result changes the scientific interpretation or invalidates a fixed premise,
stop and return a compact checkpoint with the evidence and available choices.

## 3. Write authorized outputs

Write only the assigned research artifacts. If the task owns a plan SUMMARY,
read `{GPD_INSTALL_DIR}/templates/summary.md` immediately before writing it. If
the PLAN has a `contract:` block, also read
`{GPD_INSTALL_DIR}/templates/contract-results-schema.md` and validate the result
with `gpd validate summary-contract "${SUMMARY_FILE}"`.

The root, not this child workflow, owns the phase NOTE, `STATE.md`, `state.json`,
`ROADMAP.md`, Git, phase transitions, post-execution check selection, and formal
verification.

## 4. Return to the root

Return one compact `gpd_return` containing status, files written, principal
results, evidence, limitations, unresolved issues, and proposed shared-state
updates. Do not repeat file bodies or full logs. Use `completed` only when the
assigned outputs exist and the PLAN's acceptance evidence has been addressed;
otherwise use `checkpoint`, `blocked`, or `failed` with a concrete reason.

</process>

<success_criteria>The bounded task has traceable scientific results, authorized
artifacts, explicit limitations, and a compact return without shared-state, Git,
verification, or phase-transition side effects.</success_criteria>
