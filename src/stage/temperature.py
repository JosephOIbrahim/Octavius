"""Substrate temperature: UsdResolveInfo stack depth at target prims.

Architecture ref: §2.3 (The Mean Field).

Temperature = number of competing sublayer opinions at a prim path.
High temperature = dense LIVRPS conflicts (many agents competing).
Low temperature = uncontested territory.
"""

from __future__ import annotations

from pxr import Sdf, Usd


def compute_temperature(stage: Usd.Stage, prim_path: str) -> int:
    """Compute substrate temperature at a prim path.

    Temperature = number of sublayers that have authored opinions (specs)
    at this prim path. Measured via PrimStack depth.

    Args:
        stage: The composed Octavius stage.
        prim_path: Path to measure temperature at.

    Returns:
        Integer count of sublayers with opinions at this path.
    """
    prim = stage.GetPrimAtPath(prim_path)
    if not prim.IsValid():
        return 0

    # PrimStack returns one spec per layer that has an opinion on this prim
    prim_stack = prim.GetPrimStack()
    return len(prim_stack)


def compute_temperature_map(
    stage: Usd.Stage,
    prim_paths: list[str],
) -> dict[str, int]:
    """Compute temperature for multiple paths.

    Returns:
        Dict mapping prim path to temperature (sublayer opinion count).
    """
    return {path: compute_temperature(stage, path) for path in prim_paths}
