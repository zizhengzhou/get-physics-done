<purpose>
Complete one small, bounded research task with a brief discussion, an in-chat
mini-plan, execution, a SUMMARY, and an optional independent check. Quick mode
does not invoke a planner or create PLAN.md by default.
</purpose>

<boundary>
Quick is for a task that can be understood and completed as one coherent unit.
Proof-bearing claims, publication-grade work, referee response, multi-phase
scope, or work requiring several dependent deliverables must be promoted to a
normal phase or a specialized workflow.
</boundary>

<process>

## 1. Brief discussion

Use the user's request as the task description. Read the minimum project
context needed to avoid asking questions answered by the repository. Ask only
questions that materially change the target, assumptions, convention,
deliverable, or success criterion. Use numbered questions, lettered options,
a recommendation, and a reason. Keep the discussion proportional to a quick
task; promote rather than stretching quick into a hidden phase.

## 2. Bootstrap and route

Run `gpd --raw init quick "$DESCRIPTION" --stage task_bootstrap`. Stop if the
project is not initialized or the contract gate is blocked. Inherit only
authoritative project assumptions and anchors. If the task crosses the quick
boundary, ask the user to choose a normal phase, a derivation workflow, formal
verification, or cancellation. Do not silently promote it.

## 3. Present an in-chat mini-plan

Do not invoke `gpd-planner` and do not write PLAN.md. Present a short mini-plan
containing:

- literal objective;
- assumptions/conventions;
- intended method as a suggestion, not a locked script;
- expected output and success check;
- reason the task fits quick mode.

Ask:

```text
Question 1
Topic: Quick-task execution
Description & target: Confirm the bounded mini-plan before work starts.
Options:
A. Execute this mini-plan (Recommended)
B. Adjust the task or method
C. Promote the work to a normal phase
Reason: Quick should remain one coherent task with a visible success criterion.
```

Proceed only after A. Resolve the task directory from init and create it when
needed.

## 4. Execute

The current thread normally executes the task directly. It may use one bounded
child only when separate context or an independent computation is genuinely
useful. A child writes only its assigned artifact and returns a compact
`gpd_return`; it never writes shared state, ROADMAP, or Git.

Run the implementation checks needed to support the result. Keep definitions,
assumptions, signs, normalization, units, uncertainty, and limiting behavior
visible as relevant. Distinguish derived results from numerical evidence,
literature claims, and conjecture.

Write one `${quick_dir}/${task_id}-SUMMARY.md` in English unless the user
explicitly requested Chinese research artifacts. Do not generate a standalone
PLAN.md. The SUMMARY records objective, method actually used, result, evidence,
limitations, files changed, and unresolved questions.

## 5. Offer an independent check

After presenting the result, ask:

```text
Question 2
Topic: Optional quick-task check
Description & target: Decide whether the completed result needs an independent check.
Options:
A. Run the recommended targeted check
B. Choose a specific proof, math, numerical, physics, convention, or regression check
C. Skip the independent check (Recommended for routine low-risk tasks)
Reason: A separate check should add evidence, not turn quick mode into the full verification workflow.
```

Confirm any selected check set before running it. Append compact findings to
the SUMMARY or a specifically required audit artifact. Do not invoke full
phase verification or close a phase.

## 6. Commit and finish

Apply any child return updates once with
`gpd --raw apply-return-updates RETURN.md`, validate the SUMMARY, and let root
commit the coherent task artifacts when policy enables commits. Do not commit
empty/no-op state changes. Report whether a check ran and offer the next action:
stop, revise the result, or promote follow-up work.

</process>

<success_criteria>
- The user approved an in-chat mini-plan.
- No planner ran and no default PLAN.md was created.
- One bounded result and SUMMARY were produced with evidence and limitations.
- The user was asked whether to run an independent check.
- Shared state and Git remained root-owned.
</success_criteria>
