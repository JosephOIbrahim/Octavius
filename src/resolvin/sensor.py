"""Resolvin concentration measurement for quorum sensing.

Architecture ref: §4.4 (Formation Transforms).

Reads the shared /octavius/resolvins/ namespace to measure total
resolvin concentration for quorum threshold comparison.
"""

from __future__ import annotations

from pxr import Usd

from src.stage.topology import RESOLVINS_PATH


def count_resolvins(stage: Usd.Stage) -> int:
    """Count total resolvin tokens in the shared namespace.

    Returns:
        Integer count of resolvin prims under /octavius/resolvins/.
    """
    resolvins_prim = stage.GetPrimAtPath(RESOLVINS_PATH)
    if not resolvins_prim.IsValid():
        return 0
    return len(list(resolvins_prim.GetAllChildren()))


def measure_concentration(stage: Usd.Stage) -> float:
    """Measure total resolvin concentration (sum of amounts).

    Each resolvin prim has an 'amount' attribute.

    Returns:
        Total resolvin amount.
    """
    resolvins_prim = stage.GetPrimAtPath(RESOLVINS_PATH)
    if not resolvins_prim.IsValid():
        return 0.0

    total = 0.0
    for child in resolvins_prim.GetAllChildren():
        amount_attr = child.GetAttribute("amount")
        if amount_attr and amount_attr.HasAuthoredValue():
            total += float(amount_attr.Get())
    return total


def get_agent_resolvins(stage: Usd.Stage, agent_id: str) -> int:
    """Count resolvin tokens emitted by a specific agent.

    Returns:
        Integer count of resolvin prims from this agent.
    """
    resolvins_prim = stage.GetPrimAtPath(RESOLVINS_PATH)
    if not resolvins_prim.IsValid():
        return 0

    count = 0
    for child in resolvins_prim.GetAllChildren():
        aid_attr = child.GetAttribute("agent_id")
        if aid_attr and aid_attr.HasAuthoredValue():
            if str(aid_attr.Get()) == agent_id:
                count += 1
    return count
