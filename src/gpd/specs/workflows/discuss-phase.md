<purpose>Turn a roadmap phase into user-approved research decisions without
prescribing its execution method. Output one phase CONTEXT.md.</purpose>

<scientific_contract>Establish the research question, scope, assumptions,
conventions, target, expected research outputs, decisive evidence, and pass criteria.
Separate user decisions from model discretion and unproven preferences.</scientific_contract>

<process>

## 1. Resolve and inspect

Run `gpd --raw init phase-op "$PHASE"`; use its canonical phase path and commit
policy. A roadmap-only phase is valid. Stop on missing or conflicting state.
Read existing project authority and relevant results before asking questions;
never ask for a repository fact you can inspect. Existing CONTEXT requires an
explicit review, amend, replace, or cancel choice.

`--compact` changes presentation density only. `--auto` may recommend defaults
but never waives user confirmation.

## 2. Classify decisions

Identify only choices that can change the science: question and scope;
assumptions/regime; notation and normalization; target/expected outputs;
**Required Anchors / Prior Results**; decisive comparisons, fast falsifiers,
stop/rethink conditions, forbidden false-progress proxies; uncertainty and
pass criteria. Skip decisions fixed by authority and operational trivia.

Group questions into coherent rounds so the user is not flooded. Finish one
category or coupled group before the next. There is no hard limit on question
length, count, follow-up depth, or rounds; stop when remaining choices are safe
model discretion.

## 3. Ask by topic

Ask 1-3 related questions per round. Every question uses:

```text
Question N
Topic: [specific decision]
Description & target: [issue, scientific consequence, and decision produced]
Options:
A. [choice and consequence]
B. [choice and consequence] (Recommended)
C. [choice and consequence]
Reason: [evidence and tradeoff behind the recommendation]
```

Keep numbering across rounds. Use mutually exclusive choices or explicitly
say "Select all that apply". Accept letters or free text, follow material
dependencies, and defer scope expansion. Continue until the question,
assumptions, conventions, target, expected outputs, evidence, exclusions, and pass
criteria are clear enough to plan.

## 4. Confirm, write, commit

Summarize fixed decisions, model discretion, assumptions/conventions,
expected outputs/evidence, and open/deferred issues. Ask:

```text
Question N
Topic: Final phase-context approval
Description & target: Confirm these decisions as planning authority.
Options:
A. Approve, write CONTEXT.md, and commit (Recommended)
B. Revise selected decisions
C. Continue discussion
Reason: Planning requires a user-approved research specification.
```

Do not write or commit until the user selects A. Then late-read the context
template, write canonical `${phase_dir}/${padded_phase}-CONTEXT.md`, and run
focused validation. The artifact records decisions and rationale, not the
transcript or a rigid task sequence. Research artifacts are English unless the
user explicitly requests Chinese; internal identifiers and filenames remain
English ASCII.

When docs commits are enabled, run:

```bash
gpd commit "docs(${padded_phase}): capture approved phase context" --files "${phase_dir}/${padded_phase}-CONTEXT.md"
```

Report validation or commit errors without changing scientific decisions to
satisfy engineering checks. End with `gpd:plan-phase ${PHASE}`.

</process>

<success_criteria>The required numbered interaction was adaptive and
manageable; the approved CONTEXT distinguishes fixed decisions from discretion
and makes the scientific target and pass criteria explicit.</success_criteria>
