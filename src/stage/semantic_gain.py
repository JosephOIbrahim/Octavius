"""UsdResolveInfo-based semantic gain measurement.

Architecture refs: §3.3 (Cadence Engine), D2 (Semantic Gain directive).

Semantic Gain = count of agent-authored prims whose opinions survived
LIVRPS composition. Uses attribute PropertyStack — does NOT build a graph differ.
"""

from __future__ import annotations

from pxr import Sdf, Usd


def compute_semantic_gain(
    stage: Usd.Stage,
    agent_layer: Sdf.Layer,
    target_paths: list[str],
) -> int:
    """Measure how many of an agent's authored opinions survived LIVRPS composition.

    Per D2: Use USD resolve info — don't build a differ.

    For each target path, checks authored attributes. If an attribute's
    PropertyStack[0] (the winning opinion) matches the agent's sublayer,
    that path counts as a gain.

    Args:
        stage: The composed Octavius stage.
        agent_layer: The agent's sublayer.
        target_paths: Choke prim paths the agent authored to.

    Returns:
        Integer count of prims where agent's opinion won composition.
    """
    gain = 0
    agent_id = agent_layer.identifier

    for path in target_paths:
        prim = stage.GetPrimAtPath(path)
        if not prim.IsValid():
            continue

        # Check each authored attribute's property stack
        for attr in prim.GetAuthoredAttributes():
            prop_stack = attr.GetPropertyStack()
            if not prop_stack:
                continue
            # PropertyStack[0] is the winning opinion after LIVRPS resolution
            if prop_stack[0].layer.identifier == agent_id:
                gain += 1
                break  # One winning attribute is enough for this prim

    return gain


def compute_gain_ratio(
    stage: Usd.Stage,
    agent_layer: Sdf.Layer,
    target_paths: list[str],
) -> float:
    """Semantic gain as a ratio: gain / len(target_paths).

    Returns 0.0 if target_paths is empty.
    """
    if not target_paths:
        return 0.0
    return compute_semantic_gain(stage, agent_layer, target_paths) / len(target_paths)
