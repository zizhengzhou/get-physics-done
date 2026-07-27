---
name: gpd:evidence
description: Maintain auditable source, screening, claim-link, and evidence-pack records, with an optional nlm CLI bridge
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
    - 'NotebookLM is an external nlm-skill/notebooklm-mcp-cli bridge; answers are not evidence until linked to a verified local source and locator.'
  root_detail_order: 245
---
<objective>
Maintain the project-local evidence layer under `GPD/evidence/`. Keep source
records, screening decisions, claim-to-source links, and the generated
`evidence-pack.md` vendor-neutral and reproducible.
</objective>

<process>
@{GPD_INSTALL_DIR}/workflows/evidence.md

Use the local CLI for deterministic operations:

```bash
gpd --raw evidence init
gpd --raw evidence source list
gpd --raw evidence check
```

Record each candidate explicitly. Deep Research and NotebookLM are discovery
or analysis tools only. Do not bulk-import sources. A claim needs a source with
`verification_status=ready` and a precise locator before it can enter the pack.

GPD does not implement or register a NotebookLM MCP server. When the
`nlm-skill` is available, the current thread may use it to invoke the external
`nlm` executable from `notebooklm-mcp-cli`. The `gpd evidence nlm ...` commands
are a thin subprocess bridge for scripted calls; they do not import NotebookLM
history or write local evidence records automatically.

Local evidence format:

- `GPD/evidence/sources.jsonl`: one source record per line; ASCII `source_id`
  and enum fields, UTF-8 title/locator/notes, optional NotebookLM IDs.
- `GPD/evidence/screening.jsonl`: one screening decision per source with a
  status and reason.
- `GPD/evidence/links.jsonl`: claim text, source ID, precise locator, support,
  and confidence.
- `GPD/evidence/evidence-pack.md`: generated compact pack containing only
  links to sources marked `ready` and content-verified.
- `GPD/evidence/graph.json` and `manifest.json`: generated graph and schema
  metadata; do not edit them as primary evidence.

Ask the user before deleting any NotebookLM source or notebook, and use
`gpd --raw evidence nlm source-delete ... --confirm` only after that approval.
Keep manuscript and phase artifacts read-only unless the user explicitly asks
for an edit.
</process>
