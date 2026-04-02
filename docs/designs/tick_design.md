# Tick Module Design — The Heartbeat

**Module:** `src/tick/`
**Architecture Sections:** §7.1, §7.2, §3.5, §4.4
**Author:** ARCHITECT

---

## Module Purpose

Implements the phase-locked tick cycle — the heartbeat that drives all agent coordination. Parallel LLM invocation with timeout, quorum sensing for formation transforms, and the synchronous halt latch.

---

## Files

### `src/tick/orchestrator.py` — Phase-locked tick cycle (§7.1)
The 10-step tick: COMPOSE → MEASURE → DISTRIBUTE → INVOKE → COLLECT → AUTHOR → EVALUATE → IMMUNE → QUORUM → ADVANCE.

### `src/tick/invoker.py` — Parallel LLM invocation with timeout (§7.2, D1, D3)
asyncio.gather for parallel calls, 7s hard timeout per agent, synchronous USD authoring.

### `src/tick/quorum.py` — Resolvin concentration → formation transform (§4.4)
Checks resolvin count against quorum threshold, triggers phase advance.

### `src/tick/reflex.py` — Synchronous halt latch (§3.5)
HALT_LATCH boolean checked before agent invocation.

---

## Dependencies

- **Imports:** `src/stage/`, `src/agent/`, `src/grammar/`, `src/resolvin/`, `src/immune/`
- **Imported by:** `scripts/first_formation.py`
