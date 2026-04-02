"""Crucible tests for Resolvin module — emitter and sensor."""

from __future__ import annotations

from src.resolvin.emitter import emit_resolvin
from src.resolvin.sensor import count_resolvins, get_agent_resolvins, measure_concentration
from src.stage.topology import create_stage


class TestEmitter:
    def test_emit_creates_prim(self):
        stage = create_stage()
        path = emit_resolvin(stage, "a1", tick=0, gain=1.0, resolvin_rate=1.0)
        assert path is not None
        prim = stage.GetPrimAtPath(path)
        assert prim.IsValid()
        assert prim.GetAttribute("agent_id").Get() == "a1"
        assert prim.GetAttribute("tick").Get() == 0

    def test_emit_zero_gain_returns_none(self):
        stage = create_stage()
        path = emit_resolvin(stage, "a1", tick=0, gain=0.0, resolvin_rate=1.0)
        assert path is None

    def test_emit_amount_proportional(self):
        stage = create_stage()
        path = emit_resolvin(stage, "a1", tick=0, gain=3.0, resolvin_rate=2.0)
        assert path is not None
        prim = stage.GetPrimAtPath(path)
        assert abs(prim.GetAttribute("amount").Get() - 6.0) < 1e-6


class TestSensor:
    def test_count_empty(self):
        stage = create_stage()
        assert count_resolvins(stage) == 0

    def test_count_after_emit(self):
        stage = create_stage()
        emit_resolvin(stage, "a1", 0, 1.0, 1.0)
        emit_resolvin(stage, "a2", 0, 1.0, 1.0)
        assert count_resolvins(stage) == 2

    def test_measure_concentration(self):
        stage = create_stage()
        emit_resolvin(stage, "a1", 0, 2.0, 1.5)  # amount = 3.0
        emit_resolvin(stage, "a2", 1, 1.0, 2.0)  # amount = 2.0
        total = measure_concentration(stage)
        assert abs(total - 5.0) < 1e-6

    def test_get_agent_resolvins(self):
        stage = create_stage()
        emit_resolvin(stage, "a1", 0, 1.0, 1.0)
        emit_resolvin(stage, "a1", 1, 1.0, 1.0)
        emit_resolvin(stage, "a2", 0, 1.0, 1.0)
        assert get_agent_resolvins(stage, "a1") == 2
        assert get_agent_resolvins(stage, "a2") == 1
        assert get_agent_resolvins(stage, "a3") == 0
