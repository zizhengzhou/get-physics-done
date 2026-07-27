<purpose>Complete one bounded task through discussion, an in-chat mini-plan,
one SUMMARY, and an optional check. Promote proof-bearing, publication, or
work with multiple substantial outputs.</purpose>

<process>

## 1. Discuss and bootstrap

Read the minimum project context. Ask only material target, assumption, convention,
expected-output, or success questions, using numbered lettered options with a
recommendation and reason. Run:

```bash
gpd --raw init quick "$DESCRIPTION" --stage task_bootstrap
```

Require an initialized project and
`project_contract_gate.authoritative: true`. If the project is not initialized
or the contract gate is blocked, stop before writing and offer the relevant
project or contract repair action.

When a prerequisite is missing or the scope is excessive, offer promotion, a specialized workflow, or
cancellation; never silently promote.

A generic use of the word "claim" is not proof-bearing by itself. Require an
explicit theorem, lemma, proposition, proof obligation, or formal
hypothesis-to-conclusion structure before classifying the task as proof-bearing.

## 2. Approve an in-chat mini-plan

Present objective, assumptions/conventions, suggested method, output, and
success check. Do not invoke `gpd-planner` and do not write PLAN.md. Ask:

```text
Question 1
Topic: Quick-task execution
Description & target: Confirm the bounded mini-plan before work starts.
Options:
A. Execute this mini-plan (Recommended)
B. Adjust the task or method
C. Promote to a normal phase
Reason: Quick mode needs one visible target and success criterion.
```

Proceed only after A.

## 3. Execute and summarize

The current thread may use one bounded child only when it adds useful separation. A child
writes its assigned output, returns a compact `gpd_return`, and never writes shared
state, ROADMAP, or Git. Keep relevant assumptions, signs, units, uncertainty,
limits, and evidence type visible.

Write one `${quick_dir}/${task_id}-SUMMARY.md` with objective, method, result,
evidence, limitations, files, and open questions. Use English unless Chinese
research output was requested. Do not generate a standalone PLAN.md.

## 4. Offer a check

After presenting the result, ask:

```text
Question 2
Topic: Optional quick-task check
Description & target: Decide whether the result needs an independent check.
Options:
A. Run the recommended targeted check
B. Choose a proof, math, numerical, physics, convention, or regression check
C. Skip the independent check (Recommended for routine low-risk tasks)
Reason: A check should add evidence without turning quick into full verification.
```

Confirm any selected check set before running it. Append findings to SUMMARY or
a required review report. Do not invoke full phase verification or complete a phase.

## 5. Finish

Validate SUMMARY. Apply any child return updates once with
`gpd --raw apply-return-updates RETURN.md` and let root commit when policy
allows; never commit a no-op. Report the check choice and offer stop, revision,
or promotion.

</process>

<success_criteria>The user approved the mini-plan, received one SUMMARY, chose
the optional check, and shared state/Git remained root-owned.</success_criteria>
