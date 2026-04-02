"""Crucible tests for the Stage module — the thermodynamic chamber foundation.

Tests cover: topology, composer, gradient, semantic_gain, lod_mask, temperature.
Categories: happy path, error path, boundary conditions, state transitions.
"""

from __future__ import annotations

from pxr import Sdf

from src.stage.composer import (
    add_sublayer,
    compose_stage,
    get_composed_prim_paths,
    get_sublayer_stack,
)
from src.stage.gradient import compute_gradient, compute_local_gradient
from src.stage.lod_mask import LODLevel, compute_lod_assignments, filter_stage_for_agent
from src.stage.semantic_gain import compute_gain_ratio, compute_semantic_gain
from src.stage.temperature import compute_temperature, compute_temperature_map
from src.stage.topology import (
    AGENTS_PATH,
    ARTIFACT_PATH,
    IMMUNE_PATH,
    INTENT_PATH,
    ROOT_PATH,
    create_stage,
    get_agent_prim_path,
    register_agent,
    scaffold_choke_prims,
)

# ── Topology Tests ───────────────────────────────────────────────


class TestCreateStage:
    def test_creates_root_prim(self):
        stage = create_stage()
        assert stage.GetPrimAtPath(ROOT_PATH).IsValid()

    def test_creates_all_top_level_prims(self):
        stage = create_stage()
        for path in [
            INTENT_PATH,
            ARTIFACT_PATH,
            AGENTS_PATH,
            "/octavius/resolvins",
            "/octavius/grammar",
            IMMUNE_PATH,
            "/octavius/fossil_record",
        ]:
            assert stage.GetPrimAtPath(path).IsValid(), f"Missing prim: {path}"

    def test_creates_intent_subprims(self):
        stage = create_stage()
        for sub in ["task", "schema", "success_criteria", "is_limit_cycle"]:
            path = f"{INTENT_PATH}/{sub}"
            assert stage.GetPrimAtPath(path).IsValid(), f"Missing intent sub: {path}"

    def test_creates_immune_subprims(self):
        stage = create_stage()
        for sub in ["macrophage_log", "lymph_node", "tolerance_tags"]:
            path = f"{IMMUNE_PATH}/{sub}"
            assert stage.GetPrimAtPath(path).IsValid(), f"Missing immune sub: {path}"

    def test_in_memory_stage_has_no_file(self):
        stage = create_stage()
        root = stage.GetRootLayer()
        assert root.anonymous


class TestScaffoldChokePrims:
    def test_creates_sections_and_subsections(self):
        stage = create_stage()
        skeleton = {"prior_art": ["domain_a", "domain_b"], "claims": ["independent"]}
        paths = scaffold_choke_prims(stage, skeleton)

        assert f"{ARTIFACT_PATH}/prior_art" in paths
        assert f"{ARTIFACT_PATH}/prior_art/domain_a" in paths
        assert f"{ARTIFACT_PATH}/prior_art/domain_b" in paths
        assert f"{ARTIFACT_PATH}/claims" in paths
        assert f"{ARTIFACT_PATH}/claims/independent" in paths
        assert len(paths) == 5

    def test_empty_skeleton_returns_empty(self):
        stage = create_stage()
        paths = scaffold_choke_prims(stage, {})
        assert paths == []

    def test_section_with_no_subsections(self):
        stage = create_stage()
        paths = scaffold_choke_prims(stage, {"flat_section": []})
        assert paths == [f"{ARTIFACT_PATH}/flat_section"]

    def test_prims_are_valid_after_scaffold(self):
        stage = create_stage()
        skeleton = {"sec": ["a", "b"]}
        paths = scaffold_choke_prims(stage, skeleton)
        for p in paths:
            assert stage.GetPrimAtPath(p).IsValid()


class TestRegisterAgent:
    def test_creates_agent_prim(self):
        stage = create_stage()
        register_agent(stage, "agent_01")
        agent_prim = stage.GetPrimAtPath(f"{AGENTS_PATH}/agent_01")
        assert agent_prim.IsValid()

    def test_creates_agent_subprims(self):
        stage = create_stage()
        register_agent(stage, "agent_01")
        for sub in ["state", "plasmids", "metadata"]:
            path = f"{AGENTS_PATH}/agent_01/{sub}"
            assert stage.GetPrimAtPath(path).IsValid()

    def test_returns_anonymous_layer(self):
        stage = create_stage()
        layer = register_agent(stage, "agent_01")
        assert isinstance(layer, Sdf.Layer)
        assert layer.anonymous

    def test_layer_added_to_sublayer_stack(self):
        stage = create_stage()
        layer = register_agent(stage, "agent_01")
        root = stage.GetRootLayer()
        assert layer.identifier in root.subLayerPaths

    def test_multiple_agents_independent(self):
        stage = create_stage()
        l1 = register_agent(stage, "agent_01")
        l2 = register_agent(stage, "agent_02")
        assert l1.identifier != l2.identifier
        assert stage.GetPrimAtPath(f"{AGENTS_PATH}/agent_01").IsValid()
        assert stage.GetPrimAtPath(f"{AGENTS_PATH}/agent_02").IsValid()


class TestGetAgentPrimPath:
    def test_canonical_path(self):
        assert get_agent_prim_path("foo") == "/octavius/agents/foo"


# ── Composer Tests ───────────────────────────────────────────────


class TestComposer:
    def test_add_sublayer_appends_by_default(self):
        stage = create_stage()
        layer = Sdf.Layer.CreateAnonymous("test")
        add_sublayer(stage, layer)
        root = stage.GetRootLayer()
        assert layer.identifier in root.subLayerPaths

    def test_add_sublayer_at_position_zero(self):
        stage = create_stage()
        l1 = Sdf.Layer.CreateAnonymous("first")
        l2 = Sdf.Layer.CreateAnonymous("second")
        add_sublayer(stage, l1)
        add_sublayer(stage, l2, position=0)
        root = stage.GetRootLayer()
        paths = list(root.subLayerPaths)
        assert paths[0] == l2.identifier
        assert paths[1] == l1.identifier

    def test_get_sublayer_stack(self):
        stage = create_stage()
        l1 = Sdf.Layer.CreateAnonymous("a")
        l2 = Sdf.Layer.CreateAnonymous("b")
        add_sublayer(stage, l1)
        add_sublayer(stage, l2)
        stack = get_sublayer_stack(stage)
        assert len(stack) == 2

    def test_get_composed_prim_paths(self):
        stage = create_stage()
        scaffold_choke_prims(stage, {"sec": ["a", "b"]})
        paths = get_composed_prim_paths(stage)
        assert f"{ARTIFACT_PATH}" in paths
        assert f"{ARTIFACT_PATH}/sec" in paths
        assert f"{ARTIFACT_PATH}/sec/a" in paths

    def test_get_composed_prim_paths_invalid_root(self):
        stage = create_stage()
        paths = get_composed_prim_paths(stage, root="/nonexistent")
        assert paths == []

    def test_compose_stage_does_not_crash(self):
        stage = create_stage()
        compose_stage(stage)  # Should not raise


# ── Gradient Tests ───────────────────────────────────────────────


class TestGradient:
    def test_fully_unpopulated_returns_1(self):
        stage = create_stage()
        skeleton = {"s": ["a", "b"]}
        paths = scaffold_choke_prims(stage, skeleton)
        g = compute_gradient(stage, paths)
        assert g == 1.0

    def test_fully_populated_returns_0(self):
        stage = create_stage()
        skeleton = {"s": ["a"]}
        paths = scaffold_choke_prims(stage, skeleton)
        # Populate every prim with an authored attribute
        for p in paths:
            prim = stage.GetPrimAtPath(p)
            prim.CreateAttribute("content", Sdf.ValueTypeNames.String).Set("done")
        g = compute_gradient(stage, paths)
        assert g == 0.0

    def test_partial_population(self):
        stage = create_stage()
        skeleton = {"s": ["a", "b"]}
        paths = scaffold_choke_prims(stage, skeleton)
        # Populate only the first leaf
        prim = stage.GetPrimAtPath(paths[-1])  # last leaf
        prim.CreateAttribute("content", Sdf.ValueTypeNames.String).Set("data")
        g = compute_gradient(stage, paths)
        assert 0.0 < g < 1.0

    def test_empty_schema_returns_0(self):
        stage = create_stage()
        assert compute_gradient(stage, []) == 0.0

    def test_local_gradient_filters_to_agent_paths(self):
        stage = create_stage()
        skeleton = {"s": ["a", "b", "c"]}
        all_paths = scaffold_choke_prims(stage, skeleton)
        agent_paths = [p for p in all_paths if p.endswith("/a")]
        # Agent's paths are unpopulated
        g = compute_local_gradient(stage, all_paths, agent_paths)
        assert g == 1.0

    def test_local_gradient_empty_agent_paths(self):
        stage = create_stage()
        assert compute_local_gradient(stage, [], []) == 0.0


# ── Semantic Gain Tests ──────────────────────────────────────────


class TestSemanticGain:
    def test_gain_zero_when_no_authored_attributes(self):
        stage = create_stage()
        layer = register_agent(stage, "agent_01")
        paths = scaffold_choke_prims(stage, {"s": ["a"]})
        gain = compute_semantic_gain(stage, layer, paths)
        assert gain == 0

    def test_gain_ratio_empty_paths(self):
        stage = create_stage()
        layer = register_agent(stage, "agent_01")
        assert compute_gain_ratio(stage, layer, []) == 0.0

    def test_gain_for_invalid_path(self):
        stage = create_stage()
        layer = register_agent(stage, "agent_01")
        gain = compute_semantic_gain(stage, layer, ["/nonexistent"])
        assert gain == 0


# ── LOD Mask Tests ───────────────────────────────────────────────


class TestLODMask:
    def test_agent_targets_get_full_lod(self):
        agent_paths = ["/octavius/artifact/s/a"]
        all_paths = ["/octavius/artifact/s/a", "/octavius/artifact/s/b"]
        assignments = compute_lod_assignments(agent_paths, all_paths)
        assert assignments["/octavius/artifact/s/a"] == LODLevel.FULL

    def test_siblings_get_full_lod(self):
        agent_paths = ["/octavius/artifact/s/a"]
        all_paths = ["/octavius/artifact/s/a", "/octavius/artifact/s/b"]
        assignments = compute_lod_assignments(agent_paths, all_paths)
        # Siblings are 2 hops apart but share a parent — distance = 2
        # With max_hops=2, this should be SCHEMA
        assert assignments["/octavius/artifact/s/b"] in (LODLevel.FULL, LODLevel.SCHEMA)

    def test_distant_paths_get_summary(self):
        agent_paths = ["/octavius/artifact/a/x"]
        all_paths = ["/octavius/artifact/a/x", "/octavius/artifact/b/c/d/e"]
        assignments = compute_lod_assignments(agent_paths, all_paths, max_hops=2)
        assert assignments["/octavius/artifact/b/c/d/e"] == LODLevel.SUMMARY

    def test_empty_agent_paths_all_summary(self):
        all_paths = ["/octavius/artifact/a"]
        assignments = compute_lod_assignments([], all_paths)
        assert assignments["/octavius/artifact/a"] == LODLevel.SUMMARY

    def test_filter_stage_produces_strings(self):
        stage = create_stage()
        scaffold_choke_prims(stage, {"s": ["a"]})
        assignments = {
            "/octavius/artifact/s": LODLevel.FULL,
            "/octavius/artifact/s/a": LODLevel.SCHEMA,
        }
        filtered = filter_stage_for_agent(stage, assignments)
        assert "/octavius/artifact/s" in filtered
        assert isinstance(filtered["/octavius/artifact/s"], str)

    def test_filter_invalid_prim(self):
        stage = create_stage()
        assignments = {"/nonexistent": LODLevel.FULL}
        filtered = filter_stage_for_agent(stage, assignments)
        assert filtered["/nonexistent"] == "<not defined>"


# ── Temperature Tests ────────────────────────────────────────────


class TestTemperature:
    def test_single_layer_temperature_1(self):
        stage = create_stage()
        scaffold_choke_prims(stage, {"s": ["a"]})
        temp = compute_temperature(stage, "/octavius/artifact/s/a")
        # Root layer defined this prim → temperature >= 1
        assert temp >= 1

    def test_invalid_path_temperature_0(self):
        stage = create_stage()
        assert compute_temperature(stage, "/nonexistent") == 0

    def test_temperature_map(self):
        stage = create_stage()
        paths = scaffold_choke_prims(stage, {"s": ["a", "b"]})
        temp_map = compute_temperature_map(stage, paths)
        assert len(temp_map) == len(paths)
        for p in paths:
            assert p in temp_map
            assert isinstance(temp_map[p], int)

    def test_competing_sublayers_increase_temperature(self):
        stage = create_stage()
        paths = scaffold_choke_prims(stage, {"s": ["a"]})
        target = paths[-1]  # /octavius/artifact/s/a

        base_temp = compute_temperature(stage, target)

        # Add an agent sublayer that also defines this prim
        agent_layer = Sdf.Layer.CreateAnonymous("competitor")
        Sdf.CreatePrimInLayer(agent_layer, target)
        root = stage.GetRootLayer()
        root.subLayerPaths.append(agent_layer.identifier)

        new_temp = compute_temperature(stage, target)
        assert new_temp > base_temp
