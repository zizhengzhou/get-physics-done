# Evidence Workflow

The evidence workflow is a thin, vendor-neutral wrapper around the local
`gpd evidence` CLI surface. It stores source records, screening decisions,
claim-to-source links, and a generated `GPD/evidence/evidence-pack.md`.

NotebookLM and other external tools are optional adapters. Discovery output is
not evidence by itself. Only a claim linked to a source with
`verification_status: ready` and a precise locator may enter the evidence pack.
Deleting an external NotebookLM source or notebook requires explicit user
confirmation.
