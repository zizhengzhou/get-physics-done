# Child Output Validation

Canonical validation of a child result. Stage prompts should apply the local
`child_output_check` tuple, keep the tuple fields visible, and avoid restating
this protocol.

- Tuple fields: `id`, `role`, `return_profile`, `required_status`, `expected_artifacts`, `allowed_roots`, `freshness`, `validators`, `applicator`, `on_failure`, `on_status`, `write_allowlist`.
- Combined checks are separate reconciliation tuples, not child-result checks: `id`, `required_child_checks`, `expected_artifacts`, `validators`, `on_failure`.
- Choose the next action from a valid fenced `gpd_return.status` (`completed`, `checkpoint`, `blocked`, `failed`), not headings, prose, runtime status, files, commits, or preexisting outputs.
- `completed` passes only when every required expected artifact is named in `gpd_return.files_written`, exists, is readable, satisfies allowed root/freshness rules, passes validators, and any required applicator reports `passed: true`.
- Use `gpd validate child-output --check ... --return-file ...` for a read-only
  tuple result. Use `gpd validate handoff-artifacts ... --require-status completed`
  for the filesystem and return check when expected outputs are
  project-local paths or globs.
- Durable state, contract, continuation, or lineage effects require the callsite applicator, normally `gpd apply-return-updates`.
- Result fields: `passed`, `mutated`, `primary_failure_class`, `failure_classes`,
  `selected_route`, `next_action_class`, `checked_files`, `errors`, `warnings`,
  `applicator_command`, `applicator_ran`.
- Failure classes: `return_missing`, `return_malformed_repairable`, `return_malformed_blocking`, `return_status_route`, `artifact_missing`, `artifact_stale`, `artifact_path_repairable`, `artifact_root_blocked`, `validator_failed`, `applicator_failed`. Read-only checks report `mutated: false`; applicator failures must report whether rollback preserved mutation boundaries.
- Recovery evidence limit: files, commits, runtime success text, and preexisting artifacts never prove success without the typed return, artifact checks, validators, and required applicator result.
- Missing or invalid returns, failed output checks, failed validators, or failed
  applicators leave the child result incomplete. Do not synthesize, patch, or
  paste a child `gpd_return`; retry or perform the work explicitly in the main
  context with its own return.
- For `checkpoint`, follow the callsite `on_status` and `references/orchestration/continuation-boundary.md`; the child stops.

Callsite shape: child role; expected outputs; allowed root/suffix/freshness;
validators; applicator; actions for each status or failure.
