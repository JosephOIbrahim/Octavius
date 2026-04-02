"""Grammar parser: USD prim → runtime Grammar object.

Architecture refs: §4.1 (Grammar Storage), §4.2 (Grammar Schema).
Weismann Barrier: This module READS grammar prims. Never writes to /octavius/grammar/.
"""

from __future__ import annotations

from pydantic import BaseModel, Field
from pxr import Sdf, Usd

from src.stage.topology import GRAMMAR_PATH


class GrammarRule(BaseModel):
    """A single L-system production rule within a grammar."""

    name: str
    condition: str = "default"
    branching: int = 1
    agent_model: str = "sonnet"
    tool_budget: list[str] = Field(default_factory=list)
    scope: str = "/octavius/artifact"
    target_paths: list[str] = Field(default_factory=list)
    output_schema: str = ""
    max_ticks: int = 20
    resolvin_rate: float = 1.0
    inhibit_scope: int = 1
    read_scope: int = 2
    refractory_ticks: int = 2


class Grammar(BaseModel):
    """A complete grammar definition — the L-system that drives agent topology."""

    name: str
    axiom: str = "decompose"
    growth_mode: str = "determinate"
    rules: list[GrammarRule] = Field(default_factory=list)
    target_skeleton: dict[str, list[str]] = Field(default_factory=dict)
    parameters: dict[str, str | int | float] = Field(default_factory=dict)
    variant_sets: list[str] = Field(default_factory=list)


def _read_string_attr(prim: Usd.Prim, name: str, default: str = "") -> str:
    """Read a string attribute from a prim, returning default if not authored."""
    attr = prim.GetAttribute(name)
    if attr and attr.HasAuthoredValue():
        return str(attr.Get())
    return default


def _read_int_attr(prim: Usd.Prim, name: str, default: int = 0) -> int:
    """Read an int attribute from a prim."""
    attr = prim.GetAttribute(name)
    if attr and attr.HasAuthoredValue():
        return int(attr.Get())
    return default


def _read_float_attr(prim: Usd.Prim, name: str, default: float = 0.0) -> float:
    """Read a float attribute from a prim."""
    attr = prim.GetAttribute(name)
    if attr and attr.HasAuthoredValue():
        return float(attr.Get())
    return default


def _read_string_array_attr(prim: Usd.Prim, name: str) -> list[str]:
    """Read a string array attribute from a prim."""
    attr = prim.GetAttribute(name)
    if attr and attr.HasAuthoredValue():
        val = attr.Get()
        if val is not None:
            return list(val)
    return []


def _parse_rule(rule_prim: Usd.Prim) -> GrammarRule:
    """Parse a single rule prim into a GrammarRule."""
    return GrammarRule(
        name=rule_prim.GetName(),
        condition=_read_string_attr(rule_prim, "condition", "default"),
        branching=_read_int_attr(rule_prim, "branching", 1),
        agent_model=_read_string_attr(rule_prim, "agent_model", "sonnet"),
        tool_budget=_read_string_array_attr(rule_prim, "tool_budget"),
        scope=_read_string_attr(rule_prim, "scope", "/octavius/artifact"),
        target_paths=_read_string_array_attr(rule_prim, "target_paths"),
        output_schema=_read_string_attr(rule_prim, "output_schema"),
        max_ticks=_read_int_attr(rule_prim, "max_ticks", 20),
        resolvin_rate=_read_float_attr(rule_prim, "resolvin_rate", 1.0),
        inhibit_scope=_read_int_attr(rule_prim, "inhibit_scope", 1),
        read_scope=_read_int_attr(rule_prim, "read_scope", 2),
        refractory_ticks=_read_int_attr(rule_prim, "refractory_ticks", 2),
    )


def parse_grammar_from_stage(stage: Usd.Stage, grammar_name: str) -> Grammar:
    """Parse a grammar definition from /octavius/grammar/{grammar_name}/ prims.

    Reads the grammar prim and its rule children to build a Grammar object.

    Raises:
        ValueError: If the grammar prim does not exist.
    """
    grammar_path = f"{GRAMMAR_PATH}/{grammar_name}"
    grammar_prim = stage.GetPrimAtPath(grammar_path)
    if not grammar_prim.IsValid():
        raise ValueError(f"Grammar prim not found: {grammar_path}")

    # Parse rules from children under /grammar/{name}/rules/
    rules: list[GrammarRule] = []
    rules_prim = stage.GetPrimAtPath(f"{grammar_path}/rules")
    if rules_prim.IsValid():
        for child in rules_prim.GetAllChildren():
            rules.append(_parse_rule(child))

    # Parse target skeleton from /grammar/{name}/target_skeleton children
    skeleton: dict[str, list[str]] = {}
    skel_prim = stage.GetPrimAtPath(f"{grammar_path}/target_skeleton")
    if skel_prim.IsValid():
        for section in skel_prim.GetAllChildren():
            subsections = [c.GetName() for c in section.GetAllChildren()]
            skeleton[section.GetName()] = subsections

    return Grammar(
        name=grammar_name,
        axiom=_read_string_attr(grammar_prim, "axiom", "decompose"),
        growth_mode=_read_string_attr(grammar_prim, "growth_mode", "determinate"),
        rules=rules,
        target_skeleton=skeleton,
        parameters={},
        variant_sets=_read_string_array_attr(grammar_prim, "variant_sets"),
    )


def parse_grammar_from_usda(usda_path: str) -> Grammar:
    """Parse a grammar from a standalone .usda file.

    Opens the file as a USD stage and looks for the first grammar prim.

    Raises:
        ValueError: If no grammar prim is found.
    """
    stage = Usd.Stage.Open(usda_path)
    if not stage:
        raise ValueError(f"Could not open USD file: {usda_path}")

    # Look for grammar prims under /octavius/grammar/ or at root
    grammar_root = stage.GetPrimAtPath(GRAMMAR_PATH)
    if grammar_root.IsValid():
        children = list(grammar_root.GetAllChildren())
        if children:
            return parse_grammar_from_stage(stage, children[0].GetName())

    # Try root-level grammar prim
    root = stage.GetPseudoRoot()
    for child in root.GetAllChildren():
        if child.GetName() != "octavius":
            return parse_grammar_from_stage(stage, child.GetName())

    raise ValueError(f"No grammar prim found in {usda_path}")
