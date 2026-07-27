"""Compatibility exports for child output check tuple schema and renderers."""

from __future__ import annotations

from gpd.core.child_output_check_profiles import (
    CHILD_OUTPUT_CHECK_PROFILES,
    ChildOutputCheckProfile,
    expand_child_output_check_profile,
    expand_child_output_check_profile_payload,
    list_child_output_check_profiles,
    normalize_child_output_check_profile_id,
)
from gpd.core.child_output import (
    CombinedChildOutputCheck,
    ChildOutputApplicator,
    ChildOutputArtifact,
    ChildOutputFreshness,
    ChildOutputCheck,
    combined_child_output_check_from_payload,
    child_output_check_from_payload,
    parse_combined_child_output_check_markdown,
    render_child_output_check_inline_summary,
    render_child_output_check_markdown,
)

__all__ = [
    "CombinedChildOutputCheck",
    "CHILD_OUTPUT_CHECK_PROFILES",
    "ChildOutputApplicator",
    "ChildOutputArtifact",
    "ChildOutputFreshness",
    "ChildOutputCheckProfile",
    "ChildOutputCheck",
    "combined_child_output_check_from_payload",
    "child_output_check_from_payload",
    "expand_child_output_check_profile",
    "expand_child_output_check_profile_payload",
    "list_child_output_check_profiles",
    "normalize_child_output_check_profile_id",
    "parse_combined_child_output_check_markdown",
    "render_child_output_check_inline_summary",
    "render_child_output_check_markdown",
]
