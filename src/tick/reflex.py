"""Synchronous halt latch — the reflex arc.

Architecture ref: §3.5 (Reflex Arc).

Asynchronous detection, synchronous execution. The Sheaf is never broken.
Agent flips a HALT_LATCH boolean; orchestrator checks it before invocation.
"""

from __future__ import annotations


class HaltLatch:
    """Per-agent halt latch for synchronous reflex arc."""

    def __init__(self) -> None:
        self._latched: dict[str, str] = {}  # agent_id → reason

    def latch(self, agent_id: str, reason: str = "halt") -> None:
        """Set the halt latch for an agent."""
        self._latched[agent_id] = reason

    def is_latched(self, agent_id: str) -> bool:
        """Check if an agent's halt latch is set."""
        return agent_id in self._latched

    def get_reason(self, agent_id: str) -> str | None:
        """Get the halt reason, or None if not latched."""
        return self._latched.get(agent_id)

    def clear(self, agent_id: str) -> None:
        """Clear the halt latch for an agent."""
        self._latched.pop(agent_id, None)

    def clear_all(self) -> None:
        """Clear all halt latches."""
        self._latched.clear()

    def latched_agents(self) -> list[str]:
        """Return list of agent IDs with active halt latches."""
        return list(self._latched.keys())
