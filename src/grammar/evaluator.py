"""Axiom evaluation: grammar → branch topology (agent spawn specs).

Architecture ref: §4.3 (Turing Pattern Control).
Each rule that matches the axiom condition generates `branching` agent specs.
"""

from __future__ import annotations

import uuid

from pydantic import BaseModel, Field

from src.grammar.parser import Grammar, GrammarRule


class BranchSpec(BaseModel):
    """Specification for a single agent branch spawned by grammar evaluation."""

    agent_id: str
    rule: GrammarRule
    target_paths: list[str] = Field(default_factory=list)


def evaluate_axiom(grammar: Grammar) -> list[BranchSpec]:
    """Evaluate the grammar's axiom to produce the initial set of agent branches.

    Each rule whose condition matches (or is "default") generates
    `rule.branching` number of BranchSpec entries.

    For V1, condition matching is simple: "default" always matches,
    and the axiom string is checked as a substring of the condition.

    Returns:
        List of BranchSpec entries, one per agent to spawn.
    """
    specs: list[BranchSpec] = []

    for rule in grammar.rules:
        if not _condition_matches(grammar.axiom, rule.condition):
            continue

        for i in range(rule.branching):
            agent_id = f"{rule.name}_{i}_{uuid.uuid4().hex[:8]}"
            specs.append(
                BranchSpec(
                    agent_id=agent_id,
                    rule=rule,
                    target_paths=list(rule.target_paths),
                )
            )

    return specs


def _condition_matches(axiom: str, condition: str) -> bool:
    """Check if a rule condition matches the current axiom.

    V1 matching logic:
    - "default" always matches
    - Exact match of axiom string
    - Axiom is a substring of condition
    """
    if condition == "default":
        return True
    if condition == axiom:
        return True
    if axiom in condition:
        return True
    return False
