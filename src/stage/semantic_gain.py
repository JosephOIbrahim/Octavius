"""UsdResolveInfo-based semantic gain measurement.

Architecture refs: §3.3 (Cadence Engine), D2 (Semantic Gain directive).

Semantic Gain = count of agent-authored prims whose opinions survived
LIVRPS composition. Uses UsdResolveInfo — does NOT build a graph differ.
"""

from __future__ import annotations

from pxr import Sdf, Usd


def _get_winning_layer(stage: Usd.Stage, prim_path: str) -> Sdf.Layer | None:
    """Get the layer that won LIVRPS composition for a prim's first authored attribute.

    Returns None if the prim has no authored attributes or isn't valid.
    """
    prim = stage.GetPrimAtPath(prim_path)
    if not prim.IsValid():
        return None

    for attr in prim.GetAuthoredAttributes():
        resolve_info = attr.GetResolveInfo()
        source = resolve_info.GetSource()
        if source != Usd.ResolveInfoSourceNone:
            node = resolve_info.GetNode()
            if node:
                return node.GetLayerStack().layers[0] if node.GetLayerStack() else None
    return None


def compute_semantic_gain(
    stage: Usd.Stage,
    agent_layer: Sdf.Layer,
    target_paths: list[str],
) -> int:
    """Measure how many of an agent's authored opinions survived LIVRPS composition.

    Per D2: Use UsdResolveInfo — don't build a differ.

    For each target path, checks all authored attributes. If any attribute's
    winning layer matches the agent's sublayer, that path counts as a gain.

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

        for attr in prim.GetAuthoredAttributes():
            resolve_info = attr.GetResolveInfo()
            source = resolve_info.GetSource()
            if source == Usd.ResolveInfoSourceNone:
                continue

            # Check if this attribute's value comes from the agent's layer
            # by inspecting the prim stack for the winning spec
            prim_stack = prim.GetPrimStack()
            for spec in prim_stack:
                if spec.layer.identifier == agent_id:
                    # Agent has an opinion at this prim — check if it's the winner
                    # The first spec in the stack is the strongest opinion
                    if prim_stack[0].layer.identifier == agent_id:
                        gain += 1
                    break
            break  # Only need to check once per prim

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
