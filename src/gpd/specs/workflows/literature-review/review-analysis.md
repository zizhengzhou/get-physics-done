<purpose>Select useful optional analyses, conduct the scoped literature review,
and produce source-verified conclusions.</purpose>

<process>

## 1. Select optional analyses

Run `gpd --raw init literature-review "$TOPIC" --stage review_analysis`, apply
the returned `staged_loading.field_access_instruction`, and read only the scoped
sources and handles returned for this stage. Then ask:

```text
Question 1
Topic: Additional literature analyses
Description & target: Select any analyses that would help answer or develop the research question.
Options (select all that apply):
A. Citation network and intellectual lineages
B. Active research groups and their current approaches
C. Complete recent-frontier survey
D. Evaluate a proposed research idea against prior work
E. Identify open questions and unresolved disagreements
F. Compare possible research routes, methods, and feasibility
G. No additional analysis; answer the confirmed review question only
Recommended: [letters chosen from the review purpose and depth]
Reason: [what each recommended option contributes to this specific research decision]
```

The user may request another well-defined analysis. Restate the selected set,
expected effort, and outputs, then ask for confirmation before broadening the
search. Do not run every option by default.

## 2. Discover and screen sources

Start from primary literature, authoritative reviews, monographs, verified
project sources, and cited predecessors. Use web search, arXiv tooling, and the
external `nlm` bridge when useful. Deep Research or NotebookLM may discover or
compare candidates, but their answers are not evidence.

For comprehensive reviews, record the search scope and screening decisions. For
quick and standard reviews, keep a compact source record sufficient to explain
selection and omissions. A source may support a conclusion only after its
identity and relevant content have been inspected. When `GPD/evidence/` exists,
use `gpd --raw evidence check` and the compact evidence pack; do not import full
NotebookLM history.

## 3. Analyze what the question requires

For the core review, identify only the foundations, methods, quantitative
results, assumptions, conventions, disagreements, and limitations needed to
answer the confirmed question. Compare like quantities only after reconciling
definitions, regimes, units, and normalizations. Distinguish established
results, numerical evidence, literature interpretations, and open conjectures.

Perform only the confirmed optional modules:

- **Citation network:** trace relevant influence, competing lineages, and
  reconciliation papers; do not substitute citation count for scientific value.
- **Active groups:** use recent, verifiable publications; avoid claims about
  unpublished activity or reputation.
- **Recent frontier:** state the searched date range and databases, and bound any
  claim of completeness to that scope.
- **Idea evaluation:** identify nearest prior work, genuine differences,
  assumptions, feasibility, decisive tests, and overlap; do not make a broad
  novelty claim from incomplete search.
- **Open questions:** separate explicitly stated open problems from gaps inferred
  by the reviewer, and explain why each remains unresolved.
- **Research routes:** compare scientific reach, assumptions, required inputs,
  technical difficulty, validation strategy, and likely failure modes without
  prescribing a single method when evidence does not decide.

## 4. Write and verify the review

The current thread may write directly or use one bounded
`gpd-literature-reviewer` when fresh context is useful. A child may write only:

- `GPD/literature/{slug}-REVIEW.md`
- `GPD/literature/{slug}-CITATION-SOURCES.json`
- `GPD/literature/{slug}-CITATION-AUDIT.md`

The review must state its question, scope, search basis, scientific synthesis,
selected optional analyses, limitations, and bounded conclusions. The citation
sidecar uses stable `reference_id` values and verified bibliographic metadata.

For every cited claim, check that the named source supports it at an inspected
location. Record inaccurate, duplicate, missing, or unverifiable citations in
the audit; correct or remove unsupported citations before completion. An
unavailable source or unresolved attribution remains explicit and prevents a
claim of complete verification.

</process>

<success_criteria>The review answers the confirmed question, contains only the
selected extensions, distinguishes evidence from interpretation, and has a
current source sidecar and citation audit.</success_criteria>
