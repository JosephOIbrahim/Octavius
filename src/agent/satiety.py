"""Semantic gain + gradient → agent status classification.

Architecture ref: §3.4 (Satiety via Steric Hindrance).

| Semantic Gain | Local Gradient | Status           |
|---------------|----------------|------------------|
| > 0           | > 0            | ACTIVE           |
| = 0           | > 0            | FRUSTRATED       |
| = 0           | = 0            | SATIATED         |
| (refractory)  | (any)          | REFRACTORY       |
"""

from __future__ import annotations

from enum import StrEnum

from src.agent.cadence import CadenceState


class AgentStatus(StrEnum):
    ACTIVE = "active"
    FRUSTRATED = "frustrated"
    SATIATED = "satiated"
    REFRACTORY = "refractory"
    CONCRESCENCE = "concrescence"


def classify_agent_status(
    semantic_gain: int,
    local_gradient: float,
    cadence: CadenceState,
) -> AgentStatus:
    """Classify agent status per §3.4 table.

    Critical distinction — Submission vs. Satiety:
    An agent that is merely LOSING a LIVRPS competition (frustrated) does not die.
    An agent whose territory is COMPLETE (satiated) perishes naturally.

    Args:
        semantic_gain: Structural diff that survived composition.
        local_gradient: Unfulfilled schema density at agent's targets.
        cadence: Current cadence state.

    Returns:
        AgentStatus classification.
    """
    if cadence.refractory > 0:
        return AgentStatus.REFRACTORY

    if semantic_gain > 0:
        return AgentStatus.ACTIVE

    # Gain is 0
    if local_gradient > 0:
        return AgentStatus.FRUSTRATED

    return AgentStatus.SATIATED
