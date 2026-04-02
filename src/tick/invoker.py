"""Parallel LLM invocation with timeout — the agent's firing impulse.

Architecture refs: §7.2 (API Timeout), D1 (Threading), D3 (Timeouts).

CORRECT pattern (D1):
  responses = await asyncio.gather(*[invoke_agent(a) for a in active_agents])
  for agent, response in zip(active_agents, responses):
      author_to_sublayer(agent, response)  # single thread

WRONG — segfaults USD:
  await asyncio.gather(*[invoke_and_author(a) for a in active_agents])
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from pxr import Sdf, Usd

from src.agent.loop import AgentState

logger = logging.getLogger(__name__)

# Hard timeout per agent per §7.2
AGENT_TIMEOUT_SECONDS = 30.0

# CFL condition: max tokens per agent per tick (§3.3)
MAX_TOKENS_PER_TICK = 1000


async def invoke_agent_llm(
    agent: AgentState,
    prompt: str,
    llm_callable: Any = None,
) -> str | None:
    """Invoke a single agent's LLM with hard timeout.

    If the LLM call does not return within AGENT_TIMEOUT_SECONDS:
    - Agent misses this tick's composition
    - Returns None (caller should enter agent into forced refractory)

    Args:
        agent: The agent state.
        prompt: The composed prompt for this agent.
        llm_callable: Async callable(prompt, model, max_tokens) → str.
            If None, returns a placeholder response for testing.

    Returns:
        LLM response string, or None on timeout.
    """
    if llm_callable is None:
        # Placeholder for testing — real LLM callable injected at runtime
        return f"[placeholder response for {agent.agent_id}]"

    try:
        response = await asyncio.wait_for(
            llm_callable(prompt, agent.rule.agent_model, MAX_TOKENS_PER_TICK),
            timeout=AGENT_TIMEOUT_SECONDS,
        )
        return str(response)
    except TimeoutError:
        logger.warning("Agent %s timed out after %ss", agent.agent_id, AGENT_TIMEOUT_SECONDS)
        return None


async def invoke_agents_parallel(
    agents: list[AgentState],
    prompts: dict[str, str],
    llm_callable: Any = None,
) -> dict[str, str | None]:
    """Invoke multiple agents' LLMs in parallel (D1 pattern).

    Parallel LLM calls, but USD authoring happens AFTER all calls return
    (single-threaded authoring per D1).

    Args:
        agents: List of active agent states.
        prompts: Dict mapping agent_id → prompt string.
        llm_callable: Async callable for LLM invocation.

    Returns:
        Dict mapping agent_id → response (or None on timeout).
    """
    tasks = []
    agent_ids = []
    for agent in agents:
        prompt = prompts.get(agent.agent_id, "")
        tasks.append(invoke_agent_llm(agent, prompt, llm_callable))
        agent_ids.append(agent.agent_id)

    results = await asyncio.gather(*tasks, return_exceptions=True)

    responses: dict[str, str | None] = {}
    for agent_id, result in zip(agent_ids, results):
        if isinstance(result, BaseException):
            logger.error("Agent %s invocation failed: %s", agent_id, result)
            responses[agent_id] = None
        else:
            responses[agent_id] = result  # type: ignore[assignment]

    return responses


def author_response_to_sublayer(
    stage: Usd.Stage,
    agent: AgentState,
    response: str,
    agent_layer: Sdf.Layer,
) -> None:
    """Write an agent's LLM response to its sublayer (SINGLE THREADED — D1).

    This function must be called sequentially, never in parallel,
    because USD authoring is single-threaded.

    Args:
        stage: The Octavius USD stage.
        agent: The agent state.
        response: The LLM response text.
        agent_layer: The agent's sublayer to author into.
    """
    for target_path in agent.target_paths:
        # Author directly into the agent's sublayer using Sdf API
        # This ensures LIVRPS can resolve which agent's opinion wins
        prim_spec = Sdf.CreatePrimInLayer(agent_layer, target_path)
        if prim_spec:
            # Check if attribute already exists in this layer (re-authoring)
            existing = prim_spec.attributes.get("content")
            if existing:
                existing.default = response
            else:
                attr_spec = Sdf.AttributeSpec(
                    prim_spec, "content", Sdf.ValueTypeNames.String
                )
                if attr_spec:
                    attr_spec.default = response
