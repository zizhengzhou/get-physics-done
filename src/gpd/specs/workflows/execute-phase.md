<purpose>
Compatibility index for the single-stage execute-phase workflow.
</purpose>

<stage_authority_split>
Do not load this root as eager authority. The command wrapper and manifest load
only `workflows/execute-phase/phase-bootstrap.md`.

Active authority: `phase_bootstrap` ->
`workflows/execute-phase/phase-bootstrap.md`. It owns flexible root scheduling,
bounded child dispatch, batched returns, SUMMARY and phase NOTE output, and the
optional check question.
</stage_authority_split>
