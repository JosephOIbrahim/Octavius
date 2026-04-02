"""Agent module — the dissipative structure.

Implements agent lifecycle, cadence dynamics, satiety classification,
refractory periods, concrescence, and the core agent loop.
"""

from src.agent.cadence import CadenceState, update_cadence
from src.agent.concrescence import enter_concrescence
from src.agent.loop import AgentState, create_agent, should_invoke
from src.agent.refractory import enter_refractory, is_refractory, tick_refractory
from src.agent.satiety import AgentStatus, classify_agent_status

__all__ = [
    "AgentState",
    "AgentStatus",
    "CadenceState",
    "classify_agent_status",
    "create_agent",
    "enter_concrescence",
    "enter_refractory",
    "is_refractory",
    "should_invoke",
    "tick_refractory",
    "update_cadence",
]
