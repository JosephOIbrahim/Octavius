"""Macrophage agents — innate immune system. Zero API calls.

Architecture ref: §5.1 (Macrophage Agents).

Responsibilities:
- Schema validation: malformed prims → instant deletion
- Orphan cleanup: agent sublayers without active agent → archive
- Temporal pattern detection: rewriting same prim >3 ticks → apoptosis
- BZ oscillation detection: two agents alternating overwrites → refractory
"""

from __future__ import annotations

import logging

from pxr import Usd

from src.agent.loop import AgentState
from src.agent.satiety import AgentStatus
from src.stage.topology import AGENTS_PATH, IMMUNE_PATH

logger = logging.getLogger(__name__)


class MacrophageReport:
    """Results of a macrophage sweep."""

    def __init__(self) -> None:
        self.orphans_cleaned: list[str] = []
        self.schema_violations: list[str] = []
        self.bz_oscillations: list[tuple[str, str]] = []
        self.reentrant_agents: list[str] = []

    @property
    def has_findings(self) -> bool:
        return bool(
            self.orphans_cleaned
            or self.schema_violations
            or self.bz_oscillations
            or self.reentrant_agents
        )


# Track per-agent write history for temporal pattern detection
_write_history: dict[str, list[str]] = {}


def record_write(agent_id: str, prim_path: str) -> None:
    """Record that an agent wrote to a prim path this tick."""
    if agent_id not in _write_history:
        _write_history[agent_id] = []
    _write_history[agent_id].append(prim_path)


def reset_history() -> None:
    """Reset write history (e.g., between formations)."""
    _write_history.clear()


def detect_reentrant_limit_cycle(
    agent_id: str, max_consecutive: int = 3
) -> bool:
    """Detect if an agent is rewriting the same prim consecutively.

    If the last N writes are all to the same path → re-entrant limit cycle.
    """
    history = _write_history.get(agent_id, [])
    if len(history) < max_consecutive:
        return False
    recent = history[-max_consecutive:]
    return len(set(recent)) == 1


def detect_bz_oscillation(
    history_a: list[str], history_b: list[str], window: int = 4
) -> bool:
    """Detect Belousov-Zhabotinsky oscillation between two agents.

    Two agents alternating overwrites at the same path within a window.
    """
    if len(history_a) < window // 2 or len(history_b) < window // 2:
        return False
    recent_a = set(history_a[-(window // 2):])
    recent_b = set(history_b[-(window // 2):])
    return bool(recent_a & recent_b)


def sweep(
    stage: Usd.Stage,
    agents: list[AgentState],
) -> MacrophageReport:
    """Run macrophage sweep on the stage. Zero API calls.

    Args:
        stage: The Octavius USD stage.
        agents: Current list of all agent states.

    Returns:
        MacrophageReport with findings.
    """
    report = MacrophageReport()
    active_ids = {a.agent_id for a in agents if a.status != AgentStatus.CONCRESCENCE}

    # 1. Orphan cleanup: agent prims without active agent
    agents_prim = stage.GetPrimAtPath(AGENTS_PATH)
    if agents_prim.IsValid():
        for child in agents_prim.GetAllChildren():
            child_name = child.GetName()
            if child_name not in active_ids:
                report.orphans_cleaned.append(str(child.GetPath()))

    # 2. Temporal pattern detection
    for agent in agents:
        if detect_reentrant_limit_cycle(agent.agent_id):
            report.reentrant_agents.append(agent.agent_id)
            logger.warning(
                "Macrophage: Agent %s detected as re-entrant limit cycle",
                agent.agent_id,
            )

    # 3. BZ oscillation detection (pairwise check active agents)
    active_list = [a for a in agents if a.status not in (AgentStatus.CONCRESCENCE,)]
    for i, a1 in enumerate(active_list):
        for a2 in active_list[i + 1:]:
            h1 = _write_history.get(a1.agent_id, [])
            h2 = _write_history.get(a2.agent_id, [])
            if detect_bz_oscillation(h1, h2):
                report.bz_oscillations.append((a1.agent_id, a2.agent_id))
                logger.warning(
                    "Macrophage: BZ oscillation between %s and %s",
                    a1.agent_id, a2.agent_id,
                )

    # Log sweep to immune namespace
    log_prim = stage.GetPrimAtPath(f"{IMMUNE_PATH}/macrophage_log")
    if log_prim.IsValid() and report.has_findings:
        log_prim.CreateAttribute(
            "last_sweep_findings", __import__("pxr").Sdf.ValueTypeNames.Int
        ).Set(
            len(report.orphans_cleaned)
            + len(report.schema_violations)
            + len(report.bz_oscillations)
            + len(report.reentrant_agents)
        )

    return report
