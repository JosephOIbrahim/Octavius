"""Crucible tests for Immune module — macrophage, decay, tolerance."""

from __future__ import annotations

from pxr import Sdf

from src.agent.loop import create_agent
from src.grammar.parser import GrammarRule
from src.immune.decay import archive_to_fossil_record, find_stale_resolvins
from src.immune.macrophage import (
    detect_bz_oscillation,
    detect_reentrant_limit_cycle,
    record_write,
    reset_history,
    sweep,
)
from src.immune.tolerance import find_expired_tags, is_protected, tag_prim
from src.stage.topology import (
    FOSSIL_RECORD_PATH,
    RESOLVINS_PATH,
    create_stage,
    register_agent,
)


def _make_rule() -> GrammarRule:
    return GrammarRule(name="test_rule", target_paths=["/octavius/artifact/sec/a"])


# ── Macrophage Tests ────────────────────────────────────────────


class TestMacrophage:
    def setup_method(self):
        reset_history()

    def test_detect_reentrant_limit_cycle(self):
        record_write("a1", "/same/path")
        record_write("a1", "/same/path")
        record_write("a1", "/same/path")
        assert detect_reentrant_limit_cycle("a1")

    def test_no_reentrant_with_variety(self):
        record_write("a1", "/path/a")
        record_write("a1", "/path/b")
        record_write("a1", "/path/c")
        assert not detect_reentrant_limit_cycle("a1")

    def test_detect_bz_oscillation(self):
        h1 = ["/path/x", "/path/x"]
        h2 = ["/path/x", "/path/x"]
        assert detect_bz_oscillation(h1, h2, window=4)

    def test_no_bz_different_paths(self):
        h1 = ["/path/a", "/path/a"]
        h2 = ["/path/b", "/path/b"]
        assert not detect_bz_oscillation(h1, h2, window=4)

    def test_sweep_finds_orphans(self):
        stage = create_stage()
        register_agent(stage, "agent_01")
        register_agent(stage, "orphan_agent")

        # Only agent_01 is active
        layer = Sdf.Layer.CreateAnonymous("a1")
        active_agent = create_agent(
            "agent_01", _make_rule(), layer, ["/octavius/artifact/sec/a"]
        )
        report = sweep(stage, [active_agent])
        # orphan_agent should be detected as orphan
        orphan_paths = [p for p in report.orphans_cleaned if "orphan" in p]
        assert len(orphan_paths) > 0

    def test_sweep_empty_is_clean(self):
        stage = create_stage()
        report = sweep(stage, [])
        # No agents registered = no orphans beyond the agents prim itself
        assert report.bz_oscillations == []
        assert report.reentrant_agents == []


# ── Decay Tests ─────────────────────────────────────────────────


class TestDecay:
    def test_find_stale_resolvins(self):
        stage = create_stage()
        # Create a resolvin with old tick
        path = f"{RESOLVINS_PATH}/old_resolvin"
        stage.DefinePrim(path)
        prim = stage.GetPrimAtPath(path)
        prim.CreateAttribute("tick", Sdf.ValueTypeNames.Int).Set(0)

        stale = find_stale_resolvins(stage, current_tick=15, max_age_ticks=10)
        assert path in stale

    def test_fresh_resolvin_not_stale(self):
        stage = create_stage()
        path = f"{RESOLVINS_PATH}/fresh"
        stage.DefinePrim(path)
        prim = stage.GetPrimAtPath(path)
        prim.CreateAttribute("tick", Sdf.ValueTypeNames.Int).Set(10)

        stale = find_stale_resolvins(stage, current_tick=15, max_age_ticks=10)
        assert path not in stale

    def test_archive_to_fossil_record(self):
        stage = create_stage()
        fossil_path = archive_to_fossil_record(stage, "/octavius/resolvins/old", "archive_01")
        assert fossil_path == f"{FOSSIL_RECORD_PATH}/archive_01"
        prim = stage.GetPrimAtPath(fossil_path)
        assert prim.IsValid()
        assert prim.GetAttribute("archived").Get() is True


# ── Tolerance Tests ──────────────────────────────────────────────


class TestTolerance:
    def test_tag_and_check_protected(self):
        stage = create_stage()
        tag_prim(stage, "/octavius/artifact/sec/a", "agent_01", ttl_ticks=5, current_tick=0)
        assert is_protected(stage, "/octavius/artifact/sec/a", current_tick=3)

    def test_expired_tag_not_protected(self):
        stage = create_stage()
        tag_prim(stage, "/octavius/artifact/sec/a", "agent_01", ttl_ticks=5, current_tick=0)
        assert not is_protected(stage, "/octavius/artifact/sec/a", current_tick=10)

    def test_untagged_not_protected(self):
        stage = create_stage()
        assert not is_protected(stage, "/octavius/artifact/sec/a", current_tick=0)

    def test_find_expired_tags(self):
        stage = create_stage()
        tag_prim(stage, "/octavius/artifact/sec/a", "a1", ttl_ticks=3, current_tick=0)
        tag_prim(stage, "/octavius/artifact/sec/b", "a2", ttl_ticks=10, current_tick=0)

        expired = find_expired_tags(stage, current_tick=5)
        assert len(expired) == 1  # Only sec/a expired
