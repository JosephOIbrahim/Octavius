"""Tick module — the heartbeat.

Phase-locked tick cycle, parallel LLM invocation, quorum sensing,
and synchronous halt latch.
"""

from src.tick.invoker import (
    AGENT_TIMEOUT_SECONDS,
    MAX_TOKENS_PER_TICK,
    author_response_to_sublayer,
    invoke_agent_llm,
    invoke_agents_parallel,
)
from src.tick.orchestrator import FormationState, run_formation, run_tick
from src.tick.quorum import check_quorum
from src.tick.reflex import HaltLatch

__all__ = [
    "AGENT_TIMEOUT_SECONDS",
    "FormationState",
    "HaltLatch",
    "MAX_TOKENS_PER_TICK",
    "author_response_to_sublayer",
    "check_quorum",
    "invoke_agent_llm",
    "invoke_agents_parallel",
    "run_formation",
    "run_tick",
]
