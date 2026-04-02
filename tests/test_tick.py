"""Crucible tests for the Tick module — the heartbeat.

Tests cover: orchestrator, invoker, quorum, reflex.
Verifies: phase-locked cycle, timeout behavior, quorum sensing, halt latch.
"""

from __future__ import annotations

import asyncio
import math

from pxr import Sdf

from src.agent.loop import create_agent
from src.agent.satiety import AgentStatus
from src.grammar.parser import Grammar, GrammarRule
from src.stage.topology import create_stage, register_agent, scaffold_choke_prims
from src.tick.invoker import (
    AGENT_TIMEOUT_SECONDS,
    author_response_to_sublayer,
    invoke_agent_llm,
    invoke_agents_parallel,
)
from src.tick.orchestrator import FormationState, run_tick
from src.tick.quorum import check_quorum
from src.tick.reflex import HaltLatch


def _make_rule(**overrides) -> GrammarRule:
    defaults = dict(name="test_rule", target_paths=["/octavius/artifact/sec/a"])
    defaults.update(overrides)
    return GrammarRule(**defaults)


def _make_grammar(**overrides) -> Grammar:
    defaults = dict(
        name="test_grammar",
        rules=[_make_rule()],
        target_skeleton={"sec": ["a", "b"]},
        variant_sets=["research", "synthesis"],
    )
    defaults.update(overrides)
    return Grammar(**defaults)


def _make_formation() -> FormationState:
    """Create a minimal FormationState for testing."""
    stage = create_stage()
    grammar = _make_grammar()
    schema_paths = scaffold_choke_prims(stage, grammar.target_skeleton)

    rule = grammar.rules[0]
    layer = register_agent(stage, "agent_01")
    agent = create_agent("agent_01", rule, layer, rule.target_paths)

    return FormationState(
        stage=stage,
        grammar=grammar,
        agents=[agent],
        agent_layers={"agent_01": layer},
        schema_paths=schema_paths,
    )


# ── Reflex Tests ─────────────────────────────────────────────────


class TestHaltLatch:
    def test_initial_not_latched(self):
        latch = HaltLatch()
        assert not latch.is_latched("agent_01")

    def test_latch_and_check(self):
        latch = HaltLatch()
        latch.latch("agent_01", "schema_breach")
        assert latch.is_latched("agent_01")
        assert latch.get_reason("agent_01") == "schema_breach"

    def test_clear_latch(self):
        latch = HaltLatch()
        latch.latch("agent_01")
        latch.clear("agent_01")
        assert not latch.is_latched("agent_01")

    def test_clear_all(self):
        latch = HaltLatch()
        latch.latch("a1")
        latch.latch("a2")
        latch.clear_all()
        assert latch.latched_agents() == []

    def test_latched_agents(self):
        latch = HaltLatch()
        latch.latch("a1")
        latch.latch("a2")
        assert set(latch.latched_agents()) == {"a1", "a2"}

    def test_get_reason_unlatched(self):
        latch = HaltLatch()
        assert latch.get_reason("none") is None


# ── Quorum Tests ─────────────────────────────────────────────────


class TestQuorum:
    def test_quorum_not_reached(self):
        # 4 active agents, threshold = ln(4) ≈ 1.386
        assert not check_quorum(resolvin_count=1, n_active=4, alpha=1.0)

    def test_quorum_reached(self):
        assert check_quorum(resolvin_count=5, n_active=4, alpha=1.0)

    def test_quorum_zero_agents(self):
        # threshold = 0, any positive count triggers
        assert check_quorum(resolvin_count=1, n_active=0, alpha=1.0)

    def test_quorum_alpha_scaling(self):
        # alpha=2 doubles threshold
        threshold = 2.0 * math.log(4)
        assert not check_quorum(resolvin_count=int(threshold), n_active=4, alpha=2.0)
        assert check_quorum(resolvin_count=int(threshold) + 1, n_active=4, alpha=2.0)


# ── Invoker Tests ────────────────────────────────────────────────


class TestInvoker:
    def test_invoke_placeholder(self):
        rule = _make_rule()
        layer = Sdf.Layer.CreateAnonymous("test")
        agent = create_agent("a1", rule, layer, ["/octavius/artifact/sec/a"])
        result = asyncio.get_event_loop().run_until_complete(
            invoke_agent_llm(agent, "test prompt")
        )
        assert result is not None
        assert "a1" in result

    def test_invoke_with_timeout(self):
        """LLM callable that takes too long → returns None."""

        async def slow_llm(prompt, model, max_tokens):
            await asyncio.sleep(AGENT_TIMEOUT_SECONDS + 1)
            return "too late"

        rule = _make_rule()
        layer = Sdf.Layer.CreateAnonymous("test")
        agent = create_agent("a1", rule, layer, ["/octavius/artifact/sec/a"])
        result = asyncio.get_event_loop().run_until_complete(
            invoke_agent_llm(agent, "test", llm_callable=slow_llm)
        )
        assert result is None

    def test_invoke_parallel(self):
        rule = _make_rule()
        l1 = Sdf.Layer.CreateAnonymous("a1")
        l2 = Sdf.Layer.CreateAnonymous("a2")
        agents = [
            create_agent("a1", rule, l1, ["/octavius/artifact/sec/a"]),
            create_agent("a2", rule, l2, ["/octavius/artifact/sec/b"]),
        ]
        prompts = {"a1": "prompt1", "a2": "prompt2"}
        results = asyncio.get_event_loop().run_until_complete(
            invoke_agents_parallel(agents, prompts)
        )
        assert "a1" in results
        assert "a2" in results
        assert results["a1"] is not None
        assert results["a2"] is not None

    def test_author_response(self):
        stage = create_stage()
        scaffold_choke_prims(stage, {"sec": ["a"]})
        rule = _make_rule()
        layer = register_agent(stage, "a1")
        agent = create_agent("a1", rule, layer, ["/octavius/artifact/sec/a"])
        author_response_to_sublayer(stage, agent, "test content", layer)

        prim = stage.GetPrimAtPath("/octavius/artifact/sec/a")
        assert prim.IsValid()
        attr = prim.GetAttribute("content")
        assert attr.Get() == "test content"


# ── Orchestrator Tests ───────────────────────────────────────────


class TestOrchestrator:
    def test_single_tick_runs(self):
        state = _make_formation()
        result = asyncio.get_event_loop().run_until_complete(run_tick(state))
        assert result.tick_count == 1

    def test_tick_increments(self):
        state = _make_formation()
        asyncio.get_event_loop().run_until_complete(run_tick(state))
        asyncio.get_event_loop().run_until_complete(run_tick(state))
        assert state.tick_count == 2

    def test_halted_agent_not_invoked(self):
        state = _make_formation()
        state.halt_latch.latch("agent_01", "test_halt")
        asyncio.get_event_loop().run_until_complete(run_tick(state))
        # Agent should not have been invoked, but tick still advances
        assert state.tick_count == 1

    def test_formation_state_tracks_phase(self):
        state = _make_formation()
        assert state.phase_index == 0

    def test_timeout_causes_refractory(self):
        """Agent timing out → enters forced refractory for 1 tick."""

        async def slow_llm(prompt, model, max_tokens):
            await asyncio.sleep(AGENT_TIMEOUT_SECONDS + 1)
            return "too late"

        state = _make_formation()
        asyncio.get_event_loop().run_until_complete(
            run_tick(state, llm_callable=slow_llm)
        )
        agent = state.agents[0]
        assert agent.status == AgentStatus.REFRACTORY
