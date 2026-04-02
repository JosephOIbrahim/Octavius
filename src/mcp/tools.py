"""MCP tool implementations for Octavius human interface.

Architecture ref: §10 (V1 Scope).

Provides tool functions that can be exposed via MCP for human interaction
with formations, stage inspection, and agent control.
"""

from __future__ import annotations

from pxr import Usd

from src.resolvin.sensor import count_resolvins, measure_concentration
from src.stage.composer import get_composed_prim_paths
from src.stage.gradient import compute_gradient
from src.stage.topology import ARTIFACT_PATH, ROOT_PATH


def inspect_stage(stage: Usd.Stage) -> dict:
    """Return a summary of the current stage state.

    Returns:
        Dict with stage topology overview, artifact paths, gradient, resolvins.
    """
    artifact_paths = get_composed_prim_paths(stage, ARTIFACT_PATH)
    root = stage.GetPrimAtPath(ROOT_PATH)
    all_children = []
    if root.IsValid():
        all_children = [str(c.GetPath()) for c in root.GetAllChildren()]

    return {
        "root_children": all_children,
        "artifact_paths": artifact_paths,
        "resolvin_count": count_resolvins(stage),
        "resolvin_concentration": measure_concentration(stage),
    }


def get_formation_status(
    agents: list,
    tick_count: int,
    phase_index: int,
    total_resolvins: int,
    schema_paths: list[str],
    stage: Usd.Stage,
) -> dict:
    """Return the current formation status.

    Args:
        agents: List of AgentState objects.
        tick_count: Current tick count.
        phase_index: Current grammar phase index.
        total_resolvins: Accumulated resolvin count.
        schema_paths: Target skeleton paths.
        stage: The Octavius stage.

    Returns:
        Dict with formation overview.
    """
    gradient = compute_gradient(stage, schema_paths)

    agent_summaries = []
    for a in agents:
        agent_summaries.append({
            "agent_id": a.agent_id,
            "status": str(a.status),
            "tick_count": a.tick_count,
            "cadence_v": a.cadence.v,
            "cadence_w": a.cadence.w,
            "refractory": a.cadence.refractory,
        })

    return {
        "tick": tick_count,
        "phase": phase_index,
        "gradient": gradient,
        "total_resolvins": total_resolvins,
        "agents": agent_summaries,
        "n_active": sum(
            1 for a in agents if a.status not in ("concrescence", "satiated")
        ),
    }


def get_artifact_content(stage: Usd.Stage) -> dict[str, str]:
    """Extract the composed artifact content.

    Returns:
        Dict mapping artifact prim paths to their content attribute values.
    """
    paths = get_composed_prim_paths(stage, ARTIFACT_PATH)
    content: dict[str, str] = {}
    for path in paths:
        prim = stage.GetPrimAtPath(path)
        if prim.IsValid():
            attr = prim.GetAttribute("content")
            if attr and attr.HasAuthoredValue():
                content[path] = str(attr.Get())
    return content
