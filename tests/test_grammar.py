"""Crucible tests for the Grammar module — the L-system engine.

Tests cover: parser, evaluator, skeleton, transform, USDA loading.
"""

from __future__ import annotations

import math
import os

from pxr import Sdf

from src.grammar.evaluator import evaluate_axiom
from src.grammar.parser import (
    Grammar,
    GrammarRule,
    parse_grammar_from_stage,
    parse_grammar_from_usda,
)
from src.grammar.skeleton import generate_skeleton
from src.grammar.transform import advance_phase, get_current_phase, get_quorum_threshold
from src.stage.topology import ARTIFACT_PATH, GRAMMAR_PATH, create_stage


def _make_grammar(**overrides) -> Grammar:
    """Helper to create a Grammar with sensible defaults."""
    defaults = dict(
        name="test_grammar",
        axiom="decompose",
        growth_mode="determinate",
        rules=[
            GrammarRule(
                name="researcher",
                condition="decompose",
                branching=2,
                target_paths=["/octavius/artifact/sec/a"],
            ),
            GrammarRule(
                name="writer",
                condition="decompose",
                branching=1,
                target_paths=["/octavius/artifact/sec/b"],
            ),
        ],
        target_skeleton={"sec": ["a", "b"]},
        variant_sets=["research", "synthesis", "review"],
    )
    defaults.update(overrides)
    return Grammar(**defaults)


# ── Parser Tests ─────────────────────────────────────────────────


class TestGrammarModel:
    def test_grammar_defaults(self):
        g = Grammar(name="test")
        assert g.axiom == "decompose"
        assert g.growth_mode == "determinate"
        assert g.rules == []

    def test_rule_defaults(self):
        r = GrammarRule(name="test_rule")
        assert r.branching == 1
        assert r.agent_model == "sonnet"
        assert r.refractory_ticks == 2
        assert r.max_ticks == 20


class TestParseGrammarFromStage:
    def test_parse_well_formed_grammar(self):
        stage = create_stage()
        # Create grammar structure on stage
        gpath = f"{GRAMMAR_PATH}/my_grammar"
        stage.DefinePrim(gpath)
        prim = stage.GetPrimAtPath(gpath)
        prim.CreateAttribute("axiom", Sdf.ValueTypeNames.String).Set("decompose")
        prim.CreateAttribute("growth_mode", Sdf.ValueTypeNames.String).Set("determinate")

        # Add a rule
        rules_path = f"{gpath}/rules"
        stage.DefinePrim(rules_path)
        rule_path = f"{rules_path}/test_rule"
        stage.DefinePrim(rule_path)
        rule_prim = stage.GetPrimAtPath(rule_path)
        rule_prim.CreateAttribute("condition", Sdf.ValueTypeNames.String).Set("decompose")
        rule_prim.CreateAttribute("branching", Sdf.ValueTypeNames.Int).Set(3)
        rule_prim.CreateAttribute("agent_model", Sdf.ValueTypeNames.String).Set("opus")

        grammar = parse_grammar_from_stage(stage, "my_grammar")
        assert grammar.name == "my_grammar"
        assert grammar.axiom == "decompose"
        assert len(grammar.rules) == 1
        assert grammar.rules[0].branching == 3
        assert grammar.rules[0].agent_model == "opus"

    def test_parse_missing_grammar_raises(self):
        stage = create_stage()
        try:
            parse_grammar_from_stage(stage, "nonexistent")
            assert False, "Should have raised ValueError"
        except ValueError:
            pass

    def test_parse_with_target_skeleton(self):
        stage = create_stage()
        gpath = f"{GRAMMAR_PATH}/skel_grammar"
        stage.DefinePrim(gpath)
        # Build skeleton structure
        skel_path = f"{gpath}/target_skeleton"
        stage.DefinePrim(skel_path)
        stage.DefinePrim(f"{skel_path}/section_a")
        stage.DefinePrim(f"{skel_path}/section_a/sub_1")
        stage.DefinePrim(f"{skel_path}/section_a/sub_2")

        grammar = parse_grammar_from_stage(stage, "skel_grammar")
        assert "section_a" in grammar.target_skeleton
        assert "sub_1" in grammar.target_skeleton["section_a"]
        assert "sub_2" in grammar.target_skeleton["section_a"]


class TestParseGrammarFromUsda:
    def test_parse_patent_grammar(self):
        usda_path = os.path.join(
            os.path.dirname(__file__), "..", "grammars", "patent_application", "grammar.usda"
        )
        usda_path = os.path.abspath(usda_path)
        grammar = parse_grammar_from_usda(usda_path)
        assert grammar.name == "patent_application"
        assert grammar.axiom == "decompose"
        assert grammar.growth_mode == "determinate"
        assert len(grammar.rules) == 3
        assert "prior_art" in grammar.target_skeleton

    def test_parse_nonexistent_file_raises(self):
        try:
            parse_grammar_from_usda("/nonexistent/file.usda")
            assert False, "Should have raised"
        except (ValueError, Exception):
            pass


# ── Evaluator Tests ──────────────────────────────────────────────


class TestEvaluateAxiom:
    def test_correct_number_of_branches(self):
        grammar = _make_grammar()
        specs = evaluate_axiom(grammar)
        # 2 from researcher + 1 from writer = 3
        assert len(specs) == 3

    def test_branch_specs_have_unique_ids(self):
        grammar = _make_grammar()
        specs = evaluate_axiom(grammar)
        ids = [s.agent_id for s in specs]
        assert len(ids) == len(set(ids))

    def test_branch_specs_carry_rule(self):
        grammar = _make_grammar()
        specs = evaluate_axiom(grammar)
        rule_names = [s.rule.name for s in specs]
        assert rule_names.count("researcher") == 2
        assert rule_names.count("writer") == 1

    def test_branch_specs_carry_target_paths(self):
        grammar = _make_grammar()
        specs = evaluate_axiom(grammar)
        for spec in specs:
            assert len(spec.target_paths) > 0

    def test_no_matching_rules_returns_empty(self):
        grammar = _make_grammar(
            rules=[GrammarRule(name="nope", condition="never_match", branching=5)]
        )
        specs = evaluate_axiom(grammar)
        assert specs == []

    def test_zero_branching_rule(self):
        grammar = _make_grammar(
            rules=[GrammarRule(name="zero", condition="default", branching=0)]
        )
        specs = evaluate_axiom(grammar)
        assert specs == []

    def test_empty_rules(self):
        grammar = _make_grammar(rules=[])
        specs = evaluate_axiom(grammar)
        assert specs == []


# ── Skeleton Tests ───────────────────────────────────────────────


class TestGenerateSkeleton:
    def test_creates_choke_prims(self):
        stage = create_stage()
        grammar = _make_grammar()
        paths = generate_skeleton(grammar, stage)
        assert f"{ARTIFACT_PATH}/sec" in paths
        assert f"{ARTIFACT_PATH}/sec/a" in paths
        assert f"{ARTIFACT_PATH}/sec/b" in paths

    def test_empty_skeleton(self):
        stage = create_stage()
        grammar = _make_grammar(target_skeleton={})
        paths = generate_skeleton(grammar, stage)
        assert paths == []


# ── Transform Tests ──────────────────────────────────────────────


class TestTransform:
    def test_get_current_phase(self):
        grammar = _make_grammar()
        assert get_current_phase(grammar, 0) == "research"
        assert get_current_phase(grammar, 1) == "synthesis"
        assert get_current_phase(grammar, 2) == "review"

    def test_get_current_phase_out_of_bounds(self):
        grammar = _make_grammar()
        assert get_current_phase(grammar, 99) is None

    def test_get_current_phase_no_variant_sets(self):
        grammar = _make_grammar(variant_sets=[])
        assert get_current_phase(grammar, 0) is None

    def test_advance_phase(self):
        grammar = _make_grammar()
        assert advance_phase(grammar, 0) == 1
        assert advance_phase(grammar, 1) == 2

    def test_advance_phase_exhausted(self):
        grammar = _make_grammar()
        assert advance_phase(grammar, 2) is None

    def test_quorum_threshold_positive_agents(self):
        threshold = get_quorum_threshold(4, alpha=1.0)
        assert abs(threshold - math.log(4)) < 1e-9

    def test_quorum_threshold_zero_agents(self):
        assert get_quorum_threshold(0) == 0.0

    def test_quorum_threshold_alpha_scaling(self):
        t1 = get_quorum_threshold(4, alpha=1.0)
        t2 = get_quorum_threshold(4, alpha=2.0)
        assert abs(t2 - 2 * t1) < 1e-9
