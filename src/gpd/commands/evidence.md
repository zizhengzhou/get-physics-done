---
name: gpd:evidence
description: Maintain auditable source, screening, claim-link, and evidence-pack records, with optional NotebookLM CLI access
argument-hint: "[init|source|screen|link|pack|check|nlm ...]"
context_mode: project-required
allowed-tools:
  - shell
  - file_read
  - file_write
  - ask_user
help:
  group: Writing and publication
  order: 435
  compact_description: Maintain verified evidence records and an auditable evidence pack
  display_signature: gpd:evidence [operation]
  examples:
    - gpd:evidence init
    - gpd:evidence source add --locator https://arxiv.org/html/...
    - gpd:evidence pack
  notes:
    - 'NotebookLM is an optional external CLI adapter; its answers are not evidence until linked to a verified local source and locator.'
  root_detail_order: 245
---
<objective>
Maintain the project-local evidence layer under `GPD/evidence/`. Keep source
records, screening decisions, claim-to-source links, and the generated
`evidence-pack.md` vendor-neutral and reproducible.
</objective>

<process>
Use the local CLI for deterministic operations:

```bash
gpd --raw evidence init
gpd --raw evidence source list
gpd --raw evidence check
```

Record each candidate explicitly. Deep Research and NotebookLM are discovery
or analysis tools only. Do not bulk-import sources. A claim needs a source with
`verification_status=ready` and a precise locator before it can enter the pack.
Ask the user before deleting any NotebookLM source or notebook, and use
`gpd --raw evidence nlm source-delete ... --confirm` only after that approval.
Keep manuscript and phase artifacts read-only unless the user explicitly asks
for an edit.
</process>
