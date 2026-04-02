"""Phase-locked tick cycle — the heartbeat of Octavius.

Architecture ref: §7.1 (Phase-Locked Tick Cycle).

TICK t:
  1. COMPOSE     2. MEASURE    3. DISTRIBUTE   4. INVOKE    5. COLLECT
  6. AUTHOR      7. EVALUATE   8. IMMUNE       9. QUORUM   10. ADVANCE
"""

from __future__ import annotations

import logging
from typing import Any

from pxr import Sdf, Usd

from src.llm.prompt_builder import build_agent_prompt
from src.agent.cadence import update_cadence
from src.agent.concrescence import enter_concrescence
from src.agent.loop import AgentState, should_invoke
from src.agent.refractory import enter_refractory
from src.agent.satiety import AgentStatus, classify_agent_status
from src.grammar.parser import Grammar
from src.grammar.transform import advance_phase
from src.stage.composer import compose_stage, get_composed_prim_paths
from src.stage.gradient import compute_gradient, compute_local_gradient
from src.stage.lod_mask import compute_lod_assignments, filter_stage_for_agent
from src.stage.semantic_gain import compute_semantic_gain
from src.tick.invoker import author_response_to_sublayer, invoke_agents_parallel
from src.tick.quorum import check_quorum
from src.tick.reflex import HaltLatch

logger = logging.getLogger(__name__)


class FormationState:
    """Mutable state of an active formation (one grammar execution)."""

    def __init__(
        self,
        stage: Usd.Stage,
        grammar: Grammar,
        agents: list[AgentState],
        agent_layers: dict[str, Sdf.Layer],
        schema_paths: list[str],
    ) -> None:
        self.stage = stage
        self.grammar = grammar
        self.agents = agents
        self.agent_layers = agent_layers
        self.schema_paths = schema_paths
        self.tick_count = 0
        self.phase_index = 0
        self.total_resolvins = 0
        self.halt_latch = HaltLatch()
        self.completed = False

    @property
    def active_agents(self) -> list[AgentState]:
        return [a for a in self.agents if should_invoke(a)]

    @property
    def n_active(self) -> int:
        return len(self.active_agents)


async def run_tick(
    state: FormationState,
    llm_callable: Any = None,
    immune_callable: Any = None,
) -> FormationState:
    """Execute one complete phase-locked tick cycle.

    Args:
        state: Current formation state.
        llm_callable: Async callable for LLM invocation. None for placeholder.
        immune_callable: Callable(stage, agents) for macrophage sweep. None to skip.

    Returns:
        Updated FormationState after tick completion.
    """
    # 1. COMPOSE — recompose stage via LIVRPS
    compose_stage(state.stage)

    # 2. MEASURE — compute gradient and semantic gain
    global_gradient = compute_gradient(state.stage, state.schema_paths)
    all_artifact_paths = get_composed_prim_paths(state.stage)

    # Check absorbing state
    if global_gradient == 0.0 and state.n_active == 0:
        state.completed = True
        logger.info("Tick %d: Absorbing state reached. Formation complete.", state.tick_count)
        return state

    # Get invocable agents (not refractory, not concrescent, not halted)
    invocable = [
        a for a in state.active_agents
        if not state.halt_latch.is_latched(a.agent_id)
    ]
    logger.info("Tick %d: %d invocable agents of %d total, gradient=%.3f", state.tick_count, len(invocable), len(state.agents), global_gradient)

    # 3. DISTRIBUTE — build per-agent prompts with LOD-filtered composed state
    prompts: dict[str, str] = {}
    for agent in invocable:
        lod = compute_lod_assignments(agent.target_paths, all_artifact_paths)
        filtered = filter_stage_for_agent(state.stage, lod)
        local_grad = compute_local_gradient(
            state.stage, state.schema_paths, agent.target_paths
        )
        prompts[agent.agent_id] = build_agent_prompt(
            agent=agent,
            global_gradient=global_gradient,
            local_gradient=local_grad,
            filtered_stage_views=filtered,
            tick=state.tick_count,
            task_description=state.grammar.name.replace("_", " ").title(),
        )

    # 4-5. INVOKE + COLLECT — parallel LLM calls with timeout
    responses: dict[str, str | None] = {}
    if invocable:
        responses = await invoke_agents_parallel(invocable, prompts, llm_callable)

    # 6. AUTHOR — write responses to sublayers (SINGLE THREADED — D1)
    for agent in invocable:
        response = responses.get(agent.agent_id)
        if response is None:
            # Timeout → forced refractory (D3)
            agent.cadence = enter_refractory(agent.cadence, ticks=1)
            agent.status = AgentStatus.REFRACTORY
            logger.warning(
                "Tick %d: Agent %s timed out → refractory",
                state.tick_count, agent.agent_id,
            )
            continue

        layer = state.agent_layers.get(agent.agent_id)
        if layer:
            author_response_to_sublayer(state.stage, agent, response, layer)

    # Recompose after authoring
    compose_stage(state.stage)

    # 7. EVALUATE — cadence check per agent
    for agent in state.agents:
        if agent.status == AgentStatus.CONCRESCENCE:
            continue

        if agent.status == AgentStatus.REFRACTORY:
            continue

        layer = state.agent_layers.get(agent.agent_id)
        if not layer:
            continue

        gain = compute_semantic_gain(state.stage, layer, agent.target_paths)
        local_grad = compute_local_gradient(
            state.stage, state.schema_paths, agent.target_paths
        )

        # Update cadence (Rulkov Map tick)
        agent.cadence = update_cadence(
            agent.cadence, gain, local_grad, agent.rule.resolvin_rate
        )

        # Classify status
        new_status = classify_agent_status(gain, local_grad, agent.cadence)

        # Handle status transitions
        if new_status == AgentStatus.FRUSTRATED:
            # D4: Frustration = refractory + retry (V1)
            agent.cadence = enter_refractory(agent.cadence, agent.rule.refractory_ticks)
            agent.status = AgentStatus.REFRACTORY
        elif new_status == AgentStatus.SATIATED:
            agent.status = AgentStatus.CONCRESCENCE
            enter_concrescence(state.stage, agent.agent_id, layer)
            logger.info("Tick %d: Agent %s → concrescence", state.tick_count, agent.agent_id)
        else:
            agent.status = new_status

        # Accumulate resolvins
        state.total_resolvins += int(agent.cadence.v * agent.rule.resolvin_rate)
        agent.tick_count += 1

    # 8. IMMUNE — macrophage sweep (zero API calls)
    if immune_callable is not None:
        immune_callable(state.stage, state.agents)

    # 9. QUORUM — check resolvin concentration for formation transform
    alpha = float(state.grammar.parameters.get("alpha", 1.0))
    if check_quorum(state.total_resolvins, state.n_active, alpha):
        new_phase = advance_phase(state.grammar, state.phase_index)
        if new_phase is not None:
            state.phase_index = new_phase
            logger.info(
                "Tick %d: Quorum reached. Phase → %s",
                state.tick_count,
                state.grammar.variant_sets[new_phase]
                if new_phase < len(state.grammar.variant_sets)
                else "exhausted",
            )
        else:
            logger.info("Tick %d: All phases exhausted.", state.tick_count)

    # 10. ADVANCE
    state.tick_count += 1

    # Check if all agents are done
    if all(a.status in (AgentStatus.CONCRESCENCE,) for a in state.agents):
        state.completed = True
        logger.info("Tick %d: All agents concrescent. Formation complete.", state.tick_count)

    return state


async def run_formation(
    state: FormationState,
    max_ticks: int = 50,
    llm_callable: Any = None,
    immune_callable: Any = None,
) -> FormationState:
    """Run the full formation until completion or max ticks.

    Args:
        state: Initial formation state.
        max_ticks: Safety limit on tick count.
        llm_callable: Async callable for LLM invocation.
        immune_callable: Callable for macrophage sweep.

    Returns:
        Final FormationState.
    """
    while not state.completed and state.tick_count < max_ticks:
        state = await run_tick(state, llm_callable, immune_callable)

    if not state.completed:
        logger.warning("Formation hit max_ticks (%d) without completing.", max_ticks)

    return state
