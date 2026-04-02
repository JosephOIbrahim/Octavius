"""Target skeleton generation from grammar definitions.

Architecture refs: §2.2 (Choke Prims), §4.2 (Grammar Schema).
Delegates to stage topology for actual prim creation.
"""

from __future__ import annotations

from pxr import Usd

from src.grammar.parser import Grammar
from src.stage.topology import scaffold_choke_prims


def generate_skeleton(grammar: Grammar, stage: Usd.Stage) -> list[str]:
    """Generate the target skeleton under /octavius/artifact/ from the grammar.

    Creates choke prims that force topological collision for steric hindrance.
    The grammar's target_skeleton dict defines sections and subsections.

    Args:
        grammar: The parsed Grammar object.
        stage: The Octavius USD stage.

    Returns:
        List of created choke prim paths.
    """
    return scaffold_choke_prims(stage, grammar.target_skeleton)
