<purpose>Check the literature review artifacts and present conclusions within
the reviewed scope.</purpose>

<process>

Run `gpd --raw init literature-review "$TOPIC" --stage completion` and apply the
returned `staged_loading.field_access_instruction`. Confirm that the review
Markdown, citation-source JSON, and citation audit exist, are
readable, refer to the same source set, and are current. Confirm that the review
states its question, scope, search basis, selected optional analyses,
limitations, and conclusions.

Report missing or unverifiable sources, unresolved disagreements, and excluded
scope directly. Do not mark the review complete merely because files exist. On
success, summarize the scientific conclusions, the strongest evidence, the
main uncertainty, and the paths to the three artifacts.

</process>

<success_criteria>The returned conclusions are supported by the inspected source
set and the review, sidecar, and audit are mutually consistent.</success_criteria>
