"""Resolvin token authoring to shared namespace.

Architecture ref: §3.3 (Cadence Engine — resolvin emission).

Resolvin tokens accumulate in /octavius/resolvins/ — the shared namespace
that quorum sensing reads globally.
"""

from __future__ import annotations

from pxr import Sdf, Usd

from src.stage.topology import RESOLVINS_PATH


def emit_resolvin(
    stage: Usd.Stage,
    agent_id: str,
    tick: int,
    gain: float,
    resolvin_rate: float,
) -> str | None:
    """Author a resolvin token to the shared namespace.

    Resolvin emission is proportional to semantic gain, kinetically delayed.
    Token is authored to /octavius/resolvins/{agent_id}_{tick}.

    Args:
        stage: The Octavius stage.
        agent_id: The emitting agent's ID.
        tick: Current tick number.
        gain: Semantic gain this tick.
        resolvin_rate: Grammar-defined emission rate.

    Returns:
        Path of the created resolvin prim, or None if no emission (gain=0).
    """
    amount = gain * resolvin_rate
    if amount <= 0:
        return None

    resolvin_path = f"{RESOLVINS_PATH}/{agent_id}_{tick}"
    stage.DefinePrim(resolvin_path)
    prim = stage.GetPrimAtPath(resolvin_path)
    if prim.IsValid():
        prim.CreateAttribute("agent_id", Sdf.ValueTypeNames.String).Set(agent_id)
        prim.CreateAttribute("tick", Sdf.ValueTypeNames.Int).Set(tick)
        prim.CreateAttribute("amount", Sdf.ValueTypeNames.Float).Set(float(amount))

    return resolvin_path
