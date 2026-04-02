"""Rulkov Map discrete excitable dynamics — the agent's cadence engine.

Architecture ref: §3.3 (Cadence Engine).

v(t+1) = F(v(t), w(t), I_ext)     # Fast variable — Semantic Gain
w(t+1) = w(t) + G(v(t))           # Slow variable — Resolvin accumulation
"""

from __future__ import annotations

from pydantic import BaseModel


class CadenceState(BaseModel):
    """State of an agent's Rulkov Map cadence dynamics."""

    v: float = 0.0          # Fast variable — Semantic Gain (current tick)
    w: float = 0.0          # Slow variable — Resolvin accumulation
    refractory: int = 0     # Ticks remaining in refractory period


def update_cadence(
    state: CadenceState,
    semantic_gain: int,
    local_gradient: float,
    resolvin_rate: float,
) -> CadenceState:
    """Single Rulkov Map tick update.

    Fast variable (v) = semantic gain this tick (direct measurement).
    Slow variable (w) += resolvin emission (proportional to gain, kinetically delayed).
    I_ext = local gradient (unfulfilled schema density at agent's targets).

    Args:
        state: Current cadence state.
        semantic_gain: Structural diff that survived composition this tick.
        local_gradient: Unfulfilled schema density at agent's target paths.
        resolvin_rate: Grammar-defined resolvin emission rate.

    Returns:
        Updated CadenceState.
    """
    # Fast variable: direct observation of semantic gain
    v_new = float(semantic_gain)

    # Slow variable: resolvin accumulation (proportional to gain)
    w_new = state.w + (semantic_gain * resolvin_rate)

    # Refractory tick-down (if in refractory, decrement)
    refractory_new = max(0, state.refractory - 1) if state.refractory > 0 else 0

    return CadenceState(v=v_new, w=w_new, refractory=refractory_new)
