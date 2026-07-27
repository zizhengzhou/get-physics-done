---
name: gpd:peer-review
description: Conduct a staged six-pass peer review of a manuscript and supporting research artifacts from the current GPD project or an explicit external artifact
argument-hint: "[paper directory or manuscript/artifact path]"
context_mode: project-aware
requires:
  files: ["paper/*.tex", "paper/*.md", "manuscript/*.tex", "manuscript/*.md", "draft/*.tex", "draft/*.md"]
command-policy:
  schema_version: 1
  subject_policy:
    subject_kind: publication
    resolution_mode: explicit_or_project_manuscript
    explicit_input_kinds:
      - manuscript_root
      - manuscript_path
      - publication_artifact_path
    allow_external_subjects: true
    allow_interactive_without_subject: true
    supported_roots:
      - paper
      - manuscript
      - draft
    allowed_suffixes:
      - .tex
      - .md
      - .txt
      - .pdf
      - .docx
      - .csv
      - .tsv
      - .xlsx
      - .xlsm
    bootstrap_allowed: false
  output_policy:
    output_mode: managed
    managed_root_kind: gpd_managed_durable
    default_output_subtree: GPD
review-contract:
  review_mode: publication
  schema_version: 1
  required_outputs:
    - "${REVIEW_ROOT}/CLAIMS{round_suffix}.json"
    - "${REVIEW_ROOT}/STAGE-reader{round_suffix}.json"
    - "${REVIEW_ROOT}/STAGE-literature{round_suffix}.json"
    - "${REVIEW_ROOT}/STAGE-math{round_suffix}.json"
    - "${REVIEW_ROOT}/STAGE-physics{round_suffix}.json"
    - "${REVIEW_ROOT}/STAGE-interestingness{round_suffix}.json"
    - "${REVIEW_ROOT}/REVIEW-LEDGER{round_suffix}.json"
    - "${REVIEW_ROOT}/REFEREE-DECISION{round_suffix}.json"
    - "${PUBLICATION_ROOT}/REFEREE-REPORT{round_suffix}.md"
    - "${PUBLICATION_ROOT}/REFEREE-REPORT{round_suffix}.tex"
  required_evidence:
    - "existing manuscript or explicit external artifact target"
  blocking_conditions:
    - "missing manuscript or explicit external artifact target"
    - "degraded review integrity"
    - "unsupported physical significance claims"
    - "collapsed novelty or venue fit"
  preflight_checks:
    - "command_context"
    - "manuscript"
    - "manuscript_proof_review"
  stage_artifacts:
    - "${REVIEW_ROOT}/CLAIMS{round_suffix}.json"
    - "${REVIEW_ROOT}/STAGE-reader{round_suffix}.json"
    - "${REVIEW_ROOT}/STAGE-literature{round_suffix}.json"
    - "${REVIEW_ROOT}/STAGE-math{round_suffix}.json"
    - "${REVIEW_ROOT}/STAGE-physics{round_suffix}.json"
    - "${REVIEW_ROOT}/STAGE-interestingness{round_suffix}.json"
    - "${REVIEW_ROOT}/REVIEW-LEDGER{round_suffix}.json"
    - "${REVIEW_ROOT}/REFEREE-DECISION{round_suffix}.json"
  conditional_requirements:
    - when: project-backed manuscript review
      required_evidence:
        - "phase summaries or milestone digest"
        - "verification reports"
        - "manuscript-root bibliography audit"
        - "manuscript-root artifact manifest"
        - "manuscript-root reproducibility manifest"
        - "manuscript-root publication artifacts"
      blocking_conditions:
        - "missing project state"
        - "missing roadmap"
        - "missing conventions"
        - "no research artifacts"
      preflight_checks:
        - "project_state"
        - "roadmap"
        - "conventions"
        - "research_artifacts"
        - "verification_reports"
        - "artifact_manifest"
        - "bibliography_audit"
        - "bibliography_audit_clean"
        - "reproducibility_manifest"
        - "reproducibility_ready"
      blocking_preflight_checks:
        - "project_state"
        - "roadmap"
        - "conventions"
        - "research_artifacts"
        - "verification_reports"
        - "artifact_manifest"
        - "bibliography_audit"
        - "bibliography_audit_clean"
        - "reproducibility_manifest"
        - "reproducibility_ready"
    - when: theorem-bearing claims are present
      required_outputs:
        - "${REVIEW_ROOT}/PROOF-REDTEAM{round_suffix}.md"
      stage_artifacts:
        - "${REVIEW_ROOT}/PROOF-REDTEAM{round_suffix}.md"
  scope_variants:
    - scope: explicit_artifact
      activation: explicit external artifact subject was supplied
      relaxed_preflight_checks:
        - "project_state"
        - "roadmap"
        - "conventions"
        - "research_artifacts"
        - "verification_reports"
        - "manuscript_proof_review"
      optional_preflight_checks:
        - "artifact_manifest"
        - "bibliography_audit"
        - "bibliography_audit_clean"
        - "reproducibility_manifest"
        - "reproducibility_ready"
allowed-tools:
  - file_read
  - file_write
  - shell
  - find_files
  - search_files
  - task
  - ask_user
  - web_search
help:
  group: Writing and publication
  order: 460
  compact_description: Run the staged review workflow on the current project manuscript or one explicit artifact
  display_signature: gpd:peer-review [paper directory | manuscript path | explicit artifact path]
  detail_signature: gpd:peer-review [paper directory | manuscript path | explicit artifact path]
  examples:
    - gpd:peer-review draft.docx
    - gpd:peer-review data/observables.csv
  notes:
    - Explicit artifact intake follows command-policy supported suffixes for publication-artifact paths.
    - Use `gpd validate artifact-text <path> --output <txt-path>` when explicit artifact text extraction is needed.
    - Project-backed mode uses the resolved manuscript entrypoint before staged review.
  root_detail_order: 270
---


<objective>
Review a project manuscript or explicit external artifact skeptically, using
available supporting research.

Use the selected publication/review roots; never send managed-subject review
artifacts to global `GPD/review`. Stage 1 maps claims; Stages 2-3 check prior
work and mathematics; theorem claims add `gpd-check-proof`; Stages 4-5 assess
physics and significance; Stage 6 adjudicates.

**Why subagent:** Staged manuscript review burns context fast. Fresh context keeps the orchestrator lean.
</objective>

<execution_context>
@{GPD_INSTALL_DIR}/workflows/peer-review/bootstrap.md
</execution_context>

<context>
Review target: $ARGUMENTS. If absent, ask whether to review an explicit artifact
or the active project manuscript. External intake requires one path and never
widens to wildcard discovery.

Project-backed review requires its listed project and publication evidence.
External review requires only the resolved target; nearby publication files are
optional evidence. Keep each round under the preflight-selected subject root.

The default in-project manuscript family is limited to `paper/`, `manuscript/`, and `draft/`.
Centralized preflight may also hand you a resolved project-managed manuscript lane at `GPD/publication/{subject_slug}/manuscript`. Treat that as the active current-project manuscript subject, but write staged review outputs to the selected review root `GPD/publication/{subject_slug}/review`, not beside the manuscript and not under the default global `GPD/review` path.
Let centralized preflight resolve the active manuscript entrypoint from the explicit argument, otherwise from `ARTIFACT-MANIFEST.json`, then `PAPER-CONFIG.json`, then canonical current manuscript entrypoint rules. External artifact intake may target `.tex`, `.md`, `.txt`, `.pdf`, `.docx`, `.csv`, `.tsv`, `.xlsx`, or `.xlsm`. Keep in-project manuscript-root discovery on the manifest/config-resolved `.tex` / `.md` path. Do not use ad hoc wildcard discovery.
If no explicit target is supplied, the workflow may either use the current GPD project manuscript when available or ask the user to point at a specific artifact path.

</context>

<process>
When `GPD/evidence/evidence-pack.md` exists, use it as the compact source layer
for literature and claim checks. NotebookLM answers are not evidence unless a
ready source and precise locator are present in the pack.

Follow the included bootstrap authority exactly. Later peer-review stage loading is manifest-owned.
</process>

<success_criteria>
- [ ] Manuscript target located or explicitly resolved from arguments
- [ ] Review preflight passed or blocking issues were surfaced clearly
- [ ] Claim index and specialist stage artifacts written under `${REVIEW_ROOT}`
- [ ] Theorem-bearing manuscripts also produce `${REVIEW_ROOT}/PROOF-REDTEAM{round_suffix}.md` from `gpd-check-proof`
- [ ] `${REVIEW_ROOT}/REVIEW-LEDGER{round_suffix}.json` and `${REVIEW_ROOT}/REFEREE-DECISION{round_suffix}.json` created
- [ ] Final adjudicating gpd-referee spawned with the stage artifacts and manuscript
- [ ] `${PUBLICATION_ROOT}/REFEREE-REPORT{round_suffix}.md` created with matching `.tex` companion
- [ ] `${PUBLICATION_ROOT}/CONSISTENCY-REPORT.md` created when supported by the referee workflow
- [ ] Recommendation, issue counts, and actionable next steps presented
- [ ] Revision rounds respected if prior author responses already exist
</success_criteria>
