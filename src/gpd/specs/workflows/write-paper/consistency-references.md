<purpose>
Own internal consistency, notation/cross-reference checks, placeholder gates,
bibliography verification, bibliography audit refresh, and reproducibility
manifest generation.
</purpose>

<stage_boundary>
This stage performs the bibliography audit in the current thread. It does not
run the embedded peer-review panel or referee adjudication.
</stage_boundary>

<init>
Load the staged consistency/reference payload before notation checks,
bibliography verification, or reproducibility manifest work:

```bash
if [ -n "${ARGUMENTS:-}" ]; then CONSISTENCY_INIT=$(gpd --raw init write-paper --stage consistency_and_references -- "$ARGUMENTS"); else CONSISTENCY_INIT=$(gpd --raw init write-paper --stage consistency_and_references); fi
if [ $? -ne 0 ]; then echo "ERROR: write-paper consistency/reference init failed: $CONSISTENCY_INIT"; fi
INIT="$CONSISTENCY_INIT"
```

Apply `CONSISTENCY_INIT.staged_loading.field_access_instruction` before reading `CONSISTENCY_INIT`.

```bash
WRITE_PAPER_ARGUMENTS=$(echo "$INIT" | gpd json get .write_paper_argument_input --default "")
PAPER_DIR=$(echo "$INIT" | gpd json get .publication_bootstrap_root --default "")
PAPER_DIR="${PAPER_DIR:-$(echo "$INIT" | gpd json get .manuscript_root --default "")}"
MANUSCRIPT_ENTRYPOINT=$(echo "$INIT" | gpd json get .manuscript_entrypoint --default "")
MANUSCRIPT_BASENAME="${MANUSCRIPT_ENTRYPOINT##*/}"
AUTONOMY=$(echo "$INIT" | gpd json get .autonomy --default balanced)
RESEARCH_MODE=$(echo "$INIT" | gpd json get .research_mode --default balanced)
```

This stage receives manuscript paths, citation-source context, reference artifact
handles, protocol load manifests, and manuscript reference/proof status. It does
not receive selected reference bodies, planning document bodies, or rendered
protocol/reference context. Read a specific citation-source, bibliography,
reference, planning, or bundle file only when a consistency finding depends on
its body.
</init>

<consistency_check>
Canonical schema for `${PAPER_DIR}/BIBLIOGRAPHY-AUDIT.json`:
`{GPD_INSTALL_DIR}/templates/paper/bibliography-audit-schema.md`.

After manuscript, bibliography, citation-command, or citation-source writes,
treat the old bibliography audit as stale until `gpd paper-build`
refreshes/proves `${PAPER_DIR}/BIBLIOGRAPHY-AUDIT.json` current. Do not enter
strict review or report `citation_state: verified` on a pre-edit audit.

Run these checks:

- notation audit: one symbol table, one definition per symbol, one symbol per
  quantity, consistent index conventions
- cross-reference audit: every `\ref{}` and `\cite{}` resolves, every referenced
  equation/figure exists, section ordering is current
- physics consistency: Abstract/Results/Conclusions agree on values, assumptions,
  approximations, units, and scope
- narrative flow: introduction poses the question, results answer it, discussion
  interprets it, conclusions introduce no new results
</consistency_check>

<placeholder_gate>
Scan all manuscript `.tex` files for `RESULT PENDING` markers and placeholder
value tokens before reference verification.

If `PENDING_COUNT > 0`:

```text
ERROR: ${PENDING_COUNT} unresolved RESULT PENDING marker(s) found.
A paper with placeholder values is not submission-ready.

HALTING -- do NOT proceed to verify_references until all markers are resolved.
```

Do not proceed to `verify_references` until all placeholders are resolved.
</placeholder_gate>

<notation_audit>
If `GPD/NOTATION_GLOSSARY.md` exists, cross-reference extracted manuscript
symbols against it. If it does not exist, skip glossary cross-reference and state
that the consistency checks compared the paper against itself.
</notation_audit>

<verify_references>
Audit references in the current thread using the active bibliography, all cited
manuscript files, `GPD/literature/*-CITATION-SOURCES.json`, local evidence packs,
and authoritative metadata sources. The optional `nlm` bridge may assist source
analysis, but its answers require a verified local source and locator.

1. Verify every bibliography entry against authoritative metadata.
2. Check that every `\cite{}` key resolves and detect orphaned entries.
3. Identify named results, theorems, or methods that require citations.
4. Check target-journal BibTeX requirements and published versions of preprints.
5. Preserve the citation-source sidecars that seeded the bibliography.
6. Write `${PAPER_DIR}/CITATION-AUDIT.md` and update
   `GPD/references-status.json` directly.
7. Run `gpd paper-build` and require a current
   `${PAPER_DIR}/BIBLIOGRAPHY-AUDIT.json` before strict review.

Do not report `citation_state: verified` while the audit contains unresolved
items. Older audit files are recovery evidence only.

Run strict reproducibility-manifest validation before strict review. If validation fails, do not enter review until the manifest is repaired.

If bibliography or citation set changes were made, rerun `gpd paper-build` so
`${PAPER_DIR}/BIBLIOGRAPHY-AUDIT.json` and the derived reference bridge are
regenerated before strict review. Confirm `${PAPER_DIR}/BIBLIOGRAPHY-AUDIT.json`
exists after the refresh before proceeding to reproducibility or strict review.
Prefer the `reference_id -> bibtex_key` bridge emitted by `gpd paper-build` over
reconstructing manuscript keys from prose or source order.
</verify_references>

<reproducibility_manifest>
Before strict review, create or refresh the reproducibility manifest the
publication review contract expects.

Canonical schema for `${PAPER_DIR}/reproducibility-manifest.json`:
`{GPD_INSTALL_DIR}/templates/paper/reproducibility-manifest.md`.

Minimum required inputs:

- `${PAPER_DIR}/ARTIFACT-MANIFEST.json`
- `${PAPER_DIR}/BIBLIOGRAPHY-AUDIT.json` produced by the latest
  `gpd paper-build`
- `${PAPER_DIR}/FIGURE_TRACKER.md`
- contract-backed summary-artifact / `VERIFICATION.md` evidence for decisive
  claims, figures, and comparisons

Validate `${PAPER_DIR}/reproducibility-manifest.json` before entering strict
review. Stop on a missing or non-review-ready manifest.
</reproducibility_manifest>

<handoff>
When notation, placeholder, reference, bibliography-audit, and reproducibility
gates pass, reload:

```bash
if [ -n "$WRITE_PAPER_ARGUMENTS" ]; then PUBLICATION_REVIEW_INIT=$(gpd --raw init write-paper --stage publication_review -- "$WRITE_PAPER_ARGUMENTS"); else PUBLICATION_REVIEW_INIT=$(gpd --raw init write-paper --stage publication_review); fi
```
</handoff>
