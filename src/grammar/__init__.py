"""Grammar module — the L-system engine.

Parses grammars from USD, evaluates axioms to produce branch topologies,
generates target skeletons, and manages formation transforms.
"""

from src.grammar.evaluator import BranchSpec, evaluate_axiom
from src.grammar.parser import (
    Grammar,
    GrammarRule,
    parse_grammar_from_stage,
    parse_grammar_from_usda,
)
from src.grammar.skeleton import generate_skeleton
from src.grammar.transform import advance_phase, get_current_phase, get_quorum_threshold

__all__ = [
    "BranchSpec",
    "Grammar",
    "GrammarRule",
    "advance_phase",
    "evaluate_axiom",
    "generate_skeleton",
    "get_current_phase",
    "get_quorum_threshold",
    "parse_grammar_from_stage",
    "parse_grammar_from_usda",
]
