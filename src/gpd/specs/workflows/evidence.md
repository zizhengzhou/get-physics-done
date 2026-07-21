# Evidence Workflow

The evidence workflow is a thin, vendor-neutral wrapper around the local
`gpd evidence` CLI surface. It stores source records, screening decisions,
claim-to-source links, and a generated `GPD/evidence/evidence-pack.md`.

NotebookLM is accessed only through the external `nlm-skill` and its
`notebooklm-mcp-cli`/`nlm` executable. GPD does not register an MCP server or
import notebook history. The `gpd evidence nlm ...` surface is a thin bridge
that returns the external command result without changing local evidence files.

Discovery output is not evidence by itself. Only a claim linked to a source
with `verification_status: ready`, `content_verified: true`, and a precise
locator may enter the evidence pack. Local evidence records use UTF-8 JSONL;
internal IDs, keys, and enum values remain ASCII. Deleting an external
NotebookLM source or notebook requires explicit user confirmation.
