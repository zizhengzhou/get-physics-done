# GPD Surface Disposition Audit

Date: 2026-07-18

Status: architecture recommendation only; no product source changes are authorized by this report.

## Baseline And Scope

The implementation baseline for future work should be `origin/main` at
`0f417695ccf1f987af44bb4f4b3cbbdeb5f2c48b`. The branch
`origin/codex-modernization-plan` at
`817050b49f6abfdd831c281b7c818358b459f33c` is reference material only.
Future implementation should start from a fresh branch at `origin/main`; it
should not continue from the current modernization-derived working branch.

The canonical command and agent sources are unchanged between these two
commits. The modernization branch changes Codex projection, role registration,
delegation text, plugin packaging, MCP selection, provenance, tests, and docs.

## Official GPT-5.6 Guidance

Checked official sources:

| Topic | Official source | Design consequence for GPD |
| --- | --- | --- |
| GPT-5.6 prompting | <https://developers.openai.com/api/docs/guides/model-guidance?model=gpt-5.6> | Remove repeated instructions and examples one group at a time; expose only task-relevant tools; preserve domain context, hard constraints, approval boundaries, and success criteria without prescribing every step. |
| Skills | <https://developers.openai.com/api/docs/guides/tools-skills> | Skill name, description, and path are exposed first; full `SKILL.md` is read only when invoked. Keep distinct workflows separate, but remove low-value discovery metadata for deterministic CLI operations. |
| Shell | <https://developers.openai.com/api/docs/guides/tools-shell> | Prefer structured, non-interactive commands; retain stdout, stderr, exit status, timeouts, and sandbox controls. This supports CLI-first GPD state and validation operations. |
| MCP | <https://developers.openai.com/api/docs/guides/tools-connectors-mcp> | MCP is intended for external services and carries approval, trust, prompt-injection, schema-drift, and third-party data risks. Local GPD state and static catalogs do not need MCP. |
| Multi-agent beta | <https://developers.openai.com/api/docs/guides/responses-multi-agent> | Use subagents for independent bounded work where separate context improves focus. Avoid them for one ordered reasoning chain or shared mutable state. Subagents increase token usage. The checked guide defines no native role `mode` parameter. |

The official Multi-agent example explicitly assigns separate review concerns to
separate agents. The API supplies generic root/subagent identities, shared model
and tool access, and collaboration actions. GPD should therefore use short,
on-demand role briefs in spawn prompts rather than depend on Codex-specific
registered named-agent configuration.

The Codex manual Markdown endpoint could not be retrieved in this environment
because the official server returned HTTP 403. Codex-plugin-specific conclusions
below are therefore based on the checked repository implementation and the
official GPT-5.6 Responses/Multi-agent guidance, not an unverified claim about a
native Codex role-mode feature.

## Disposition Vocabulary

| Code | Meaning |
| --- | --- |
| `REVIEW` | Keep as an independent skill. It is core or high-impact and must be reviewed by the user before prompt changes. |
| `KEEP` | Keep as an independent specialist skill, but shorten it and load detailed references only when needed. |
| `CLI` | Keep the public capability as deterministic CLI/library behavior; remove it from default skill discovery through a versioned migration. |
| `REDIRECT` | Preserve compatibility temporarily, but route the capability to the named successor and remove the duplicate skill from the new default surface. |

## All 71 Skills

| Skill | Disposition | Reason and approximate change |
| --- | --- | --- |
| `gpd-add-phase` | `KEEP` | User intent and milestone placement require judgment. Keep a short skill for discussion, then perform the mutation through CLI. |
| `gpd-add-todo` | `CLI` | Ledger append is deterministic. Use `gpd todo add`; the current agent can derive concise text from conversation without a dedicated skill. |
| `gpd-arxiv-submission` | `KEEP` | Submission readiness requires manuscript judgment. Retain the workflow, move packaging and validation mechanics to CLI. |
| `gpd-audit-milestone` | `REVIEW` | Core milestone gate with scientific judgment. Reduce staged bureaucracy but preserve objective-to-evidence comparison. |
| `gpd-autonomous` | `KEEP` | Distinct unattended workflow. Keep separate, but route through the same discuss-plan-execute-check-verify contracts and explicit stop conditions. |
| `gpd-branch-hypothesis` | `KEEP` | A real research decision and isolated investigation boundary. Keep separate; use Git/phase mutations through CLI. |
| `gpd-check-todos` | `CLI` | Listing and filtering todos are deterministic. The current agent can ask which result to pursue after CLI output. |
| `gpd-compact-state` | `CLI` | Mechanical state archival with schema checks; no dedicated model workflow is needed. |
| `gpd-compare-branches` | `KEEP` | Scientific synthesis across independent hypotheses requires judgment and is not equivalent to a Git diff. |
| `gpd-compare-experiment` | `KEEP` | Theory-data comparison needs observable matching, units, uncertainties, and interpretation. Keep specialized. |
| `gpd-compare-results` | `KEEP` | Internal result comparison requires scientific adjudication. Keep separate and reduce formal output requirements. |
| `gpd-complete-milestone` | `REVIEW` | Core lifecycle transition. Preserve user confirmation, evidence gate, and next-milestone handoff; use CLI for archival/state mutation. |
| `gpd-debug` | `REVIEW` | High-value interactive workflow. Keep the skill and a separate `gpd-debugger` agent for long isolated diagnosis; simplify persistent artifacts. |
| `gpd-decisions` | `CLI` | Search and display of the decision ledger are deterministic. |
| `gpd-derive-equation` | `REVIEW` | Core mathematical workflow. Preserve assumptions, conventions, intermediate reasoning, limits, and optional independent proof check without rigid step scripting. |
| `gpd-digest-knowledge` | `KEEP` | Produces scholarly knowledge artifacts from evidence and needs synthesis. Integrate academic-note standards and evidence links. |
| `gpd-dimensional-analysis` | `KEEP` | Narrow scientific check with a clear trigger. Keep independent and use executable symbolic/unit checks when available. |
| `gpd-discover` | `REDIRECT` | Substantially overlaps `gpd-research-phase` and `gpd-literature-review`. Route phase method discovery to `research-phase` and source discovery to the NLM-backed literature workflow. |
| `gpd-discuss-phase` | `REVIEW` | Core high-frequency skill. Strengthen mandatory decision questionnaires with topic, target, options, recommendation, and reasons. |
| `gpd-error-patterns` | `CLI` | Static/local pattern catalog query and mutation belong in CLI plus reference files, not a model workflow or MCP. |
| `gpd-error-propagation` | `KEEP` | Scientific uncertainty propagation is a distinct reasoning task. Keep specialized and avoid forcing exhaustive bookkeeping on simple phases. |
| `gpd-execute-phase` | `REVIEW` | Core high-frequency skill. Remove the planner from execution, let the root decide subagent scheduling, and ask whether to run an independent check before verify. |
| `gpd-explain` | `REVIEW` | Necessary user-facing capability. Execute in the current thread; delete the separate explainer role. Keep project conventions and verified references. |
| `gpd-export` | `CLI` | Format conversion and packaging are deterministic. Content revision remains under writing skills. |
| `gpd-export-logs` | `CLI` | Log selection, redaction, and archive creation should be reproducible CLI behavior. |
| `gpd-graph` | `CLI` | Dependency graph construction is deterministic; interpretation can happen in the current conversation after CLI output. |
| `gpd-health` | `CLI` | Diagnostics and safe repairs need structured results and exit codes, not a skill prompt. |
| `gpd-help` | `CLI` | Command catalog display should come from the live registry. A skill duplicates discovery metadata and becomes stale. |
| `gpd-insert-phase` | `KEEP` | Placement and scope require user judgment. Keep a short skill and perform renumbering/state edits through CLI. |
| `gpd-limiting-cases` | `KEEP` | Distinct physics validation task. Keep separate with domain-dependent case selection. |
| `gpd-list-phase-assumptions` | `REDIRECT` | Assumption surfacing becomes a required part of `gpd-discuss-phase` and `gpd-plan-phase`; a separate discovered skill duplicates context. |
| `gpd-literature-review` | `REVIEW` | Core evidence workflow. Integrate NLM candidate discovery, verified full-text sources, claim-source records, and academic synthesis. |
| `gpd-map-research` | `REVIEW` | Essential for importing existing research repositories. Keep distinct and dispatch bounded mapper agents only for genuinely independent focus areas. |
| `gpd-merge-phases` | `KEEP` | Scientific equivalence and provenance require judgment. Keep a short skill; use CLI for deterministic state/roadmap mutation. |
| `gpd-new-milestone` | `REVIEW` | Core project-level transition. Preserve research objective discussion and roadmap creation while reducing compulsory parallel surveys. |
| `gpd-new-project` | `REVIEW` | Core initialization/import entry. Preserve the deep questionnaire but avoid automatically generating four surveys when existing evidence is sufficient. |
| `gpd-numerical-convergence` | `KEEP` | Distinct numerical validation requiring grid hierarchy, error models, and executable evidence. |
| `gpd-parameter-sweep` | `KEEP` | Distinct computation workflow and valid multi-agent candidate when parameter blocks are independent. Keep separate. |
| `gpd-pause-work` | `KEEP` | Requires semantic handoff synthesis. Keep thin and write one durable continuation artifact. |
| `gpd-peer-review` | `REVIEW` | Core publication workflow. Retain independent reader/literature/math/physics/significance roles for full review, but select only relevant roles for bounded review and emit one final report by default. |
| `gpd-plan-milestone-gaps` | `KEEP` | Converts verified milestone gaps into research phases. Keep goal-backward reasoning and use CLI for phase creation. |
| `gpd-plan-phase` | `REVIEW` | Core high-frequency skill. Plans must lock assumptions, objective, dependencies, outputs, and pass criteria while leaving suggested methods adaptable. |
| `gpd-progress` | `REVIEW` | Main status-and-routing interface. Keep one concise interpretation skill backed by structured CLI state. |
| `gpd-quick` | `REVIEW` | Core lightweight path. Use brief discussion, in-chat mini-plan, execution, and explicit optional check; avoid formal plan artifacts by default. |
| `gpd-reapply-patches` | `CLI` | Installer/developer maintenance operation, not a research skill. |
| `gpd-record-backtrack` | `CLI` | Deterministic ledger write. The current agent supplies the explanation to a validated CLI schema. |
| `gpd-record-insight` | `CLI` | Deterministic ledger write. No dedicated discovered workflow is needed. |
| `gpd-regression-check` | `KEEP` | Cross-phase semantic and verification-state reasoning is distinct. Keep specialized and produce one report. |
| `gpd-remove-phase` | `KEEP` | Destructive research-structure decision needs explicit confirmation. Keep thin and delegate mutation/renumbering to CLI. |
| `gpd-research-phase` | `KEEP` | Focused phase-method research remains useful and absorbs `discover`. Integrate NLM evidence only when literature is material. |
| `gpd-respond-to-referees` | `REVIEW` | High-impact scholarly writing. Preserve point-by-point claim fidelity and integrate academic-note standards. |
| `gpd-resume-work` | `KEEP` | Semantic restoration and routing need model judgment. Keep thin and prefer authoritative local artifacts over replaying full history. |
| `gpd-review-knowledge` | `KEEP` | Scientific approval/promotion decision requires evidence and judgment. Keep specialized. |
| `gpd-revise-phase` | `KEEP` | Choosing supersession boundaries and preserved evidence needs judgment. Use CLI for deterministic state mutation. |
| `gpd-route` | `KEEP` | Central scope decision between phase, revision, milestone, and completion. Keep separate and absorb routine tangent routing. |
| `gpd-sensitivity-analysis` | `KEEP` | Distinct quantitative reasoning task. Preserve parameter ranking, uncertainty interpretation, and reproducible computation. |
| `gpd-set-profile` | `CLI` | Configuration mutation is deterministic and should be visible in structured config output. |
| `gpd-set-tier-models` | `CLI` | Runtime model configuration is deterministic and should not consume skill discovery context. |
| `gpd-settings` | `CLI` | Settings inspection and mutation belong in CLI; policy explanations can remain in docs. |
| `gpd-show-phase` | `CLI` | Phase artifact/status inspection should return structured data. `gpd-progress` handles interpretation and routing. |
| `gpd-slides` | `KEEP` | Presentation creation requires audience, narrative, figure, and visual judgment. Keep specialized. |
| `gpd-start` | `REVIEW` | Primary entrypoint and router. Keep concise; inspect the folder and route to new/import/resume without loading all downstream workflows. |
| `gpd-suggest-next` | `REDIRECT` | Overlaps the routing responsibility of `gpd-progress`. Keep a CLI suggestion primitive and one user-facing progress skill. |
| `gpd-sync-state` | `CLI` | State reconciliation is deterministic and must be schema-tested and recoverable. |
| `gpd-tangent` | `REDIRECT` | Routine scope changes belong in `gpd-route`; genuine alternative hypotheses route to `gpd-branch-hypothesis`. |
| `gpd-tour` | `CLI` | Static onboarding belongs in CLI/docs. It should not occupy default skill discovery context. |
| `gpd-undo` | `CLI` | Checkpoint rollback is deterministic and requires explicit confirmation, validation, and exit status. |
| `gpd-update` | `CLI` | Installer lifecycle operation, not a research workflow. |
| `gpd-validate-conventions` | `KEEP` | Cross-phase convention semantics require independent scientific inspection. Keep separate and emit one report. |
| `gpd-verify-work` | `REVIEW` | Core phase-closure skill. Produce one authoritative verification report and record whether optional independent checks were run or skipped. |
| `gpd-write-paper` | `REVIEW` | Core publication workflow. Absorb academic-note quality rules, evidence hierarchy, equation/figure discipline, and conclusion boundaries. |

Preliminary default-surface result: 46 independent skills remain, 21 become
CLI-first, and 4 become versioned redirects. This is not a frequency verdict.
The `REVIEW` group must be cross-checked against actual invocation evidence and
presented to the user in small review batches before prompt edits.

## All 24 Agents

Official GPT-5.6 Multi-agent beta has no checked native role-mode parameter.
GPD should keep separate short role briefs when the responsibility, evidence
boundary, or adversarial posture differs. The root should spawn a generic
subagent with a bounded task and an explicit role-brief path. Do not depend on
Codex-specific named-agent registration for correctness.

| Agent | Disposition | Reason and approximate change |
| --- | --- | --- |
| `gpd-bibliographer` | Remove as agent | NLM/evidence handles discovery and source coverage; deterministic CLI handles BibTeX keys, metadata, duplicates, and unresolved citations; writer/referee judge claim support. |
| `gpd-check-proof` | Keep distinct | Proof red-team requires a fresh adversarial context and exact theorem/hypothesis/parameter coverage. Shrink to the proof audit contract and one output. |
| `gpd-consistency-checker` | Keep distinct | Cross-phase semantics, units, normalization, and convention drift differ from within-phase verification. Invoke only at phase interfaces or milestone audit. |
| `gpd-debugger` | Keep distinct | Long diagnosis benefits from isolated context and persistent debug evidence. Remove generic orchestration text and load domain references only as needed. |
| `gpd-executor` | Keep distinct | Owns bounded implementation/research tasks and is the main parallel worker. Cut the current 609-line brief substantially; task prompts supply local objectives and paths. |
| `gpd-experiment-designer` | Keep distinct, optional | Numerical design has a different deliverable and failure model from phase planning. Invoke only for material scans, convergence programs, or cost-sensitive simulation design. |
| `gpd-explainer` | Remove as agent | Explanation should use the current thread's context through `gpd-explain`; a fresh child repeats context and citations can use evidence tooling. |
| `gpd-literature-reviewer` | Keep distinct | Evidence-backed literature synthesis is different from source ingestion and manuscript novelty review. Use NLM mechanics outside the role brief. |
| `gpd-notation-coordinator` | Keep distinct, conditional | A single authority is valuable when parallel agents share conventions or notation. Do not invoke for ordinary sequential work. |
| `gpd-paper-writer` | Keep distinct | Long manuscript drafting benefits from scoped files and publication-specific context. Absorb academic-note rules and remove project-management prose. |
| `gpd-phase-researcher` | Keep distinct | Focused method research for one phase has a bounded context and output. Do not broaden it into project survey or repo mapping. |
| `gpd-plan-checker` | Keep distinct, optional | A fresh goal-backward check can prevent expensive execution, but it should be user-selectable rather than automatic for every plan. |
| `gpd-planner` | Keep distinct | Converts locked discussion decisions into adaptable phase plans. It must not be spawned inside execute. |
| `gpd-project-researcher` | Keep distinct, conditional | Broad domain survey before roadmap creation is different from phase research. Invoke only when existing artifacts and NLM evidence do not already close the intake. |
| `gpd-referee` | Keep distinct | Final adjudicator reads persisted specialist findings and issues the publication or milestone verdict. It must not duplicate every specialist check. |
| `gpd-research-mapper` | Keep distinct | Existing-repo import needs focused theory/computation/methodology/status mapping. Spawn only independent focus areas, not a compulsory four-agent fanout. |
| `gpd-research-synthesizer` | Remove as agent | Official multi-agent orchestration assigns synthesis to the root. Use compact structured child returns and root synthesis; use code for mechanical aggregation. |
| `gpd-review-literature` | Keep distinct | Manuscript novelty/prior-work audit needs an independent evidence scope and differs from writing a literature review. |
| `gpd-review-math` | Keep distinct | Mathematical soundness and theorem-proof alignment require focused fresh context. |
| `gpd-review-physics` | Keep distinct | Physical interpretation and regime validity are not reducible to mathematical correctness. |
| `gpd-review-reader` | Keep distinct | End-to-end claim extraction and overclaim detection establish the shared claim index before specialist review. |
| `gpd-review-significance` | Keep distinct | Scientific value and venue fit require a different judgment after technical soundness is known. |
| `gpd-roadmapper` | Keep distinct | Project/milestone objective-to-phase mapping is broader than phase planning. Keeping a separate brief avoids enlarging `gpd-planner`. |
| `gpd-verifier` | Keep distinct | Owns phase-level evidence closure and the single authoritative verification report, not specialist red-team artifacts. |

Recommended result: 21 separate on-demand role briefs and 3 removals. Do not
register all 21 as Codex config agent types. Install them as internal role
briefs and let the root load exactly one selected brief into a generic GPT-5.6
subagent task. This preserves focused context without relying on unsupported
role modes.

Each retained brief should contain only role objective, scope boundary,
required inputs, output contract, stop conditions, and the minimum always-on
scientific safeguards. Examples, domain catalogs, schema details, and long
checklists move to references loaded only when the assigned task requires them.

## All MCP Surfaces

| MCP server | Current surface | Disposition | Replacement and migration |
| --- | --- | --- | --- |
| `gpd-conventions` | Built-in; legacy and plugin default | CLI-first; remove from default MCP | `gpd --raw convention ...` plus direct `CONVENTIONS.md` access. Keep a deprecated MCP adapter for one migration release if other runtimes need it. |
| `gpd-errors` | Built-in; legacy and plugin default | Remove from default MCP | Static error catalog and `gpd error ...` CLI. Agents load only relevant error references. |
| `gpd-patterns` | Built-in; legacy and plugin default | CLI-first; remove from default MCP | Local pattern store with list/search/add/promote CLI and explicit file locking. |
| `gpd-protocols` | Built-in; legacy and plugin default | Remove from default MCP | Skill/reference routing; load one selected protocol document rather than exposing the full tool catalog. |
| `gpd-skills` | Built-in; legacy default, omitted by plugin | Retire | Codex already discovers skill name, description, and path. CLI generates help/index data for other runtimes. |
| `gpd-state` | Built-in; legacy and plugin default | CLI-first; remove from default MCP | Structured `gpd --raw state`, `phase`, `progress`, and health commands with exit codes and schema validation. |
| `gpd-verification` | Built-in; legacy and plugin default | CLI/library-first; remove from default MCP | Expose deterministic check functions through `gpd verify ...`; verifier agents call CLI and interpret evidence. |
| `gpd-arxiv` | Optional built-in | Retire from default; compatibility only | Use arXiv downloader skill/CLI and NLM evidence ledger. Preserve bridge only while downstream users migrate. |
| `gpd-wolfram` | Optional managed integration | Remove completely | Use direct `wolframscript` with explicit input/output files and executable checks. |

GPD MCP count is now zero. The GPD MCP servers, entrypoints, dependency, and
runtime projection/cleanup logic have been removed. This is an intentional
breaking migration: use the deterministic GPD CLI, `wolframscript`, the arXiv
downloader, and the external `nlm` CLI instead. No NLM MCP is registered by GPD.

## Modernization Branch Assessment

Commit `46acf97f` introduced a seven-name Codex registration allowlist. Before
that commit, old main wrote role files and registrations for every runtime
agent. The new branch still copies all 24 Markdown briefs but writes role TOML
and config registration only for seven.

Commit `5bd578b2` then declared Codex delegation as `generic-child` and rewrote
canonical `task(subagent_type=...)` declarations into textual
`handoff(role=...)` declarations. Workflows still refer to roles outside the
seven-name allowlist. The plugin preview subsequently packages skills and MCP
configuration but no standalone role briefs.

The combined result is a real callability regression: a role can exist in the
canonical source and be referenced by a generated skill while being neither a
registered named role nor a reliably loadable plugin brief.

Useful ideas to retain from the modernization branch are minimal skill
frontmatter, installed prompt validation, provenance/integrity checks,
deterministic plugin archives, Windows-safe projection, and runtime capability
descriptors. Do not inherit the seven-role allowlist, semantic handoff rewrite,
plugin MCP default, or plugin packaging until their behavior is redesigned and
tested against the official GPT-5.6 multi-agent model.

## Approximate Implementation Sequence

1. Create a fresh implementation branch from `origin/main`; leave the current
   modernization-derived branch untouched as reference.
2. Add usage and installed-prompt measurements for the old-main behavior.
3. Present `REVIEW` skills to the user in small batches with canonical source,
   generated prompt, usage evidence, size, and proposed diff.
4. Add structured CLI replacements before hiding any skill.
5. Introduce the versioned default-surface migration: 46 skills, no MCP, and
   on-demand role briefs.
6. Rewrite retained agent briefs as short independent roles and use generic
   GPT-5.6 subagent spawning with bounded tasks; do not introduce mode routing.
7. Integrate NLM evidence artifacts and academic note/paper quality contracts.
8. Verify install, reinstall, rollback, uninstall, prompt size, role
   callability, CLI parity, old-project compatibility, and physics behavior
   separately.

No implementation should begin until the user reviews this disposition and
approves the first high-frequency skill batch.
