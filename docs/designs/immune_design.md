# Immune Module Design — The Macrophage System

**Module:** `src/immune/`
**Architecture Section:** §5.1, §5.2
**Author:** ARCHITECT

---

## Module Purpose

Innate immunity: non-LLM heuristic agents that validate schemas, clean orphans, detect pathological temporal patterns, and manage tolerance tags. Zero API calls.

## Files

- `macrophage.py` — Schema validation, orphan cleanup, BZ oscillation detection, re-entrant limit cycle detection
- `decay.py` — Stigmergic decay (unreferenced prims → payload archive)
- `tolerance.py` — CD47 "do not eat me" tag management
