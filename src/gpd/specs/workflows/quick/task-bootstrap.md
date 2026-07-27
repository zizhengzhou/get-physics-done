<purpose>Complete one bounded task through a brief discussion, in-chat
mini-plan, one SUMMARY, and an optional check. Promote proof, publication, or
multi-output work.</purpose>

<process>

## 1. Discuss and bootstrap

Read the minimum context. Ask only questions that affect the target,
assumptions, conventions, output, or success criterion. Use numbered lettered
options with a recommendation and reason. Run:

```bash
gpd --raw init quick "$DESCRIPTION" --stage task_bootstrap
```

Require an initialized project and `project_contract_gate.authoritative: true`.
Otherwise stop before writing and offer project or contract repair.

If prerequisites are missing or scope is excessive, offer promotion, a
specialized workflow, or cancellation; never promote silently.

Treat work as proof-bearing only for a theorem, lemma, proposition, proof
obligation, or formal hypothesis-to-conclusion form.

## 2. Approve an in-chat mini-plan

Present objective, assumptions/conventions, method, output, and success check.
Do not invoke `gpd-planner` or write PLAN.md. Ask:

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

The current thread may use one bounded child when separate context helps. The
child writes only its assigned output, returns compact `gpd_return`, and never
writes shared state, ROADMAP, or Git. Keep assumptions, signs, units,
uncertainty, limits, and evidence type visible.

Write one `${quick_dir}/${task_id}-SUMMARY.md` with objective, method, result,
evidence, limits, files, and open questions. Use English unless Chinese output
was requested. Do not generate PLAN.md.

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

Confirm selected checks before running them. Append findings to SUMMARY or a
required review report. Do not run full phase verification or complete a phase.

## 5. Finish

Validate SUMMARY. Root applies any child return once with
`gpd --raw apply-return-updates RETURN.md` and commits only real changes. Report
the check choice and offer stop, revision, or promotion.

</process>

<success_criteria>Approved mini-plan, one SUMMARY, explicit check choice, and
root-owned shared state/Git.</success_criteria>
