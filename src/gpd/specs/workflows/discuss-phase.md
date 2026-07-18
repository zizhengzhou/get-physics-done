<purpose>
Turn an existing roadmap phase into user-approved research decisions without
prescribing the execution method too early. The output is one phase CONTEXT.md.
</purpose>

<scientific_contract>
Discussion must establish the research question, scope, assumptions,
conventions, target result, deliverables, decisive evidence, and pass/fail
criteria. Separate user decisions from agent discretion. Record uncertainty
and competing approaches instead of presenting a preference as established.
</scientific_contract>

<process>

## 1. Resolve the phase

Use `gpd --raw init phase-op "$PHASE"` and the roadmap to resolve the phase
number, name, directory, existing context, and commit policy. Stop on missing
or conflicting project state. Read existing project artifacts before asking
questions; never ask the user for a fact available in the repository.

`--compact` requests one compact category round. `--auto` permits the model to
preselect recommendations, but it does not waive user confirmation.

## 2. Identify decision categories

Derive phase-specific categories that can change the scientific result, such
as formalism, approximation regime, boundary or initial conditions,
observables, normalization, numerical precision, benchmark, uncertainty
treatment, or deliverable shape. Do not ask about file layout, APIs, agent
scheduling, or other implementation details unless the user made them a
research constraint.

Group questions into coherent rounds so the user is not flooded. Finish one
category or a tightly coupled group before opening the next. There is no hard
limit on question length, question count, follow-up depth, or number of
rounds; continue while unresolved choices materially affect the research
design. Stop asking when remaining choices are safely agent discretion.

## 3. Ask structured questions

Every decision question uses this exact interaction shape:

```text
Question N
Topic: [specific decision category]
Description & target: [what must be decided and how it affects the phase]
Options:
A. [choice and consequence]
B. [choice and consequence] (Recommended)
C. [choice and consequence]
Reason: [why the recommendation best serves the stated objective]
```

Use numbered questions and lettered options. Make options mutually exclusive
when the decision is single-choice; explicitly say "Select all that apply"
when combinations are valid. Include a recommendation and its scientific
reason, but accept free-form answers. Follow up adaptively when an answer
changes assumptions or exposes a new material ambiguity.

Across the rounds, cover:

- the literal research question and phase boundary;
- assumptions, conventions, regimes, and expected limiting behavior;
- target result and human-readable deliverables;
- decisive comparisons, fast falsifiers, and stop/rethink conditions;
- required prior results or references and forbidden false-progress proxies.

Route out-of-scope ideas to `Deferred Ideas`; do not silently widen the phase.

## 4. Confirm the decision record

Before writing, present a compact decision summary grouped as:

- Fixed by user
- Agent discretion
- Assumptions and conventions
- Deliverables and acceptance criteria
- Open questions and deferred ideas

Ask a final numbered question:

```text
Question N
Topic: Final phase-context approval
Description & target: Confirm that these decisions are the authority for planning.
Options:
A. Approve and write CONTEXT.md (Recommended)
B. Revise selected decisions
C. Continue discussion
Reason: Approval prevents downstream agents from reopening settled choices.
```

Do not write or commit until the user selects A. If B or C is selected, return
to the relevant category and ask as many rounds as the issue requires.

## 5. Write CONTEXT.md

Write `${phase_dir}/${padded_phase}-CONTEXT.md` in English unless the user
explicitly requested Chinese research artifacts. Keep internal IDs, keys,
enums, slugs, and filenames in English ASCII.

The artifact records decisions, not a transcript. It must include:

- Phase Boundary and Research Question
- Fixed Requirements
- Agent Discretion
- Assumptions, Conventions, and Regime
- Target Result and Deliverables
- Acceptance Criteria and Decisive Evidence
- Limiting Behaviors and Falsifiers
- Required Anchors / Prior Results
- Open Questions and Deferred Ideas

Preserve the user's wording for named observables, deliverables, references,
and stop conditions. Do not freeze a detailed execution sequence.

## 6. Validate and commit

Run the focused context/pre-commit validation available in the runtime. When
docs commits are enabled, commit only the approved context artifact:

```bash
gpd commit "docs(${padded_phase}): capture approved phase context" --files "${phase_dir}/${padded_phase}-CONTEXT.md"
```

If validation or commit fails, report the exact error and leave the approved
file visible; do not rewrite scientific decisions to make an engineering check
pass. End by offering `gpd:plan-phase ${PHASE}`.

</process>

<success_criteria>
- The user approved the final decision record.
- Research question, assumptions, conventions, target, deliverables, and pass
  criteria are explicit.
- Questions were grouped into manageable category rounds without an arbitrary
  round cap.
- CONTEXT.md contains decisions rather than dialogue or a rigid task script.
- The approved context was committed when project policy enables docs commits.
</success_criteria>
