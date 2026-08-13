<purpose>Confirm the scientific question and bounded purpose of a literature
review before loading broad source material.</purpose>

<process>

## 1. Resolve the topic and project context

Run `gpd --raw init literature-review "$ARGUMENTS" --stage review_bootstrap`.
Apply the returned `staged_loading.field_access_instruction`. In a project, use
the approved contract, conventions, evidence pack, prior results, and explicit
seed sources only to clarify the requested topic; never invent a topic from the
repository. Outside a project, require an explicit topic.

If `project_contract_gate.authoritative` is false, do not treat the contract as
approved scientific scope. Report its diagnostics and continue only when the
review question is independently explicit and does not depend on the blocked
contract.

## 2. Confirm review design

Discuss only decisions that materially change the review: precise question,
purpose, inclusion and exclusion boundaries, time range when relevant, depth,
and indispensable sources. Do not ask for facts available from the repository.
Group questions by subject and ask one to three at a time using the numbered GPD
question format with lettered options, a recommendation, and its reason.

Depth controls effort rather than required headings:

- `quick`: decisive sources and a bounded answer;
- `standard`: representative foundations, methods, results, disagreements, and
  limitations relevant to the question;
- `comprehensive`: systematic coverage and an explicit screening record.

Before continuing, summarize the agreed research question, purpose, scope,
depth, source classes, and output. Ask the user to confirm or revise them. Do not
load broad reference artifacts or begin discovery until confirmed.

</process>

<success_criteria>The review has a confirmed scientific question, purpose,
boundary, depth, and initial source basis without premature broad search.</success_criteria>
