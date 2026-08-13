<purpose>
Compatibility index for the single-stage `plan-phase` workflow.
</purpose>

<process>

## Active Authority

`plan-phase-stage-manifest.json` exposes only `phase_bootstrap` at
`workflows/plan-phase/phase-bootstrap.md`.

| Order | Stage id | Active authority | Purpose | Next stage |
| ---: | --- | --- | --- | --- |
| 1 | `phase_bootstrap` | `workflows/plan-phase/phase-bootstrap.md` | Current-thread authoring, optional one-pass check, user approval, and commit. | none |

Plan checking, when selected, is one bounded check from the active authority;
there are no separate planner or repair stages.

</process>
