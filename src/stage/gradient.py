"""Unfulfilled Schema Density — the informational gradient.

Architecture ref: §2.4 (The Gradient).

Gradient = count of unpopulated schema properties / total schema properties.
This is a Graph Edit Distance on USD schemas — integer counting, not
floating-point similarity. Deterministic, fast, and auditable.
"""

from __future__ import annotations

from pxr import Usd


def _is_populated(stage: Usd.Stage, prim_path: str) -> bool:
    """Check if a prim path has any authored attributes with values."""
    prim = stage.GetPrimAtPath(prim_path)
    if not prim.IsValid():
        return False
    # A prim is "populated" if it has any authored attributes
    for attr in prim.GetAuthoredAttributes():
        if attr.HasAuthoredValue():
            return True
    # Also consider it populated if it has authored children with values
    # (structural presence counts for container prims)
    for child in prim.GetAllChildren():
        for attr in child.GetAuthoredAttributes():
            if attr.HasAuthoredValue():
                return True
    return False


def compute_gradient(
    stage: Usd.Stage,
    schema_paths: list[str],
    artifact_root: str = "/octavius/artifact",
) -> float:
    """Compute the informational gradient: unfulfilled schema density.

    1.0 = nothing populated (task just started)
    0.0 = fully populated (absorbing state)

    Args:
        stage: The composed Octavius stage.
        schema_paths: List of expected prim paths from the target skeleton.
        artifact_root: Root path of the artifact namespace.

    Returns:
        Float in [0.0, 1.0] representing unfulfilled density.
    """
    if not schema_paths:
        return 0.0

    unpopulated = sum(1 for p in schema_paths if not _is_populated(stage, p))
    return unpopulated / len(schema_paths)


def compute_local_gradient(
    stage: Usd.Stage,
    schema_paths: list[str],
    agent_target_paths: list[str],
) -> float:
    """Compute gradient scoped to an agent's target paths only.

    Same formula as compute_gradient but filtered to paths this agent targets.

    Args:
        stage: The composed Octavius stage.
        schema_paths: Full list of skeleton paths (used for validation).
        agent_target_paths: Subset of paths this agent is responsible for.

    Returns:
        Float in [0.0, 1.0] representing unfulfilled density at agent's targets.
    """
    if not agent_target_paths:
        return 0.0

    unpopulated = sum(
        1 for p in agent_target_paths if not _is_populated(stage, p)
    )
    return unpopulated / len(agent_target_paths)
