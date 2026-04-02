"""Hard API lockout manager — refractory period enforcement.

Architecture ref: §3.6 (Refractory Period).

When refractory: orchestrator physically SKIPS invoking this agent's LLM.
No prompt sent. No API call made. No tokens consumed. Sublayer frozen.
"""

from __future__ import annotations

from src.agent.cadence import CadenceState


def enter_refractory(cadence: CadenceState, ticks: int = 2) -> CadenceState:
    """Put agent into refractory period (hard API lockout).

    Args:
        cadence: Current cadence state.
        ticks: Duration of refractory period. Default 2 per §3.6.

    Returns:
        Updated CadenceState with refractory counter set.
    """
    return cadence.model_copy(update={"refractory": ticks})


def is_refractory(cadence: CadenceState) -> bool:
    """Check if agent is in refractory period."""
    return cadence.refractory > 0


def tick_refractory(cadence: CadenceState) -> CadenceState:
    """Decrement refractory counter by one tick.

    Returns:
        Updated CadenceState with refractory decremented (min 0).
    """
    if cadence.refractory <= 0:
        return cadence
    return cadence.model_copy(update={"refractory": cadence.refractory - 1})
