"""Shared strings for model-visible prompt wrappers."""

from __future__ import annotations

from gpd.core.model_visible_sections import (
    MODEL_VISIBLE_CLOSED_SCHEMA_PHRASE,
    render_model_visible_note,
)

__all__ = [
    "agent_visibility_note",
    "command_visibility_note",
    "MODEL_VISIBLE_CLOSED_SCHEMA_PHRASE",
    "AGENT_ARTIFACT_WRITE_AUTHORITIES",
    "AGENT_FRONTMATTER_AUTHORITY_POINTER",
    "INTERNAL_AGENT_BOUNDARY_POINTER",
    "READ_ONLY_INTERNAL_AGENT_BOUNDARY_POINTER",
    "AGENT_COMMIT_AUTHORITIES",
    "AGENT_ROLE_FAMILIES",
    "AGENT_SHARED_STATE_AUTHORITIES",
    "AGENT_SURFACES",
    "COMMAND_POLICY_FRONTMATTER_KEY",
    "COMMAND_POLICY_PROMPT_WRAPPER_KEY",
    "VALID_CONTEXT_MODES",
    "REVIEW_CONTRACT_CONDITIONAL_WHENS",
    "REVIEW_CONTRACT_FRONTMATTER_KEY",
    "REVIEW_CONTRACT_MODES",
    "REVIEW_CONTRACT_PREFLIGHT_CHECKS",
    "REVIEW_CONTRACT_PROMPT_WRAPPER_KEY",
    "REVIEW_CONTRACT_REQUIRED_STATES",
    "REVIEW_CONTRACT_WRAPPER_KEYS",
    "SKEPTICAL_RIGOR_GUARDRAILS_HEADING",
    "review_contract_visibility_note",
    "skeptical_rigor_guardrails_section",
]

REVIEW_CONTRACT_FRONTMATTER_KEY = "review-contract"
REVIEW_CONTRACT_PROMPT_WRAPPER_KEY = "review_contract"
REVIEW_CONTRACT_WRAPPER_KEYS = (
    REVIEW_CONTRACT_PROMPT_WRAPPER_KEY,
    REVIEW_CONTRACT_FRONTMATTER_KEY,
)
SKEPTICAL_RIGOR_GUARDRAILS_HEADING = "Scientific Rigor Guardrails"
VALID_CONTEXT_MODES = ("global", "projectless", "project-aware", "project-required")
AGENT_COMMIT_AUTHORITIES = ("direct", "orchestrator")
AGENT_SURFACES = ("public", "internal")
AGENT_ROLE_FAMILIES = ("worker", "analysis", "verification", "review", "coordination")
AGENT_ARTIFACT_WRITE_AUTHORITIES = ("scoped_write", "read_only")
AGENT_SHARED_STATE_AUTHORITIES = ("return_only", "direct")
AGENT_FRONTMATTER_AUTHORITY_POINTER = (
    "Authority: use the frontmatter-derived Agent Requirements block for commit, surface, artifact, and "
    "shared-state policy."
)
INTERNAL_AGENT_BOUNDARY_POINTER = (
    "Internal specialist boundary: stay inside assigned scoped artifacts and the return envelope; do not act as "
    "the default writable implementation agent."
)
READ_ONLY_INTERNAL_AGENT_BOUNDARY_POINTER = (
    "Internal specialist boundary: stay read-only inside assigned scoped artifacts and the return envelope; "
    "do not act as the default writable implementation agent."
)
COMMAND_POLICY_FRONTMATTER_KEY = "command-policy"
COMMAND_POLICY_PROMPT_WRAPPER_KEY = "command_policy"
REVIEW_CONTRACT_MODES = ("publication", "review")
REVIEW_CONTRACT_REQUIRED_STATES = ("phase_executed",)
REVIEW_CONTRACT_CONDITIONAL_WHENS = (
    "project-backed manuscript review",
    "standalone explicit-artifact review",
    "theorem-bearing claims are present",
    "theorem-bearing manuscripts are present",
)
REVIEW_CONTRACT_PREFLIGHT_CHECKS = (
    "command_context",
    "project_state",
    "knowledge_target",
    "knowledge_document",
    "knowledge_review_freshness",
    "roadmap",
    "conventions",
    "research_artifacts",
    "verification_reports",
    "manuscript",
    "artifact_manifest",
    "bibliography_audit",
    "bibliography_audit_clean",
    "compiled_manuscript",
    "publication_blockers",
    "review_ledger",
    "review_ledger_valid",
    "referee_decision",
    "referee_decision_valid",
    "publication_review_outcome",
    "reproducibility_manifest",
    "reproducibility_ready",
    "manuscript_proof_review",
    "referee_report_source",
    "phase_lookup",
    "phase_artifacts",
    "phase_summaries",
    "phase_proof_review",
)
def _join_disjunction(values: tuple[str, ...]) -> str:
    return " or ".join(f"`{value}`" for value in values)


def agent_visibility_note() -> str:
    return render_model_visible_note(
        "Agent YAML rules.",
        "`tools` is a list of tool names;",
        "`commit_authority`, `surface`, `role_family`, `artifact_write_authority`, and `shared_state_authority` "
        "must use the closed agent-authority vocabularies;",
        "the active YAML values below are authoritative for this agent.",
    )


def command_visibility_note() -> str:
    return render_model_visible_note(
        "Command YAML rules.",
        "The validated YAML below is authoritative for tools, required files, context, intake, and outputs.",
        "Do not add undeclared tools or writes.",
        "Every completion, checkpoint, blocked return, failed return, retry gate, or stop that needs later action must end with "
        "`## > Next Up` and concrete GPD commands; include `gpd:suggest-next` for project-backed recovery.",
    )


def review_contract_visibility_note() -> str:
    return render_model_visible_note(
        "Review-contract YAML rules.",
        "The validated YAML below defines required state, evidence, outputs, and blocking conditions.",
        "When `conditional_requirements[].blocking_preflight_checks` lists checks, those named checks remain blocking.",
        "Apply an active scope variant only when its stated condition holds; do not weaken other requirements.",
    )


def skeptical_rigor_guardrails_section() -> str:
    return (
        f"## {SKEPTICAL_RIGOR_GUARDRAILS_HEADING}\n\n"
        "Use scientific skepticism and critical thinking. Support claims with inspected artifacts, primary sources, derivations, or executed "
        "checks; agreement and file existence are not evidence. Never invent missing references, values, reasoning, "
        "outputs, or completion. Report unavailable or inconclusive evidence plainly, narrow conclusions to the demonstrated "
        "scope, and identify the main uncertainty or disconfirming check still needed.\n"
    )
