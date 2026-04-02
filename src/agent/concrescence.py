"""Terminal state authoring + lignification.

Architecture ref: §3.2 (Lifecycle Phases — CONCRESCENCE).

Agent authors terminal state to sublayer. Sublayer transitions to read-only
(lignification → moved to /fossil_record/). Agent no longer invoked.
"""

from __future__ import annotations

from pxr import Sdf, Usd

from src.stage.topology import FOSSIL_RECORD_PATH, get_agent_prim_path


def enter_concrescence(
    stage: Usd.Stage,
    agent_id: str,
    agent_layer: Sdf.Layer,
) -> None:
    """Transition agent to terminal read-only state (lignification).

    Marks the agent's metadata with concrescence status and creates a
    fossil record entry. The agent's sublayer state persists as composed
    USD data — "objective immortality."

    Args:
        stage: The Octavius USD stage.
        agent_id: The agent identifier.
        agent_layer: The agent's sublayer.
    """
    agent_path = get_agent_prim_path(agent_id)
    metadata_path = f"{agent_path}/metadata"

    # Mark agent as concrescent in stage
    metadata_prim = stage.GetPrimAtPath(metadata_path)
    if metadata_prim.IsValid():
        metadata_prim.CreateAttribute(
            "status", Sdf.ValueTypeNames.String
        ).Set("concrescence")
        metadata_prim.CreateAttribute(
            "lignified", Sdf.ValueTypeNames.Bool
        ).Set(True)

    # Create fossil record entry
    fossil_path = f"{FOSSIL_RECORD_PATH}/{agent_id}"
    stage.DefinePrim(fossil_path)
    fossil_prim = stage.GetPrimAtPath(fossil_path)
    if fossil_prim.IsValid():
        fossil_prim.CreateAttribute(
            "source_agent", Sdf.ValueTypeNames.String
        ).Set(agent_id)
        fossil_prim.CreateAttribute(
            "source_layer", Sdf.ValueTypeNames.String
        ).Set(agent_layer.identifier)
