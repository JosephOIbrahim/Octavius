"""Crucible tests for the Agent module — the dissipative structure.

Tests cover: cadence, satiety, refractory, concrescence, loop.
Verifies the PHYSICS: attractor basin, submission vs. satiety, refractory lockout.
"""

from __future__ import annotations

from pxr import Sdf

from src.agent.cadence import CadenceState, update_cadence
from src.agent.concrescence import enter_concrescence
from src.agent.loop import create_agent, should_invoke
from src.agent.refractory import enter_refractory, is_refractory, tick_refractory
from src.agent.satiety import AgentStatus, classify_agent_status
from src.grammar.parser import GrammarRule
from src.stage.topology import FOSSIL_RECORD_PATH, create_stage, register_agent


def _make_rule(**overrides) -> GrammarRule:
    defaults = dict(name="test_rule", target_paths=["/octavius/artifact/sec/a"])
    defaults.update(overrides)
    return GrammarRule(**defaults)


# ── Cadence Tests ────────────────────────────────────────────────


class TestCadence:
    def test_initial_state(self):
        c = CadenceState()
        assert c.v == 0.0
        assert c.w == 0.0
        assert c.refractory == 0

    def test_update_with_gain(self):
        c = CadenceState()
        c2 = update_cadence(c, semantic_gain=3, local_gradient=0.5, resolvin_rate=1.0)
        assert c2.v == 3.0
        assert c2.w == 3.0  # 0 + 3 * 1.0

    def test_resolvin_accumulates(self):
        c = CadenceState(w=5.0)
        c2 = update_cadence(c, semantic_gain=2, local_gradient=0.3, resolvin_rate=1.5)
        assert c2.w == 5.0 + 2 * 1.5

    def test_zero_gain_no_resolvin(self):
        c = CadenceState(w=3.0)
        c2 = update_cadence(c, semantic_gain=0, local_gradient=0.5, resolvin_rate=1.0)
        assert c2.v == 0.0
        assert c2.w == 3.0  # No change

    def test_refractory_tick_down(self):
        c = CadenceState(refractory=3)
        c2 = update_cadence(c, semantic_gain=0, local_gradient=0.0, resolvin_rate=1.0)
        assert c2.refractory == 2

    def test_refractory_floors_at_zero(self):
        c = CadenceState(refractory=0)
        c2 = update_cadence(c, semantic_gain=0, local_gradient=0.0, resolvin_rate=1.0)
        assert c2.refractory == 0


# ── Satiety Tests (The Physics) ──────────────────────────────────


class TestSatiety:
    def test_active_gain_and_gradient(self):
        """Semantic Gain > 0, Gradient > 0 → ACTIVE"""
        c = CadenceState()
        assert classify_agent_status(1, 0.5, c) == AgentStatus.ACTIVE

    def test_frustrated_no_gain_but_gradient(self):
        """Semantic Gain = 0, Gradient > 0 → FRUSTRATED (contact inhibition)"""
        c = CadenceState()
        assert classify_agent_status(0, 0.5, c) == AgentStatus.FRUSTRATED

    def test_satiated_no_gain_no_gradient(self):
        """Semantic Gain = 0, Gradient = 0 → SATIATED (epistemic satiety)"""
        c = CadenceState()
        assert classify_agent_status(0, 0.0, c) == AgentStatus.SATIATED

    def test_refractory_overrides_all(self):
        """Refractory period takes priority over all other classifications"""
        c = CadenceState(refractory=2)
        assert classify_agent_status(5, 0.8, c) == AgentStatus.REFRACTORY

    def test_submission_not_satiety(self):
        """CRITICAL: An agent that is merely LOSING does not die.
        Zero gain + positive gradient = frustrated, NOT satiated."""
        c = CadenceState()
        status = classify_agent_status(0, 0.01, c)
        assert status == AgentStatus.FRUSTRATED
        assert status != AgentStatus.SATIATED

    def test_active_even_with_high_gain(self):
        c = CadenceState()
        assert classify_agent_status(100, 0.1, c) == AgentStatus.ACTIVE


# ── Refractory Tests ────────────────────────────────────────────


class TestRefractory:
    def test_enter_refractory(self):
        c = CadenceState()
        c2 = enter_refractory(c, ticks=3)
        assert c2.refractory == 3
        assert is_refractory(c2)

    def test_not_refractory_initially(self):
        c = CadenceState()
        assert not is_refractory(c)

    def test_tick_refractory(self):
        c = CadenceState(refractory=2)
        c2 = tick_refractory(c)
        assert c2.refractory == 1
        assert is_refractory(c2)

    def test_tick_refractory_to_zero(self):
        c = CadenceState(refractory=1)
        c2 = tick_refractory(c)
        assert c2.refractory == 0
        assert not is_refractory(c2)

    def test_tick_refractory_already_zero(self):
        c = CadenceState(refractory=0)
        c2 = tick_refractory(c)
        assert c2.refractory == 0

    def test_enter_refractory_default_ticks(self):
        c = CadenceState()
        c2 = enter_refractory(c)
        assert c2.refractory == 2  # Default per §3.6

    def test_refractory_preserves_other_state(self):
        c = CadenceState(v=5.0, w=10.0, refractory=0)
        c2 = enter_refractory(c, ticks=3)
        assert c2.v == 5.0
        assert c2.w == 10.0


# ── Concrescence Tests ───────────────────────────────────────────


class TestConcrescence:
    def test_marks_agent_as_concrescent(self):
        stage = create_stage()
        layer = register_agent(stage, "agent_01")
        enter_concrescence(stage, "agent_01", layer)

        meta = stage.GetPrimAtPath("/octavius/agents/agent_01/metadata")
        assert meta.GetAttribute("status").Get() == "concrescence"
        assert meta.GetAttribute("lignified").Get() is True

    def test_creates_fossil_record(self):
        stage = create_stage()
        layer = register_agent(stage, "agent_01")
        enter_concrescence(stage, "agent_01", layer)

        fossil = stage.GetPrimAtPath(f"{FOSSIL_RECORD_PATH}/agent_01")
        assert fossil.IsValid()
        assert fossil.GetAttribute("source_agent").Get() == "agent_01"


# ── Loop Tests ───────────────────────────────────────────────────


class TestLoop:
    def test_create_agent(self):
        layer = Sdf.Layer.CreateAnonymous("test_agent")
        rule = _make_rule()
        agent = create_agent("agent_01", rule, layer, ["/octavius/artifact/sec/a"])
        assert agent.agent_id == "agent_01"
        assert agent.status == AgentStatus.ACTIVE
        assert agent.tick_count == 0
        assert agent.layer_id == layer.identifier

    def test_should_invoke_active(self):
        layer = Sdf.Layer.CreateAnonymous("test")
        agent = create_agent("a", _make_rule(), layer, ["/octavius/artifact/sec/a"])
        assert should_invoke(agent)

    def test_should_not_invoke_refractory(self):
        layer = Sdf.Layer.CreateAnonymous("test")
        agent = create_agent("a", _make_rule(), layer, ["/octavius/artifact/sec/a"])
        agent.status = AgentStatus.REFRACTORY
        assert not should_invoke(agent)

    def test_should_not_invoke_concrescence(self):
        layer = Sdf.Layer.CreateAnonymous("test")
        agent = create_agent("a", _make_rule(), layer, ["/octavius/artifact/sec/a"])
        agent.status = AgentStatus.CONCRESCENCE
        assert not should_invoke(agent)

    def test_should_not_invoke_satiated(self):
        layer = Sdf.Layer.CreateAnonymous("test")
        agent = create_agent("a", _make_rule(), layer, ["/octavius/artifact/sec/a"])
        agent.status = AgentStatus.SATIATED
        assert not should_invoke(agent)

    def test_should_invoke_frustrated(self):
        """Frustrated agents ARE invoked — they need to adapt."""
        layer = Sdf.Layer.CreateAnonymous("test")
        agent = create_agent("a", _make_rule(), layer, ["/octavius/artifact/sec/a"])
        agent.status = AgentStatus.FRUSTRATED
        assert should_invoke(agent)
