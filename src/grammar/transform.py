"""Formation transforms: variant set swaps for generational transitions.

Architecture ref: §4.4 (Formation Transforms).
Quorum sensing triggers generation transitions — agents swap variant sets
(role change, not respawn).
"""

from __future__ import annotations

from src.grammar.parser import Grammar


def get_current_phase(grammar: Grammar, phase_index: int) -> str | None:
    """Return the current formation phase name.

    Args:
        grammar: The Grammar object.
        phase_index: Current index into variant_sets.

    Returns:
        Phase name string, or None if index is out of bounds.
    """
    if not grammar.variant_sets or phase_index >= len(grammar.variant_sets):
        return None
    return grammar.variant_sets[phase_index]


def advance_phase(grammar: Grammar, phase_index: int) -> int | None:
    """Advance to next formation phase.

    Args:
        grammar: The Grammar object.
        phase_index: Current phase index.

    Returns:
        New phase index, or None if all phases exhausted (determinate growth absorbing state).
    """
    next_index = phase_index + 1
    if next_index >= len(grammar.variant_sets):
        return None
    return next_index


def get_quorum_threshold(n_active: int, alpha: float = 1.0) -> float:
    """Compute the quorum threshold for formation transform trigger.

    quorum_threshold = alpha * ln(N_active)

    Dynamic scaling prevents half-pruned formations from blocking transitions.

    Args:
        n_active: Number of currently active (non-lignified) agents.
        alpha: Grammar-defined sensitivity parameter.

    Returns:
        Resolvin count threshold for triggering phase advance.
    """
    import math

    if n_active <= 0:
        return 0.0
    return alpha * math.log(n_active)
