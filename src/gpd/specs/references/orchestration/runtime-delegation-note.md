# Runtime Delegation Note

Use `@{GPD_INSTALL_DIR}/references/orchestration/agent-delegation.md` as the authoritative delegation contract.

For any runtime handoff, preserve these canonical rules:

- Spawn a fresh subagent for the task below.
- This is a one-shot handoff: `status: checkpoint` stops for the user. Do not make the child wait in place.
- Fresh-continuation ownership stays with the main orchestrator after a child checkpoint.
- Empty-model omission: If `model` resolves to `null` or an empty string, omit it so the runtime uses its default model.
- Child output validation: apply `references/orchestration/child-output-validation.md`; the local callsite names expected outputs, validators, applicator, and the action for each failure.
- Return validation: A missing or invalid `gpd_return` is incomplete; retry or use explicit main-context fallback according to the action specified for that failure.
- Recovery limit: Recover literal child-authored file contents only; must not synthesize, patch, or paste a child `gpd_return`.
- Evidence limit: Files, commits, and preexisting outputs are recovery evidence only until the local child output validation passes.
- Always pass `readonly=false` for file-producing agents.

If native subagent spawning is unavailable, execute sequentially in the main context with the same checks.
