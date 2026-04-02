"""Resolvin concentration → formation transform trigger.

Architecture ref: §4.4 (Formation Transforms).

When resolvin_count > alpha * ln(N_active), trigger generation transition.
"""

from __future__ import annotations

from src.grammar.transform import get_quorum_threshold


def check_quorum(
    resolvin_count: int,
    n_active: int,
    alpha: float = 1.0,
) -> bool:
    """Check if resolvin concentration has reached quorum threshold.

    Args:
        resolvin_count: Total resolvin tokens in /octavius/resolvins/.
        n_active: Number of currently active (non-lignified) agents.
        alpha: Grammar-defined sensitivity parameter.

    Returns:
        True if quorum reached, triggering formation transform.
    """
    threshold = get_quorum_threshold(n_active, alpha)
    return resolvin_count > threshold
