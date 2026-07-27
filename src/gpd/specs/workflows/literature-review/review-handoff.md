<purpose>
Verify citations in the current thread and validate the review artifacts.
</purpose>

<process>

<step name="verify_citations">
**Phase 8: Citation Verification**

Verify every citation collected during the review in the current thread. Use the
project evidence records, authoritative metadata services, local source files,
and the external `nlm` bridge when NotebookLM analysis is useful. NotebookLM
answers are not evidence without a verified source and precise locator.

```bash
REVIEW_HANDOFF_INIT=$(load_literature_review_stage review_handoff "${topic:-$ARGUMENTS}")
if [ $? -ne 0 ]; then
  echo "ERROR: gpd initialization failed: $REVIEW_HANDOFF_INIT"
  exit 1
fi
```

Apply `REVIEW_HANDOFF_INIT.staged_loading.field_access_instruction` before reading `REVIEW_HANDOFF_INIT`.
Reference artifacts may be hydrated here, while active reference and protocol prose remain handle-first through `active_references`, `reference_artifact_files`, and `protocol_bundle_load_manifest`.

For every reference in the review body and Full Reference List:

1. Cross-check title, authors, year, venue, DOI/arXiv identifier, and publication status.
2. Confirm that the cited source supports the sentence or claim at the stated locator.
3. Record missing, inaccurate, duplicate, or unverifiable references.
4. Correct metadata only from authoritative source records.
5. Write `GPD/literature/{slug}-CITATION-AUDIT.md` and refresh
   `GPD/literature/{slug}-CITATION-SOURCES.json`.
6. Run `gpd --raw evidence check` when an evidence directory is present.

If citation verification cannot be completed, keep the review explicitly
incomplete and ask whether to retry, stop, or continue with named unverified
references.

**If the audit records issues:**

- Read the audit report
- Fix or remove hallucinated citations from the review document
- Update corrected metadata in the reference list
- Refresh `GPD/literature/{slug}-CITATION-SOURCES.json` so the sidecar stays aligned with the corrected review and reference keys.
- Re-run or refresh `GPD/literature/{slug}-CITATION-AUDIT.md` if citation fixes changed the review or sidecar.
- Note unresolvable citations in the return summary

Before continuing, read the completed audit and confirm that every cited key has
an authoritative source record or is explicitly marked unresolved.
  </step>

</process>
