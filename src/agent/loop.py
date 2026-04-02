"""Core agent loop — the dissipative structure's state container.

Architecture ref: §3.1 (The Agent Is the Loop), §3.2 (Lifecycle Phases).

The agent is NOT the LLM. The agent is the closed loop:
USD Sublayer (stateful body) ↔ LLM (stateless transition function).
"""

from __future__ import annotations

from pydantic import BaseModel
from pxr import Sdf

from src.agent.cadence import CadenceState
from src.agent.satiety import AgentStatus
from src.grammar.parser import GrammarRule


class AgentState(BaseModel):
    """Complete state of a single agent in the formation."""

    agent_id: str
    rule: GrammarRule
    cadence: CadenceState
    status: AgentStatus = AgentStatus.ACTIVE
    layer_id: str = ""
    target_paths: list[str]
    tick_count: int = 0

    model_config = {"arbitrary_types_allowed": True}


def create_agent(
    agent_id: str,
    rule: GrammarRule,
    layer: Sdf.Layer,
    target_paths: list[str],
) -> AgentState:
    """Initialize agent state from grammar rule and assigned layer.

    Args:
        agent_id: Unique agent identifier.
        rule: The grammar rule that spawned this agent.
        layer: The agent's USD sublayer.
        target_paths: Choke prim paths assigned to this agent.

    Returns:
        Initialized AgentState ready for first tick.
    """
    return AgentState(
        agent_id=agent_id,
        rule=rule,
        cadence=CadenceState(),
        status=AgentStatus.ACTIVE,
        layer_id=layer.identifier,
        target_paths=target_paths,
        tick_count=0,
    )


def should_invoke(agent: AgentState) -> bool:
    """Whether this agent should be invoked this tick.

    An agent is NOT invoked if:
    - It is in refractory period (hard API lockout, §3.6)
    - It has entered concrescence (terminal state)
    - It is satiated (about to enter concrescence)

    Returns:
        True if agent should receive an LLM invocation this tick.
    """
    if agent.status == AgentStatus.REFRACTORY:
        return False
    if agent.status == AgentStatus.CONCRESCENCE:
        return False
    if agent.status == AgentStatus.SATIATED:
        return False
    return True
