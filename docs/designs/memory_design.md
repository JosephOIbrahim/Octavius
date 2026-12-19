# Memory Module Design — Provenance Trail, Graph Views and an Optional Rust Planner

**Module:** `src/memory/` (new), `src/tick/memory_tick.py` (new), `src/llm/request_callable.py` (new), `rust/octavius_native/` (new, optional wheel)
**Architecture Sections:** §2.3, §2.4, §3.1, §3.3, §3.4, §3.6, §4.2, §4.4, §5.1, §7.1, §7.2, §9; D1, D2, D3, D4
**Author:** ARCHITECT
**Status:** Approved at the human gate on 2026-12-19: Decisions 1 to 7 as recommended. Corrected the same day after the CRUCIBLE review. Joe answered the three follow-up questions with the recommended options: Q1 and Q2 are applied, and Q3 keeps Decision 4 as approved (§10)
**Date:** 2026-12-19
**Baseline:** `main` at `2f75e8e` (v0.9.0 plus two documentation commits), 138 tests passing in 60.98 s
**References:** "ARCH §N" points into ARCHITECTURE.md; a bare "§N" points into this document.

---

## Summary

Octavius already treats each agent's USD sublayer as its memory (ARCH §3.1). Measured on 2026-12-19, that memory loses content, repeats it, hides most of it from peers, and never tells the formation that it has stopped changing. The placeholder patent formation runs to its tick cap with three agents rewriting sections whose local gradient reached zero on tick 0; that is 72 of its 78 model calls. An agent that times out or is frustrated enters refractory and never leaves it, so D4's retry never happens. At 200 agents and 2,000 prims, the substrate's own work grows to 8.4 s per tick, about 98% of it in LOD filtering, and each agent's prompt grows to about 213,000 characters.

This design adds an opt-in memory path. USD stays canonical and stays the judge of every winner. Around it the design adds a content-addressed provenance trail, a section graph that drives budgeted per-agent views, write-intent tools in place of free text, and cadence rulings that let a formation reach a fixed point. One Rust seam, a view planner over an interned path tree, is admitted only behind an exact Python oracle and only if it clears a measured gate. With `FormationState(memory=None)`, which is the default, every existing code path runs byte for byte as it does today.

---

## 1. Module Purpose

Give each formation a memory that never loses an opinion authored through the tick cycle, shows each agent a budgeted, distance-ordered slice of the composed artifact, and lets the tick cycle stop when nothing new survives composition.

---

## 2. Findings That Drive the Design

All runs below used placeholder or scripted model callables. No API call was made. Raw numbers are in Appendix A.

| ID | Finding | Evidence |
|---|---|---|
| F1 | Winners never leave ACTIVE. | Gain counts standing ownership: `src/stage/semantic_gain.py:38-51`. Population is binary: `src/stage/gradient.py` `_is_populated`. Any gain above zero means ACTIVE: `src/agent/satiety.py:50-51`. In the placeholder run the three winners are ACTIVE at tick 24, and `run_formation(max_ticks=60)` stops at tick 60 with `completed = False` (A.3). |
| F2 | 72 of 78 calls are made after every targeted section already holds content. | Local gradient is 0.00 for every agent from the tick-0 evaluation onward. Tick 0 makes six calls and ticks 1 to 24 make three each (A.3). Nothing in the loop can tell whether those 72 calls improved anything. |
| F3 | `[SECTION COMPLETE]` destroys content. | `src/llm/prompt_builder.py:164` invites the string, no code handles it, and `src/tick/invoker.py:123-137` authors it as content. After tick 3 the winner's tick-2 text exists in no layer of the stage (A.4). |
| F4 | One response is written to every target. | `src/tick/invoker.py:123`. Three identical 3,500-char copies land in one layer. 52.3% of a prior-art prompt (7,000 of 13,377 chars) and 35.6% of a claims prompt is repeated text (A.5). |
| F5 | Peers' content is invisible. | The SUMMARY view of a 3,500-char section reads `Summary: /octavius/artifact/prior_art/domain_a \| 0 descendant prims, 1 authored attrs` (A.5). `read_scope`, `inhibit_scope`, `tool_budget` and `max_ticks` are parsed at `src/grammar/parser.py:22-30` and read nowhere else. |
| F6 | Prompts cannot be cached. | The tick-1 and tick-5 prompts of one agent share only their first 517 to 613 chars. The first difference is `- Tick: N` at `src/llm/prompt_builder.py:150-151`, ahead of the stage view (A.5). |
| F7 | Formation memory outside the sublayers is not written inside the tick. | Inside `run_formation`, `emit_resolvin`, `record_write`, `find_stale_resolvins`, `archive_to_fossil_record`, `compute_temperature`, `tag_prim` and `is_protected` are called 0 times. `/octavius/resolvins` has 0 children while `total_resolvins` reads 175. `/octavius/agents/*/state` and `plasmids` stay empty (A.6). |
| F8 | Nothing persists. | The root layer and every agent layer are anonymous after a run (A.6). |
| F9 | Substrate time is negligible at V1 scale and dominant at scale. | 1.2 ms median per tick at 6 agents and 12 schema paths. 0.45 s at 50 agents and 500 prims. 8.4 s at 200 agents and 2,000 prims, with 96% to 98% in `compute_lod_assignments` plus `filter_stage_for_agent` from 50 agents up (A.1, A.2). |
| F10 | Prompt size explodes at scale. | 212,861 chars median per agent prompt at 200 agents and 2,000 prims, 42.6 million chars per tick (A.2). Prompt size follows the number of prims, not the number of agents. |
| F11 | The LOD rule is cheap in a compiled language, but most of the Python cost is algorithmic. | A std-only Rust spike assigns LOD for 200 agents × 2,001 paths in 2.5 to 4.9 ms median against 1.38 to 1.42 s for `compute_lod_assignments`, with identical per-agent counts (A.7). The larger cost, `filter_stage_for_agent` at about 6.9 s, repeats the same USD reads once per agent. That is fixed by reading the stage once per tick, in any language. |
| F12 | The SYNAPSE seam has a tight import envelope. | A fresh `python -I` that imports `pxr` and `src.stage` and calls `create_stage()` takes 192 ms median. Importing `src.tick.orchestrator` takes 986 ms (A.8). SYNAPSE gives its whole child process 4 s and imports only `src.stage` (Appendix B). |
| F13 | A hard-coded model id no longer works. | `src/llm/anthropic_callable.py:21` names `claude-sonnet-4-20250514`. The model deprecations page lists it as retired on 2026-06-15, and requests to retired models fail (Appendix C). Two of the three patent rules use `sonnet` (`grammars/patent_application/grammar.usda:22`, `:54`). |
| F14 | Refractory never ends on the legacy path, so D4's retry never happens. | `src/tick/orchestrator.py:149-150` skips EVALUATE for REFRACTORY agents, and EVALUATE is the only place `update_cadence` counts the refractory counter down. `src/agent/loop.py:72-73` never invokes a REFRACTORY agent. `tick_refractory` (`src/agent/refractory.py:32`) is never called, and no code sets a REFRACTORY agent back to ACTIVE. An agent that times out on tick 0 stays REFRACTORY with counter 1 through tick 7 and is never invoked again (A.9). The skip came with commit `e4fa2e0`, whose message says it meant to stop re-classification during refractory. |

---

## 3. First Principles: Where Time, Money and Memory Go

```
T_formation = Σ over ticks t of [ T_substrate(t) + max over invoked agents a of T_call(a, t) ]
T_call      ≈ time to first token (input tokens, cache state) + output tokens ÷ output rate
Cost        = Σ over calls of (input tokens × input price + output tokens × output price)
```

The README's live run used about 222,000 input and 66,000 output tokens over 78 calls (`README.md:216`), which is about 2,850 input and 850 output tokens per call. Output sits close to the 1,000-token CFL cap, so generation time dominates each call.

Three conclusions follow.

1. **At V1 scale the number of ticks is the lever.** `T_substrate` is about 1 ms and each call takes seconds, so wall time is the number of ticks times the slowest call in each. F1 to F3 show that the number of ticks is set by semantics, not by speed. Rust cannot move this term.
2. **Cost is calls times tokens.** F2 puts 92% of calls after the work has landed, and F4 puts a third to a half of each prompt in repeated text. Fixing the semantics and the view lowers cost and latency together.
3. **At scale the substrate becomes the lever.** At 200 agents and 2,000 prims, `T_substrate` reaches 8.4 s per tick and prompts reach about 53,000 tokens each, at 4 characters per token; the README's live run implies about 4.7, and the newer tokenizer adds about 30% (Appendix C). Reading the composed stage once per tick removes most of the USD time. A compiled planner removes most of what is left. This is the one place where Rust earns admission, and only behind an exact oracle, as the sibling project's seam rule requires (Appendix B.1).

In Octavius's own terms (ARCH §3.1), memory is the sublayer plus what the tick cycle derives from it. Enhancing it means adding four properties the loop lacks today. No opinion is lost (F3). No opinion is repeated without reason (F4). Every agent sees a budgeted, distance-ordered slice of what peers have composed (F5). The formation can tell when its memory has stopped changing (F1).

---

## 4. Design Overview

### 4.1 Principles

1. **USD stays canonical and decides every winner.** The memory path reads `PropertyStack` after composition, as `compute_semantic_gain` does today (D2). Nothing outside `pxr` resolves opinions. No Rust code reads or writes USD.
2. **Everything else is derived or append-only.** The current heads, the graph and the view plans can be rebuilt from the stage at any tick boundary, and a rebuild whose heads disagree with the running trail raises `SheafBreachError`. The trail's history and its blob store record what earlier ticks observed. They cannot be rebuilt from the stage, because a rewrite replaces the agent's earlier spec, so they are kept for the life of the formation.
3. **The oracle comes first.** Every computation is specified and tested in Python. Rust enters only as a bit-identical copy of one oracle function, behind a switch, after a measured gate (§9, M2).
4. **Opt-in, with the legacy path frozen.** `FormationState(memory=None)` runs the existing `run_tick` body unchanged. The 138 existing tests are invariants (C2).
5. **The SYNAPSE envelope is frozen.** No file under `src/stage/` changes, and neither does `src/__init__.py` (empty today), because the worker imports the `src` package. The import closure of `src/stage/__init__.py` stays `pxr` plus the standard library.
6. **Integers and digests cross every seam.** SHA-256 digests of UTF-8 bytes, byte lengths, interned ids and parts-per-million integers. No float crosses the native seam.

### 4.2 Shape

```
             ┌───────────────────────────── tick t ─────────────────────────────┐
             │                                                                   │
 COMPOSE ──► │ MEASURE: one read pass ──► Snapshot ──► Trail.record ──► sheaf check
             │                               │                                   │
 DISTRIBUTE  │        Planner (oracle | native) ──► Renderer ──► AgentRequest    │
             │                                                     │  memo hold? │
 INVOKE      │                       parallel request calls (no USD access, D1)  │
 COLLECT     │                                                     │             │
 AUTHOR      │        parse + validate tool calls ──► Sdf writes, one thread     │
             │                                                     │             │
 EVALUATE    │ compose ──► observe written paths ──► gain this tick ──► status   │
             │                                        └──► resolvins (in tick)   │
 IMMUNE      │ macrophage sweep (unchanged)                                      │
 QUORUM      │ check_quorum(count_resolvins(stage), n_active, alpha)             │
 ADVANCE     │ re-observe ──► seal heads digest ──► receipt ──► completion check │
             └───────────────────────────────────────────────────────────────────┘
```

### 4.3 Files

| File | Role | Milestone |
|---|---|---|
| `src/memory/__init__.py` | Package marker in M0 (empty, so `src/memory/receipts.py` imports); public exports added in M1 | M0 |
| `src/memory/types.py` | Value records | M1 |
| `src/memory/config.py` | `MemoryConfig` | M1 |
| `src/memory/receipts.py` | Phase clock, call and tick receipts, JSONL sink | M0 |
| `src/memory/trail.py` | Provenance trail, heads digest, `SheafBreachError` | M1 |
| `src/memory/graph.py` | Path tree, section graph, oracle planner | M1 |
| `src/memory/views.py` | Snapshot, renderer, request builder | M1 |
| `src/memory/intents.py` | Tool schemas, parsing, validation, authoring | M1 |
| `src/memory/cadence.py` | Gain this tick, memo hold, fixed point | M1 |
| `src/memory/runtime.py` | `MemoryRuntime` and `AgentMemory` | M1 |
| `src/memory/_native.py` | Native loader, modes, status | M2 |
| `src/memory/kernel.py` | Planner selection, oracle or native | M2 |
| `src/memory/read_tools.py` | Opt-in read round | M3 |
| `src/memory/store.py` | Durable export, manifest, resume | M4 |
| `src/tick/memory_tick.py` | The memory-path tick cycle | M1 |
| `src/tick/orchestrator.py` | `FormationState.memory`; dispatch at the top of `run_tick` | M1 |
| `src/llm/request_callable.py` | Structured request with tools; usage for receipts | M1 |
| `src/llm/anthropic_callable.py` | Model map, per-tier overrides and `thinking_param()` from the environment (Decision 4) | M0 |
| `src/mcp/tools.py` | Three read-only memory tools | M4 |
| `rust/octavius_native/` | Optional wheel: path tree and view planner; `Cargo.lock` committed | M2 |
| `pyproject.toml` | Register the `native` and `native_fallback` pytest markers | M2 |
| `tests/conftest.py` | Native verdict line, the unexpected-fallback guard, and the usage-error exit for REQUIRE without a wheel | M2 |
| `scripts/bench_substrate.py` | Scale benchmark and `--startup` timing, no API calls | M0 |
| `scripts/eval_formation.py` | Legacy versus memory A/B with a hard spend cap; the legacy arm's callable and receipts | M0, M1 |

---

## 5. Public API

Every new module starts with `from __future__ import annotations`, as `src/tick/orchestrator.py:10` does. Names used before their definition are therefore written bare.

### 5.1 `src/memory/types.py`

```python
from dataclasses import dataclass
from enum import IntEnum, StrEnum

DIGEST_BYTES = 32  # SHA-256


@dataclass(frozen=True, slots=True)
class Opinion:
    """One authored opinion on (path, attr), as PropertyStack reports it."""

    layer_index: int  # index into Trail.layers; 0 is the root layer
    digest: bytes     # sha256 of the value's UTF-8 bytes
    length: int       # value length in UTF-8 bytes


@dataclass(frozen=True, slots=True)
class Observation:
    """The full opinion stack for one attribute at one tick, strongest first."""

    tick: int
    path: str
    attr: str
    stack: tuple[Opinion, ...]

    @property
    def winner(self) -> Opinion | None:
        """stack[0], or None when no layer holds a value."""


class IntentKind(StrEnum):
    WRITE_SECTION = "write_section"
    LINK_SECTIONS = "link_sections"
    NOTE_TO_SELF = "note_to_self"
    NOTHING_TO_ADD = "nothing_to_add"


class Relation(StrEnum):
    DEPENDS_ON = "depends_on"
    SUPPORTS = "supports"
    CONTRADICTS = "contradicts"


@dataclass(frozen=True, slots=True)
class Intent:
    """A validated tool call from one agent in one tick."""

    agent_id: str
    kind: IntentKind
    target: str                     # absolute prim path; NOTE_TO_SELF uses the agent's state prim
    text: str = ""                  # content, note, or nothing_to_add reason
    related: str = ""               # LINK_SECTIONS only: the other absolute prim path
    relation: Relation | None = None


@dataclass(frozen=True, slots=True)
class Rejection:
    """A tool call that failed validation. Recorded in the receipt, never authored."""

    agent_id: str
    tool_name: str
    reason: str  # one of REJECTION_REASONS in intents.py


class ViewLevel(IntEnum):
    FULL = 0
    EXCERPT = 1
    HEADLINE = 2
    DUPLICATE = 3  # rendered as a reference to an earlier item with the same digest


@dataclass(frozen=True, slots=True)
class ViewItem:
    path_id: int
    level: ViewLevel
    distance: int
    cost_bytes: int
    duplicate_of: int = -1  # path_id of the first planned item with this digest, else -1


@dataclass(frozen=True, slots=True)
class ViewPlan:
    agent_id: str
    items: tuple[ViewItem, ...]  # plan order: own targets first, then candidates
    budget_bytes: int
    used_bytes: int
    omitted: int        # candidates that fit at no level
    over_budget: bool   # own targets alone exceeded the budget
```

Value records are frozen dataclasses with `slots`, not pydantic models. The trail allocates one record per attribute per tick and needs them hashable. State that already lives in pydantic (`AgentState`, `CadenceState`, `GrammarRule`) does not change.

### 5.2 `src/memory/config.py`

```python
@dataclass(frozen=True, slots=True)
class MemoryConfig:
    """Settings for one formation's memory path. Every default keeps V1 behaviour measurable."""

    view_budget_bytes: int = 24_000   # rendered view per agent; own targets count but are never cut
    excerpt_bytes: int = 600          # EXCERPT keeps at most this many leading bytes
    note_max_bytes: int = 500
    max_links_per_tick: int = 8
    full_distance: int = 1            # distance at or below this renders FULL, capped at read_scope
    enforce_max_ticks: bool = True    # rule.max_ticks becomes the agent's lifetime cap
    memo_hold: bool = True            # Decision 1(c)
    sheaf_check: str = "raise"        # "raise" | "log"
    native: str | None = None         # None reads OCTAVIUS_NATIVE; else "auto" | "off" | "require"
    read_round: bool = False          # M3: honour tool_budget ["memory_read"]
    prompt_cache: bool = False        # M3: cache breakpoints in requests
    # "model_default" sends no thinking field; "disabled" sends thinking={"type": "disabled"}
    thinking: str = "model_default"
    receipts_path: str | None = None  # JSONL file for TickReceipt lines; None writes nothing
    call_timeout_s: float = 30.0      # AGENT_TIMEOUT_SECONDS; a test asserts the two match

    def __post_init__(self) -> None:
        """Raise ValueError for a non-positive budget, excerpt_bytes above the budget,
        a negative distance, a non-positive call_timeout_s, or an unknown sheaf_check, native
        or thinking value."""
```

The 24,000-byte budget comes from the V1 shape. Under §6.3 the prior-art agent's view is about 14,000 bytes: its three sections in full (10,500 bytes of text), the five sections owned by the other two rules as 600-byte excerpts, and one line each for the containers and the empty `competitive_landscape`. The claims and specification agents are the same size or smaller. V1 therefore loses nothing to the budget, and the budget binds only at scale.

### 5.3 `src/memory/receipts.py` (M0)

```python
CALL_OUTCOMES = ("ok", "text_fallback", "no_intent", "timeout", "error", "memo_held")
COMPLETED_OUTCOMES = ("ok", "text_fallback", "no_intent")  # the model replied in time
CONCRESCENCE_REASONS = ("satiated", "lifetime")


@dataclass(frozen=True, slots=True)
class PhaseTiming:
    phase: str  # one of the ten ARCH §7.1 phase names
    ns: int     # time.perf_counter_ns() delta


@dataclass(frozen=True, slots=True)
class CallReceipt:
    tick: int
    agent_id: str
    model: str
    outcome: str             # one of CALL_OUTCOMES
    latency_ms: float
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    cache_write_tokens: int
    stop_reason: str
    truncated: bool          # stop_reason == "max_tokens"
    rejections: tuple[str, ...]
    request_digest: str      # hex of AgentRequest.state_digest()


@dataclass(frozen=True, slots=True)
class TickReceipt:
    tick: int
    phases: tuple[PhaseTiming, ...]
    calls: tuple[CallReceipt, ...]
    concrescences: tuple[tuple[str, str], ...]  # (agent_id, reason); reason in CONCRESCENCE_REASONS
    n_invoked: int
    n_memo_held: int
    latched: tuple[str, ...]  # agents the halt latch kept out of DISTRIBUTE this tick
    gradient_ppm: int        # global gradient × 1,000,000, rounded half to even
    heads_digest: str        # hex
    completion: str          # "" | "absorbing" | "all_concrescent" | "fixed_point"


class PhaseClock:
    """`with clock.phase("DISTRIBUTE"): ...` appends one PhaseTiming."""

    def phase(self, name: str) -> AbstractContextManager[None]: ...
    def drain(self) -> tuple[PhaseTiming, ...]: ...


class JsonlReceiptSink:
    """Appends one JSON line per TickReceipt, flushes and fsyncs. Never rewrites a line."""

    def __init__(self, path: str) -> None: ...
    def write(self, receipt: TickReceipt) -> None: ...
```

The E0 legacy arm records its `CallReceipt` lines in `scripts/eval_formation.py` (§8.7), where the response and its usage are in hand. `receipts.py` holds no callable wrapper.

### 5.4 `src/memory/trail.py`

```python
class SheafBreachError(RuntimeError):
    """The stage changed between ticks without passing through the tick cycle."""


class Trail:
    """Append-only provenance for one formation. Heads are derived from the stage and
    rebuildable; history and blobs are kept, because the stage forgets rewritten specs."""

    def __init__(self, layers: Sequence[str]) -> None:
        """layers: identifiers in registration order; index 0 is the root layer."""

    def add_layer(self, identifier: str) -> int:
        """Append a layer and return its index. Indexes never change once assigned."""

    def layer_index(self, identifier: str) -> int:
        """KeyError for an unknown layer."""

    def record(self, observations: Iterable[Observation]) -> int:
        """Append each observation whose full stack differs from the current head; the sheaf
        check and history use the full stack. Separately, note the tick at which each
        (path, attr)'s winning digest changed. Return how many heads changed."""

    def head(self, path: str, attr: str = "content") -> Observation | None: ...

    def history(self, path: str, attr: str = "content") -> tuple[Observation, ...]:
        """Every distinct stack observed for (path, attr), oldest first."""

    def last_written(self, layer_index: int, path: str, attr: str = "content") -> bytes | None:
        """Digest of the most recent opinion this layer held on (path, attr), or None."""

    def winner_changed_tick(self, path: str, attr: str = "content") -> int:
        """Tick at which the winning digest of (path, attr) last changed, -1 if never.
        A shadowed write by a weaker layer changes the stack, not this."""

    def changed_since(self, tick: int) -> tuple[str, ...]:
        """Paths whose winning digest changed at a tick later than `tick`, sorted.
        Shadowed writes do not count, so peer-layer activity never reaches a view."""

    def put_blob(self, digest: bytes, text: str) -> None:
        """Keep the text for a digest. Content-addressed: one copy per distinct text."""

    def blob(self, digest: bytes) -> str | None:
        """The text for a digest observed in this formation, or None."""

    def content_losses(self) -> int:
        """Digests in any recorded content or note opinion whose text blob() cannot return.
        This is the content-loss count of §8.8; it is 0 when every observation stored
        its text."""

    def heads_digest(self) -> bytes:
        """Two-level sha256 over all current heads (§6.2). Equal stages give equal digests
        across runs, because layers are named by index, not by anonymous identifier."""


def observe_paths(stage: Usd.Stage, trail: Trail, paths: Sequence[str], tick: int,
                  attr: str = "content", unknown_layer: str = "raise") -> list[Observation]:
    """Read the attribute's PropertyStack once per path. Map each spec's layer to its trail
    index, digest its default value with hashlib, and keep the text with trail.put_blob.
    An attribute spec with no default value is not an opinion. Called with attr="content"
    on artifact paths and attr="octavius:note" on agent state prims. A spec from a layer
    the trail has not registered (the session layer, or a sublayer inserted after create)
    is out of band: with unknown_layer="raise" it raises SheafBreachError naming the layer;
    with "log" the layer is registered with add_layer, logged and observed."""


def observe_links(stage: Usd.Stage, trail: Trail, paths: Sequence[str],
                  tick: int) -> list[Observation]:
    """For each path and each relation in Relation, read the PropertyStack of the
    relationship octavius:{relation}. One Observation per (path, relation), with attr
    "octavius:{relation}". Each relationship spec becomes one Opinion, with or without a
    default value: its layer's trail index, the list-op digest of §6.2, and the number of
    list-op items as length. Unknown layers are handled as in observe_paths."""


def observe_resolvins(stage: Usd.Stage, tick: int) -> Observation:
    """One Observation for path "/octavius/resolvins", attr "children": a single Opinion
    at layer index 0 whose digest is sha256 over the sorted child names joined by newlines
    and whose length is the child count. Catches a resolvin emitted outside the tick."""
```

### 5.5 `src/memory/graph.py`

```python
class PathTree:
    """Interned artifact paths with parent pointers and depths. Ids follow sorted path order."""

    def __init__(self, paths: Iterable[str]) -> None:
        """ValueError for a relative path, an empty component, or a path outside
        /octavius/artifact. Missing ancestors are interned too."""

    def __len__(self) -> int: ...
    def id_of(self, path: str) -> int: ...
    def path_of(self, path_id: int) -> str: ...
    def parent(self, path_id: int) -> int: ...  # the root id is its own parent
    def depth(self, path_id: int) -> int: ...
    def parents(self) -> tuple[int, ...]: ...    # the arrays the native planner receives
    def depths(self) -> tuple[int, ...]: ...


class SectionGraph:
    """The namespace tree plus composed relationship edges between artifact prims."""

    def __init__(self, tree: PathTree, links: Iterable[tuple[int, int]]) -> None:
        """ValueError for a self-link or an id outside the tree. Duplicate links collapse.
        Direction is kept for display and ignored for distance."""

    def distances(self, targets: Sequence[int]) -> list[int]:
        """Per path id: 0 for a target; 1 for a prim one relationship edge from a target;
        otherwise the fewest parent levels to climb from any target to an ancestor it
        shares with the prim, and at least 1 (§6.3). ValueError for no targets."""


@dataclass(frozen=True, slots=True)
class AgentViewSpec:
    agent_id: str
    targets: tuple[int, ...]  # non-empty, strictly ascending path ids (no repeats)
    read_scope: int           # GrammarRule.read_scope, >= 0
    budget_bytes: int         # > 0

    def __post_init__(self) -> None:
        """ValueError for empty or unsorted targets, a repeated target, a negative
        read_scope or a non-positive budget. The native planner rejects the same inputs."""


@dataclass(frozen=True, slots=True)
class PlanInputs:
    cost: tuple[tuple[int, int, int], ...]  # rendered bytes per path id at FULL, EXCERPT, HEADLINE
    path_bytes: tuple[int, ...]             # UTF-8 bytes of each path's display form
    dup_fixed: int                          # fixed bytes of a DUPLICATE line
    digest_ids: tuple[int, ...]             # small int per distinct non-empty digest; -1 if empty
    full_distance: int


def plan_views(graph: SectionGraph, specs: Sequence[AgentViewSpec],
               inputs: PlanInputs) -> list[ViewPlan]:
    """The oracle planner (§6.3). Pure and deterministic: same inputs, same plans."""
```

### 5.6 `src/memory/views.py`

```python
@dataclass(frozen=True, slots=True)
class Snapshot:
    tick: int
    tree: PathTree
    texts: tuple[str, ...]                     # composed `content` per path id, "" if none
    digests: tuple[bytes, ...]                 # b"" where the text is empty
    links: tuple[tuple[int, int, str], ...]    # (from id, to id, relation), composed
    changed_tick: tuple[int, ...]              # tick each winning digest last changed, or -1
    observations: tuple[Observation, ...]


def take_snapshot(stage: Usd.Stage, runtime: MemoryRuntime, tick: int) -> Snapshot:
    """One pass of USD reads per tick: composed value, PropertyStack and relationship
    targets for every artifact path, the octavius:note stack of every agent's state prim,
    and the resolvin names (§6.2). Replaces the per-agent reads of filter_stage_for_agent.
    changed_tick comes from Trail.winner_changed_tick, never from the full stack."""


def plan_inputs(snapshot: Snapshot, config: MemoryConfig) -> PlanInputs:
    """Compute the exact rendered byte cost of every path at every level (§6.3)."""


@dataclass(frozen=True, slots=True)
class RenderedView:
    stable: str          # items whose winning digest did not change since last_seen_tick
    volatile: str        # items whose winning digest changed; never the status block
    bytes_used: int      # UTF-8 len(stable) + len(volatile); equals plan.used_bytes; asserted
    view_digest: bytes   # canonical, independent of the stable/volatile split
    empty_targets: tuple[str, ...]  # display paths of own targets with no composed text


def render_view(plan: ViewPlan, snapshot: Snapshot, last_seen_tick: int) -> RenderedView:
    """view_digest is sha256 over each planned item in path-id order: path id, level,
    duplicate_of and the sha256 of the item's rendered text. It does not depend on
    last_seen_tick, so a split that moves items between blocks leaves it unchanged."""


@dataclass(frozen=True, slots=True)
class AgentRequest:
    agent_id: str
    model: str                     # resolved model id
    max_tokens: int                # MAX_TOKENS_PER_TICK
    system: tuple[str, ...]        # stable per rule: role, instructions, tool guidance
    stable_context: str            # cache-eligible block
    volatile_context: str          # changed items, then the status block; no tick counter
    status: str                    # the status block alone, as appended to volatile_context
    view_digest: bytes             # RenderedView.view_digest
    empty_targets: tuple[str, ...] # RenderedView.empty_targets
    tools: tuple[dict, ...]        # JSON tool definitions, fixed order
    thinking: str                  # MemoryConfig.thinking
    cache_breakpoints: bool        # MemoryConfig.prompt_cache

    def state_digest(self) -> bytes:
        """sha256 over system, tool names, view_digest and status, each length-prefixed.
        It ignores how items split into stable and volatile. Input to the memo rule
        (§6.4(c)) and to CallReceipt.request_digest."""


def build_request(agent: AgentState, runtime: MemoryRuntime, view: RenderedView,
                  local_gradient_ppm: int, global_gradient_ppm: int) -> AgentRequest:
    """Appends the status block after the volatile items: the agent's status, local and
    global gradient in parts per million, and the agent's own composed octavius:note, if
    any; never a tick counter. The note is therefore part of state_digest, so an agent
    that left itself a note is invoked, not held. The rendered view never contains the
    status block, so the planner's byte count stays exact."""
```

### 5.7 `src/memory/intents.py`

```python
SENTINEL = "[SECTION COMPLETE]"  # the legacy prompt's done string, src/llm/prompt_builder.py:164


class DoneReason(StrEnum):
    """The nothing_to_add tool's reason enum."""

    COMPLETE = "complete"
    WAITING_ON_PEER = "waiting_on_peer"
    OUT_OF_SCOPE = "out_of_scope"


REJECTION_REASONS = (
    "unknown_tool", "not_a_target", "outside_artifact", "empty_content", "duplicate_section",
    "unknown_section", "self_link", "too_many_links", "note_too_long", "invalid_text",
    "malformed_input", "no_intent",
)


class WeismannViolationError(PermissionError):
    """A write aimed outside /octavius/artifact and the agent's own state prim."""


class ThreadAffinityError(RuntimeError):
    """USD authoring was attempted from a thread other than the orchestrator's (D1)."""


class WritablePath(str):
    """A prim path proven to lie under /octavius/artifact, or to be the calling agent's own
    /octavius/agents/{agent_id}/state prim."""

    @classmethod
    def check(cls, path: str, agent_id: str) -> WritablePath:
        """Raise WeismannViolationError for /octavius/grammar, /octavius/intent and every
        other root."""


def tool_definitions(agent: AgentState, runtime: MemoryRuntime) -> tuple[dict, ...]:
    """The four write tools in fixed order, `strict: true`, with `section` enums limited to
    the agent's targets in display form (path without the /octavius/artifact/ prefix)."""


def parse_reply(agent: AgentState, reply: AgentReply,
                runtime: MemoryRuntime) -> tuple[list[Intent], list[Rejection]]:
    """Validate every tool call (§6.5) and map display paths back to absolute paths."""


@dataclass(frozen=True, slots=True)
class AppliedWrite:
    path: str
    attr: str
    digest: bytes
    length: int


def apply_intents(stage: Usd.Stage, agent: AgentState, layer: Sdf.Layer,
                  intents: Sequence[Intent], runtime: MemoryRuntime) -> list[AppliedWrite]:
    """Author intents into the agent's own sublayer with Sdf inside one Sdf.ChangeBlock.
    Raise ThreadAffinityError unless called on runtime.owner_thread (D1)."""
```

### 5.8 `src/memory/cadence.py`

```python
def gain_this_tick(stage: Usd.Stage, layer: Sdf.Layer, applied: Sequence[AppliedWrite],
                   previous: Mapping[str, bytes | None]) -> int:
    """Count target prims where this tick's write carried a digest different from the
    agent's previous opinion there, and the agent's layer is PropertyStack[0] after
    composition (D2, ARCH §3.3 'Semantic Gain this tick')."""


MEMO_HOLD_TICKS = 1  # refractory counter a held agent receives


def should_hold(memory: AgentMemory, request_digest: bytes) -> bool:
    """True only when the agent's last invocation ended in one of COMPLETED_OUTCOMES,
    produced gain_this_tick == 0, and the new request digest equals that invocation's."""


def count_down(agents: Sequence[AgentState], entered_this_tick: AbstractSet[str]) -> list[str]:
    """For each REFRACTORY agent not in entered_this_tick (D3 or D4 entries made this tick),
    apply tick_refractory; at zero set status ACTIVE. Return the ids that woke."""


def at_fixed_point(n_live: int, n_held: int, n_invoked: int,
                   heads_before: bytes, heads_after: bytes) -> bool:
    """True when no agent was invoked this tick, every live (non-concrescent) agent was
    held, at least one was, and the heads digest did not change. Live means neither
    concrescent nor halt-latched (Q1), so a latched agent never blocks the fixed point."""
```

Concrescence calls `enter_concrescence(stage, agent_id, agent_layer)` unchanged, so the metadata and fossil record look as they do today. The reason (`satiated` or `lifetime`) is recorded only in `TickReceipt.concrescences`. Status classification reuses `classify_agent_status(gain, local_gradient, cadence)` from `src/agent/satiety.py` unchanged. The memory path passes `gain_this_tick` where the legacy path passes standing ownership. The ARCH §3.4 table is the same.

### 5.9 `src/memory/runtime.py`

```python
@dataclass
class AgentMemory:
    layer_index: int
    last_request_digest: bytes = b""
    last_gain: int = -1           # -1 until the first completed invocation
    last_outcome: str = ""
    last_seen_tick: int = -1
    declared_done: bool = False   # the last reply called nothing_to_add
    lifetime_ticks: int = 0       # ticks in which the agent was invoked


class MemoryRuntime:
    """Everything the memory path keeps for one formation. Owned by FormationState."""

    config: MemoryConfig
    trail: Trail
    agents: dict[str, AgentMemory]
    planner: Planner            # PythonPlanner until M2; then open_planner(mode)
    sink: JsonlReceiptSink | None
    owner_thread: int             # threading.get_ident() at create()
    sealed_heads: bytes           # heads digest sealed at the last ADVANCE

    @classmethod
    def create(cls, stage: Usd.Stage, agents: Sequence[AgentState],
               layers: Mapping[str, Sdf.Layer], config: MemoryConfig) -> MemoryRuntime:
        """Register the root layer then each agent layer in stage sublayer order, observe
        every artifact path, seal the first heads digest, and call
        src.immune.macrophage.reset_history(). Opens the planner with open_planner and,
        when config.receipts_path is set, the JsonlReceiptSink. ValueError for an agent with
        no targets, and for a file-backed root layer, because compose_stage reloads it from
        disk and discards unsaved edits, sublayer paths included (A.6)."""

    def rebuild(self, stage: Usd.Stage) -> None:
        """Re-derive the current heads from the stage. Raise SheafBreachError if the rebuilt
        heads digest differs from sealed_heads. History and blobs are kept as they are; the
        stage no longer holds the specs they came from."""
```

### 5.10 `src/tick/orchestrator.py` (two additions) and `src/tick/memory_tick.py`

```python
class FormationState:
    def __init__(self, stage, grammar, agents, agent_layers, schema_paths,
                 memory: MemoryRuntime | None = None) -> None:
        """Existing body unchanged. Adds self.memory = memory and self.completion = ""."""


async def run_tick(state, llm_callable=None, immune_callable=None):
    if state.memory is not None:
        return await run_memory_tick(state, llm_callable, immune_callable)
    # existing body, unchanged below this line
```

```python
# src/tick/memory_tick.py
ImmuneCallable = Callable[[Usd.Stage, list[AgentState]], object]


async def run_memory_tick(
    state: FormationState,
    request_callable: RequestCallable | None = None,
    immune_callable: ImmuneCallable | None = None,
) -> FormationState:
    """The ten ARCH §7.1 phases with the memory path's semantics (§6.1). A None callable uses
    placeholder_request_callable. Before the first call of a formation, raises TypeError
    if request_callable does not take exactly one positional parameter, so a legacy
    (prompt, model, max_tokens) callable fails loudly instead of failing every agent."""
```

`run_formation` needs no change. It already loops on `state.completed`.

### 5.11 `src/llm/request_callable.py`

```python
@dataclass(frozen=True, slots=True)
class ToolCall:
    name: str
    input: dict


@dataclass(frozen=True, slots=True)
class AgentReply:
    tool_calls: tuple[ToolCall, ...]
    text: str
    stop_reason: str
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    cache_write_tokens: int


class RequestCallable(Protocol):
    async def __call__(self, request: AgentRequest) -> AgentReply: ...


async def anthropic_request_callable(request: AgentRequest) -> AgentReply:
    """One messages.create call: system blocks, one user message holding the stable block
    then the volatile block, the tool definitions, and tool_choice {"type": "auto"}.
    With request.thinking == "disabled", adds thinking={"type": "disabled"} (Appendix C). With
    request.cache_breakpoints, adds cache_control after the tools, the system and the stable
    block (M3). A tool_use block whose input fails to parse is dropped and counted. Output
    tokens in the receipt include any thinking tokens."""


async def placeholder_request_callable(request: AgentRequest) -> AgentReply:
    """Deterministic and stateless. One write_section for each display path in
    request.empty_targets, with the text "[placeholder {agent_id} {section}]". When
    empty_targets is empty, one nothing_to_add with reason "complete". It keeps no state
    between calls, so formations and tests cannot affect each other."""
```

Forced tool choice is not used, because it returns an error on Opus 5.5 and Sonnet 5.5 (Appendix C). A reply with no valid tool call takes the `no_intent` path in §6.5.

### 5.12 `src/llm/anthropic_callable.py` (M0, Decision 4)

```python
MODEL_MAP: dict[str, str]  # updated ids, see Decision 4

def resolve_model(model_shorthand: str) -> str:
    """Unchanged contract. Before MODEL_MAP, reads OCTAVIUS_MODEL_HAIKU,
    OCTAVIUS_MODEL_SONNET or OCTAVIUS_MODEL_OPUS for the matching shorthand."""


def thinking_param() -> dict | None:
    """Reads OCTAVIUS_THINKING. Unset or empty: None, and no field is sent. "disabled":
    {"type": "disabled"}. Any other value: ValueError naming the variable."""
```

`anthropic_callable` and the E0 legacy arm (§8.7) both call `thinking_param()`. Unset or empty, the request is the one sent today. `disabled` adds `thinking={"type": "disabled"}`, the same setting the memory path sends, so E0 and E1 run under the same model settings. Any other value raises ValueError naming the variable on the first call.

The existing `OCTAVIUS_MODEL_OVERRIDE` (`scripts/first_formation_live.py:81-103`) sets every rule to one shorthand. E0 and E1 use it, set to `haiku`, which the new map resolves to `claude-haiku-5-5`. The three `OCTAVIUS_MODEL_*` variables do a different job: each points one tier at any model id without a code change, which E2 and later model swaps use. Appendix C records that Haiku 5.5 accepts `disabled` only at `high` effort or below; the first M0 task is to confirm, against the official thinking documentation, that the default effort qualifies, and to record the answer in the M0 FORGE commit message before E0 runs.

### 5.13 `src/memory/_native.py` and `src/memory/kernel.py` (M2)

```python
class NativeMode(StrEnum):
    AUTO = "auto"
    OFF = "off"
    REQUIRE = "require"


class NativeConfigError(ValueError): ...
class NativeUnavailableError(RuntimeError): ...
class NativeSeamError(RuntimeError): ...

SUPPORTED_APIS = frozenset({1})


def resolve_mode(explicit: str | None) -> NativeMode:
    """explicit wins. Otherwise OCTAVIUS_NATIVE, stripped and lower-cased: unset, "", "1",
    "true", "on", "yes", "auto" -> AUTO; "0", "false", "off", "no" -> OFF; "require" ->
    REQUIRE; anything else -> AUTO with one RuntimeWarning per process."""


@dataclass(frozen=True, slots=True)
class WheelInfo:
    state: str            # "loaded" | "absent" | "broken" | "incompatible" | "not_probed"
    version: str
    api: int
    path: str
    sha256: str           # of the extension module file


def probe() -> WheelInfo:
    """Import octavius_native once per process under a lock and classify it.
    OFF never calls probe()."""


def native_status() -> dict[str, object]:
    """mode, mode source, wheel info, native_calls, fallbacks by reason, demoted."""


class Planner(Protocol):
    name: str  # "python" | "native"

    def plan(self, graph: SectionGraph, specs: Sequence[AgentViewSpec],
             inputs: PlanInputs) -> list[ViewPlan]: ...


class PythonPlanner:
    """name = "python". plan() calls src.memory.graph.plan_views."""


class NativePlanner:
    """name = "native". plan() flattens the inputs to ints, calls octavius_native.plan_views,
    and rebuilds ViewPlan records. Under AUTO, an exception from the wheel is answered by
    PythonPlanner for that call and demotes the formation to PythonPlanner (§6.6)."""


def open_planner(mode: NativeMode) -> Planner:
    """OFF -> PythonPlanner. AUTO -> NativePlanner if probe() is "loaded", else PythonPlanner.
    REQUIRE -> NativePlanner, or NativeUnavailableError."""
```

### 5.14 `rust/octavius_native/` (M2)

```
rust/octavius_native/
  Cargo.toml       name "octavius_native", version "0.1.0", edition "2021", publish = false
                   crate-type = ["cdylib", "rlib"]
                   pyo3 = { version = "0.30.1", features = ["abi3-py312", "extension-module"] }
                   [profile.release] opt-level = 3, lto = "thin", codegen-units = 1
  pyproject.toml   build-backend maturin (>=1.7,<2); module-name "octavius_native";
                   classifier "Private :: Do Not Upload"
  .gitignore       target/
  src/lib.rs       #![forbid(unsafe_code)]; pure pub fns; thin #[pyfunction] wrappers
```

```rust
pub const NATIVE_API: u32 = 1;

pub struct Graph {
    parent: Vec<u32>,        // ids in sorted-path order, so every parent precedes its children
    link_offsets: Vec<u32>,  // CSR adjacency of relationship edges, both directions
    link_targets: Vec<u32>,
}

pub fn build_graph(parent: &[u32], links: &[(u32, u32)]) -> Result<Graph, GraphError>;

pub struct Spec { pub targets: Vec<u32>, pub read_scope: u32, pub budget: u64 }

pub struct Inputs {
    pub cost: Vec<[u64; 3]>,     // FULL, EXCERPT, HEADLINE
    pub path_bytes: Vec<u64>,
    pub dup_fixed: u64,
    pub digest_ids: Vec<i64>,
    pub full_distance: u32,
}

pub struct PlanItem { pub path: u32, pub level: u8, pub distance: u32, pub cost: u64, pub duplicate_of: i64 }
pub struct Plan { pub items: Vec<PlanItem>, pub used: u64, pub omitted: u32, pub over_budget: bool }

pub fn plan_views(graph: &Graph, specs: &[Spec], inputs: &Inputs) -> Result<Vec<Plan>, PlanError>;
```

The Python surface is `octavius_native.plan_views(parent, links, specs, cost, path_bytes, dup_fixed, digest_ids, full_distance)` with lists of ints and tuples of ints, plus `octavius_native.NATIVE_API` and `octavius_native.__version__`. Interning stays in Python, so no string crosses the seam. pyo3 is the only dependency, as in the sibling crate.

The heads digest, gain, intents and rendering stay in Python. `hashlib` is already exact and fast for a few thousand records, so moving them would buy neither speed nor a guarantee.

---

## 6. Internal Structure

### 6.1 Data Flow, Phase by Phase (memory path)

1. **COMPOSE.** `compose_stage(stage)`, unchanged. Anonymous stages are not reloaded, so anonymous layer edits are retained.
2. **MEASURE.** `take_snapshot` reads every artifact path once, plus each agent's note and the resolvin names (§6.2). `trail.record` appends changed heads. If any head now differs from the head sealed at the last ADVANCE, the stage changed outside the tick: `SheafBreachError` is raised, or logged when `sheaf_check = "log"`. The global gradient is unchanged. The absorbing-state check is the legacy one, except that its active count leaves out halt-latched agents (Q1), and the absorbing state still completes the formation here, as it does today.
3. **DISTRIBUTE.** A halt-latched agent is skipped, as on the legacy path: it is not invoked, not held and keeps its status, and the receipt lists it in `latched`. For each other ACTIVE agent: if `config.enforce_max_ticks` is set and the agent has been invoked `rule.max_ticks` times, it concresces with reason `lifetime` and is skipped. Otherwise compute its local gradient and collect one `AgentViewSpec`. The planner runs once for all agents. Each plan is rendered and turned into an `AgentRequest`. If `config.memo_hold` is set and `should_hold` is true, the agent is held: no call is made, the outcome is `memo_held`, and the agent becomes REFRACTORY with counter `MEMO_HOLD_TICKS` (§6.4(c)).
4. **INVOKE and 5. COLLECT.** `asyncio.gather` over the request callable, each wrapped in `asyncio.wait_for(…, config.call_timeout_s)`, which defaults to `AGENT_TIMEOUT_SECONDS` (30 s). No USD access happens in this phase (D1). A timeout or an exception returns None (D3).
6. **AUTHOR.** In fixed agent order: `parse_reply`, then `apply_intents` on the orchestrator thread inside one `Sdf.ChangeBlock`. `record_write(agent_id, path)` is called for every applied write, on every target. Rejections go to the receipt.
7. **EVALUATE.** `compose_stage`, then observe the written paths. For each agent invoked this tick that returned a reply: compute `gain_this_tick`, then `update_cadence(cadence, gain_t, local_gradient, rate)` and `classify_agent_status(gain_t, local_gradient, cadence)`. FRUSTRATED leads to `enter_refractory(rule.refractory_ticks)` (D4). SATIATED leads to `enter_concrescence`. Resolvins are emitted here with `emit_resolvin(stage, agent_id, tick, gain_t, rate)`, because gain is only known after the post-author compose. ARCH §7.1 lists resolvin writes under AUTHOR; emitting them in EVALUATE keeps them inside the same tick, so the sheaf holds. Last, `count_down` runs: every REFRACTORY agent that did not enter refractory through D3 or D4 in this tick counts down by one with `tick_refractory`, and returns to ACTIVE at zero. A timed-out agent therefore misses exactly one tick and a frustrated one misses `rule.refractory_ticks` ticks, as D3 and D4 say. A held agent returns to ACTIVE in the same tick, so its hold is checked again at the next DISTRIBUTE. Agents are not re-classified while refractory, which keeps the intent of commit `e4fa2e0` (F14).
8. **IMMUNE.** `immune_callable(stage, agents)`, unchanged signature.
9. **QUORUM.** `check_quorum(count_resolvins(stage), n_active, alpha)`. The memory path counts resolvin prims, so the counter and the namespace agree (F7).
10. **ADVANCE.** Increment the tick. Re-observe everything the trail covers (§6.2), which catches any write made in IMMUNE or QUORUM, and seal the heads digest. Write the `TickReceipt`. Completion is checked in this order: no live agent remains, because every agent is concrescent or halt-latched (`all_concrescent`), then the fixed point (`fixed_point`, §6.4(d)). The absorbing state is checked at MEASURE. A halt-latched agent is not live (Q1): it does not hold any completion route open, and the receipt that completes the formation names it in `latched`. QUORUM's `n_active` is unchanged from the legacy path.

### 6.2 Digest and Integer Discipline

- **What the trail covers.** The `content` attribute and the `octavius:*` relationships of every prim under `/octavius/artifact`, the `octavius:note` attribute of every agent's state prim, and the set of resolvin prim names under `/octavius/resolvins` (`observe_resolvins`), so a resolvin emitted outside the tick is caught at the next MEASURE. Resolvin attribute values, agent metadata, the fossil record and the immune log are written by the tick itself through the stage API and are not part of the heads digest.
- **Value digest.** `sha256(value.encode("utf-8"))`. A string that cannot be encoded (a lone surrogate) is rejected at parse time with `invalid_text` and never reaches USD.
- **Relationship digest.** For each relationship opinion, `sha256` over the spec's list-op items in the order explicit, prepended, appended, deleted, each item written as its op name, a tab, the target path and a newline. The opinion's `length` is the number of items.
- **Heads digest, level one.** Records are sorted by `(path, attr)` as UTF-8 bytes. Each record is `path + b"\x00" + attr + b"\x00"`, then for each opinion strongest first: `layer_index` as 4-byte big-endian, the 32-byte digest, and `length` as 8-byte big-endian. Records are grouped by the first path component under `/octavius/artifact`. The artifact root's own records go in group `/`, agent notes in group `~agents` and the resolvin record in group `~resolvins`; neither `/` nor `~` can appear in a USD prim name, so these never collide with a section. Each group is hashed.
- **Heads digest, level two.** `sha256(b"octavius-heads-v1" + concatenation of (group name + b"\x00" + group digest) in group-name order as UTF-8 bytes)`. The two levels let a breach report name the section that changed.
- **Numbers across seams.** Gradients cross as parts per million. Costs and budgets are byte counts. No float crosses the native seam.

### 6.3 View Planning (the oracle, and the specification the Rust copy must match)

**Distance.** ARCH §4.2 defines `read_scope` as the "composed stage read radius in parent levels" (`ARCHITECTURE.md:342`). The planner measures distance the same way. A target has distance 0. A prim one relationship edge from a target, in either direction, has distance 1. Any other prim's distance is the fewest parent levels an agent must climb from one of its targets to reach an ancestor it shares with that prim, and at least 1, so a target's descendants are at distance 1. A sibling leaf in the target's section is at distance 1; a leaf in another top-level section of the patent skeleton is at distance 2. Computed in one pass: let `up[a]` be the fewest levels from any target up to `a` (0 for a target, unbounded for a prim that is no target's ancestor). Because path ids follow sorted path order, every parent precedes its children, so `climb[p] = min(up[p], climb[parent[p]])` in id order, with `climb[root] = up[root]`. Then `dist[p]` is 0 for a target, 1 for a prim linked to a target, and `max(1, climb[p])` otherwise. Links are applied after the pass and only to the linked prim itself; its children keep their tree distance, and links are never followed further.

**Rendered forms.** Python renders, and `plan_inputs` computes each form's exact byte count from the same strings, so the plan's `used_bytes` equals the rendered length. A path with no text (an empty leaf or a container) renders its HEADLINE line at every level, so its three costs are equal. A path whose text is no longer than `excerpt_bytes` renders EXCERPT in its FULL form, so its EXCERPT cost equals its FULL cost.

```
FULL       [{display path}]\n{text}\n\n
EXCERPT    [{display path}] first {k} of {n} bytes\n{text cut at k bytes, on a UTF-8 boundary}\n\n
HEADLINE   [{display path}] {n} bytes, last changed tick {t}\n            (populated leaf)
           [{display path}] empty\n                                     (unpopulated leaf)
           [{display path}] section with {c} subsections\n               (container)
DUPLICATE  [{display path}] identical to [{earlier display path}]\n
```

**Algorithm, per spec in input order.**

1. Compute the distance of every path id from the agent's targets, as defined above.
2. Add every target, in ascending path id, whatever the budget. A target whose `digest_id` is not -1 and matches an earlier item in the plan is added as DUPLICATE of that item; every other target is added at FULL. These are the agent's own memory and are never cut. If their total exceeds the budget, set `over_budget`.
3. Order all other path ids by `(distance, path_id)`.
4. For each candidate: if its `digest_id` is not -1 and matches an earlier item in the plan that shows its text (FULL or EXCERPT), try DUPLICATE of the first such item, then HEADLINE. Otherwise the desired level is FULL at `distance <= min(full_distance, read_scope)`, else EXCERPT at `distance <= read_scope`, else HEADLINE. FULL is capped at `read_scope` (Q2), so `read_scope` is always the read radius ARCH §4.2 defines: nothing beyond it renders more than a headline. The planner tries the desired level, then each lower level down to HEADLINE. The first level whose cost fits the remaining budget is taken. If none fits, the candidate counts in `omitted`.
5. Return the items in plan order with `used_bytes`.

The pseudocode below is normative. Where it and the prose differ, the pseudocode wins, and the Rust copy follows it line for line. `sat_add` saturates at `2**64 - 1`, so the Python oracle and the `u64` Rust copy agree on budgets near the maximum.

```
plan(spec, graph, inputs):
    dist  = graph.distances(spec.targets)            # targets: strictly ascending, no repeats
    items = []; used = 0; shown = {}                  # shown: digest_id -> first path id with text
    for t in spec.targets:
        d = digest_ids[t]
        if d >= 0 and d in shown:
            q = shown[d]; c = dup_fixed + path_bytes[t] + path_bytes[q]
            items.append(ViewItem(t, DUPLICATE, 0, c, q))
        else:
            c = cost[t][FULL]; items.append(ViewItem(t, FULL, 0, c, -1))
            if d >= 0: shown[d] = t
        used = sat_add(used, c)                       # targets are never cut; saturates at u64 max
    over_budget = used > spec.budget_bytes
    omitted = 0
    for p in sorted(non-target ids, key=(dist[p], p)):
        d = digest_ids[p]
        if d >= 0 and d in shown:
            q = shown[d]
            tries = [(DUPLICATE, dup_fixed + path_bytes[p] + path_bytes[q], q),
                     (HEADLINE, cost[p][HEADLINE], -1)]
        else:
            start = FULL if dist[p] <= min(full_distance, spec.read_scope)
                    else EXCERPT if dist[p] <= spec.read_scope else HEADLINE
            tries = [(lvl, cost[p][lvl], -1) for lvl in (FULL, EXCERPT, HEADLINE) if lvl >= start]
        for (lvl, c, q) in tries:
            if fits(used, c, spec.budget_bytes):      # used + c <= budget; an overflow never fits
                items.append(ViewItem(p, lvl, dist[p], c, q)); used = used + c
                if lvl in (FULL, EXCERPT) and d >= 0 and d not in shown: shown[d] = p
                break
        else:
            omitted = omitted + 1
    return ViewPlan(spec.agent_id, items, spec.budget_bytes, used, omitted, over_budget)
```

A scratch transcription of this pseudocode, run on the patent skeleton with 3,500-byte sections, gives 14,009 bytes for the prior-art view with nothing omitted (§5.2). It also gives DUPLICATE for the second of two equal targets, no DUPLICATE among empty paths at tick 0, HEADLINE at distance 1 with `read_scope = 0`, only the targets under a 1-byte budget, and FULL at distance 1 for a linked section whose sibling stays at distance 2.

**Costs.** `cost[p]` holds the exact rendered bytes of FULL, EXCERPT and HEADLINE for path `p`. A DUPLICATE of `q` costs `dup_fixed + path_bytes[p] + path_bytes[q]`, where `dup_fixed` is the byte length of the fixed text `[] identical to []\n`. All arithmetic is on unsigned 64-bit integers, and "fits" means `used + cost <= budget`.

**Rendering order.** The renderer groups items into stable (winning digest unchanged since the agent's last invocation) and volatile (changed), then sorts each group by path id. Reordering does not change the byte total. Stable-first order is what makes the prefix cacheable in M3.

**What changes for the patent grammar at V1.** Each rule's agents target every leaf of their own section, so each agent sees its own section in full. The leaves of the other two sections sit two parent levels away, inside `read_scope` 2 (prior art, specification) and 3 (claims), so they render as 600-byte excerpts. Today the agent sees only `0 descendant prims, 1 authored attrs` for them (F5). Each blob appears once in a view, not once per target (F4). Every rule's `read_scope` is at least `full_distance`, so the cap above changes nothing at V1.

### 6.4 Cadence Rulings (Decision 1)

**(a) Gain means gain this tick.** ARCH §3.3 defines v as "Semantic Gain this tick (composed structural diff, NOT token count)" (`ARCHITECTURE.md:245`). The memory path counts target prims where the agent authored a new digest this tick and won `PropertyStack[0]`. Re-authoring identical text is not gain. Standing ownership stays available as `compute_semantic_gain`, and the legacy path keeps using it.

**(b) An explicit way to say "done".** The `nothing_to_add` tool replaces the `[SECTION COMPLETE]` sentinel. In the memory path the sentinel, sent as the whole content of a write, is treated as `nothing_to_add` and never authored (F3).

**(c) Memo hold, inside refractory.** D4 retries a frustrated agent because, in its own words, "on wake, mean field will have changed". When an agent wakes, its last completed invocation produced no gain, and its new request digest equals that invocation's, the mean field did not change and the call would repeat itself. The agent is held instead: it makes no call, is REFRACTORY for this tick with counter `MEMO_HOLD_TICKS` (1), and is checked again at the next DISTRIBUTE. No status is added. The digest compared is `AgentRequest.state_digest`, which covers what the agent would see (each item's level and text digest, in path-id order) and its status block, but not how the items split into stable and volatile. The status block carries the agent's own note, so a new note means a call, not a hold. A wake after a call that itself saw changed items is held when nothing has changed since that call. A timeout or an error never leads to a hold, so transient failures are always retried.

**(d) Fixed point and lifetime.** A tick in which no agent is invoked, every live agent (neither concrescent nor halt-latched) is held, and the heads digest is unchanged completes the formation with `completion = "fixed_point"`, and the residual gradient is reported. An agent still counting down blocks the fixed point until it wakes and is either held or invoked. With `config.enforce_max_ticks` (the default), `rule.max_ticks` becomes each agent's lifetime cap: an agent invoked `max_ticks` times concresces with reason `lifetime`. A halt-latched agent is not live (Q1, §10). It is never invoked or held, and it does not count toward any completion route, so halting one agent no longer holds the whole formation open until `run_formation`'s 50-tick limit, as it does on the legacy path. Its status is left as it was, nothing is authored for it, and the completing receipt names it. If its latch is cleared before the formation completes, it is live again and is invoked at the next DISTRIBUTE when ACTIVE.

**(e) Refractory ends.** The memory path counts refractory down for agents it did not invoke and wakes them at zero (§6.1, step 7). Without this, D4's retry never happens (F14), and a single timeout keeps a formation from completing.

**Submission versus satiety is unchanged.** Zero gain with a positive local gradient is FRUSTRATED, which leads to refractory and retry. Zero gain with a zero local gradient is SATIATED.

**Walkthrough with the placeholder callable.** The placeholder writes each of the agent's own targets that is still empty and otherwise calls `nothing_to_add` (§5.11). Tick 0 makes six calls; every target is empty, so each agent writes all of its targets. The three winners gain and stay ACTIVE. The three shadowed siblings have zero gain and zero local gradient, so they concresce, as they do today. Tick 1 makes three calls. Each winner's targets now hold its text, so each reply is `nothing_to_add`. Zero gain and zero local gradient make all three SATIATED, so all six agents are concrescent and the formation completes at `tick_count = 2` after 9 calls. The legacy path makes 78 calls over 25 ticks and does not complete.

**With a live model** the count depends on when each agent calls `nothing_to_add`. The worst case is bounded by `max_ticks`: 15 for prior art and 20 for claims and specification, against the script's cap of 25. M1 measures the real number (§8.7).

### 6.5 Tool Surface (Decision 3)

**Write intents are the model's output.** Each tick's request is built fresh, so no unanswered tool call ever sits in a message history. Tools are defined with `strict: true` and keep a fixed order, so the definitions stay byte-identical across ticks.

| Tool | Input | Validation | Effect in AUTHOR |
|---|---|---|---|
| `write_section` | `section` (enum of the agent's targets), `content` | Non-empty after stripping. The first write per section per tick wins; later ones are rejected as `duplicate_section`. Whole-content `[SECTION COMPLETE]` becomes `nothing_to_add`. | `content` String attribute on the target prim, in the agent's sublayer |
| `link_sections` | `from` (enum of targets), `to` (artifact display path), `relation` (enum) | `to` exists and differs from `from`; at most `max_links_per_tick` | Relationship `octavius:{relation}` on `from`, list-op append of `to`, in the agent's sublayer |
| `note_to_self` | `text` | At most `note_max_bytes`; longer notes are rejected, not truncated | `octavius:note` String attribute on `/octavius/agents/{id}/state`, in the agent's sublayer |
| `nothing_to_add` | `reason` (`DoneReason`) | None | Sets `declared_done`. Writes nothing. |

**A reply with no valid tool call.** If the agent has exactly one target and the text is non-empty, the text is treated as `write_section` for that target and the call's outcome is `text_fallback`. Otherwise the outcome is `no_intent`, nothing is authored, and gain is zero.

**A truncated reply.** When `stop_reason` is `max_tokens`, complete tool calls are applied and the partial one is dropped. The receipt marks `truncated`. There is no retry inside the tick, because the CFL cap is physics.

**The read round (M3, opt-in).** It is enabled when `config.read_round` is true and the rule's `tool_budget` contains `"memory_read"`. The tools are `read_section(path)`, `what_changed(since_tick)` and `section_history(path)`. They are served from the tick's `Snapshot`, so they see composed state only. `section_history` returns, for each change of the composed value, the tick, a digest prefix and the length, and full text, from the trail's blob store, only for opinions the agent itself authored. Neither a peer's text nor a peer's identity reaches another agent, because both would come from peer layers, not composed state (rule 3). There is at most one read round per agent per tick. Output tokens across both rounds share `MAX_TOKENS_PER_TICK`, and one timeout covers both. Prefetch stays the default, because at V1 scale the view already holds what these tools would fetch.

### 6.6 The Native Seam (Decision 2)

- **Admission gate.** The crate merges only if all three hold on this machine: plans are bit-identical to the oracle on the conformance suite; the native planner is at least 10 times faster than the oracle planner at 200 agents and 2,000 prims; and it saves at least 100 ms per tick there. If any fails, the measurement is recorded in the M2 CRUCIBLE commit message and in a new "Native planner" section of `README.md`, and the crate does not merge.
- **Loader.** One module, `src/memory/_native.py`, following the sibling pattern of modes, classification, `NATIVE_API` and `native_status` (Appendix B.2). No code is imported from the sibling repository.
- **Fallback.** In AUTO, a native error makes the oracle answer that call, demotes the planner to Python for the rest of the formation, and counts the fallback. In REQUIRE the same error raises `NativeSeamError` in DISTRIBUTE, before any USD write.
- **Where the wheel lives.** It is installed into the Octavius `.venv` only, never into Houdini's Python. SYNAPSE's worker runs `python -I`, imports only `src.stage`, and never loads the wheel.
- **Tools.** `maturin` (>=1.7,<2) is a build-time tool installed into `.venv` for M2 only. It is not a runtime dependency, and `pyproject.toml`'s `dependencies` do not change. The pyo3 version matches the sibling crate's, which builds on this machine. `Cargo.lock` is committed.
- **Build.** Every path is relative to the repository root, and every command runs there: `cargo test --release --manifest-path rust/octavius_native/Cargo.toml`, then `.venv\Scripts\maturin build --release -m rust/octavius_native/Cargo.toml -o dist`, then `.venv\Scripts\python -m pip install --force-reinstall dist\octavius_native-0.1.0-cp312-abi3-win_amd64.whl`. The root `.gitignore` already ignores `dist/`; the crate's own `.gitignore` adds `target/`.
- **Verification.** Verify by commit and by the extension file's sha256 from `native_status()`, never by the version string.

### 6.7 Dependencies

- **`src/memory/*` imports:** the standard library (`hashlib`, `dataclasses`, `enum`, `threading`, `json`, `os`, `time`, `collections`, `contextlib`), `pxr` (`Sdf`, `Usd`), `src.stage.topology`, `src.stage.composer`, `src.stage.gradient`, `src.agent.*`, `src.grammar.parser.GrammarRule`, `src.resolvin.emitter`, `src.resolvin.sensor`, `src.immune.macrophage`. Of the new files, only `src/llm/request_callable.py` imports `anthropic`; the package already imports it through `src/llm/__init__.py:3`, which is why importing the orchestrator takes about a second (A.8).
- **`src/tick/memory_tick.py` also imports:** `src.tick.invoker` (`AGENT_TIMEOUT_SECONDS`, `MAX_TOKENS_PER_TICK`), `src.tick.quorum`, `src.grammar.transform`, and `FormationState` from `src.tick.orchestrator`. `src/memory/views.py` imports `resolve_model` from `src.llm.anthropic_callable`.
- **No import cycle.** `src/tick/orchestrator.py` imports `run_memory_tick` inside `run_tick`, on the memory branch only, and imports `MemoryRuntime` under `TYPE_CHECKING` for the annotation. `memory_tick` can then import `FormationState` at module level.
- **Shared request types.** `AgentRequest` (§5.6), `ToolCall` and `AgentReply` (§5.11) are defined in `src/memory/types.py` and shown next to their use for reading. `src/llm/request_callable.py` imports them from there, so `src.memory` never imports `src.llm.request_callable`.
- **Imported by:** `src/tick/memory_tick.py`, `src/tick/orchestrator.py` (the `MemoryRuntime` type), `src/llm/request_callable.py` (the request types), `src/mcp/tools.py` (M4), `scripts/bench_substrate.py`, `scripts/eval_formation.py`.
- **Never imported by:** anything under `src/stage/`. A test enforces this (§8.1).
- **Not imported from:** Moneta, Harlo or SYNAPSE. Patterns are reused; code is not.

### 6.8 USD Prim Paths Touched

| Path | Access | Layer | Phase |
|---|---|---|---|
| `/octavius/artifact/**` attribute `content` | Read composed value and `PropertyStack` | All | MEASURE, EVALUATE, ADVANCE |
| `/octavius/artifact/**` attribute `content` | Write | Calling agent's sublayer | AUTHOR |
| `/octavius/artifact/**` relationships `octavius:depends_on`, `octavius:supports`, `octavius:contradicts` | Read composed targets; write list-op append | Calling agent's sublayer | MEASURE; AUTHOR |
| `/octavius/agents/{id}/state` attribute `octavius:note` | Write | That agent's sublayer | AUTHOR |
| `/octavius/agents/{id}/state` attribute `octavius:note` | Read composed, own agent only | All | DISTRIBUTE |
| `/octavius/resolvins/{agent_id}_{tick}` | Write via `emit_resolvin` | Stage edit target (root) | EVALUATE |
| `/octavius/agents/{id}/metadata`, `/octavius/fossil_record/{id}` | Write via `enter_concrescence` | Stage edit target (root) | EVALUATE |
| `/octavius/grammar/**`, `/octavius/intent/**` | Never written; `WritablePath` rejects them | None | None |

Relationships do not count as populated content: `_is_populated` reads attributes only, so links never move the gradient.

---

## 7. Edge Cases

1. **An agent with no targets.** `MemoryRuntime.create` raises ValueError naming the agent. It would have no write tools and nothing to own.
2. **A target prim missing from the stage.** The snapshot treats it as an empty leaf. A write creates the spec with `Sdf.CreatePrimInLayer`, as the legacy path does.
3. **Re-authoring identical text.** The digest equals the agent's previous opinion, so it is not gain.
4. **Two agents write identical text to one target.** Both digests match. Only the stronger sublayer wins `PropertyStack[0]`, so only it gains.
5. **`nothing_to_add` while the local gradient is positive.** Gain is zero and the gradient is positive, so the agent is FRUSTRATED (D4). `declared_done` never overrides the physics.
6. **A reply truncated at `max_tokens`.** Complete calls apply, the partial call is dropped, and the receipt marks `truncated`.
7. **A timeout or an exception.** Forced refractory for one tick (D3). The agent is not invoked on the next tick and is invoked on the tick after, even if its digest is unchanged.
8. **An unknown tool name or malformed input.** Rejected as `unknown_tool` or `malformed_input`. Other calls in the same reply still apply.
9. **A link to a missing path, to itself, or from a non-target.** Rejected as `unknown_section`, `self_link` or `not_a_target`.
10. **Link cycles.** Allowed. Links count as one hop and are never followed further, so a cycle cannot loop.
11. **More than `max_links_per_tick` links.** The first ones in reply order are kept; the rest are rejected as `too_many_links`.
12. **A note longer than `note_max_bytes`.** Rejected as `note_too_long`, never truncated.
13. **The sentinel inside longer text.** Written as text. Only whole-content sentinels are special.
14. **Text that cannot be UTF-8 encoded.** Rejected as `invalid_text`.
15. **Own targets larger than the budget.** All targets render FULL, `over_budget` is set, and the receipt carries it. An agent's own memory is never cut.
16. **A budget smaller than any headline.** Only the targets are planned; every other path counts in `omitted`.
17. **A path added mid-formation.** The snapshot sees a new path set and rebuilds the tree. Trail entries for existing paths keep their history.
18. **A write in IMMUNE or QUORUM.** Re-observation at ADVANCE records it before sealing, so it is not a breach.
19. **An out-of-band edit between ticks.** An Sdf edit to any layer between ticks shows up at the next MEASURE and raises `SheafBreachError` under the default setting. The memory path runs only on an anonymous root layer: on a file-backed root, `compose_stage` reloads the layer from disk and discards every unsaved edit, the topology included (A.6), so `MemoryRuntime.create` refuses it. M4 writes durable copies instead of making the root file-backed.
20. **`apply_intents` from another thread.** Raises `ThreadAffinityError` before any write (D1).
21. **`rule.max_ticks = 0`.** The agent concresces with reason `lifetime` before its first call.
22. **A negative `read_scope`.** ValueError when the spec is built.
23. **Two formations in one process.** Each `MemoryRuntime` owns its trail. The macrophage's module-global write history is reset by `MemoryRuntime.create`, so one formation runs per process at a time, as it does today.
24. **Native wheel absent, broken or of an unsupported API.** AUTO uses the oracle and reports why in `native_status()`. REQUIRE raises `NativeUnavailableError` when the planner opens.
25. **`OCTAVIUS_NATIVE` set to an unknown value.** AUTO, with one RuntimeWarning per process.
26. **A native error mid-formation.** AUTO falls back and demotes; REQUIRE raises `NativeSeamError` before AUTHOR.
27. **Resume after a crash (M4).** A partial last manifest line is ignored, and the formation resumes from the last complete tick.
28. **Timeouts in a row.** Each timeout starts a new one-tick refractory. A timed-out call counts as an invocation toward `rule.max_ticks`, so an agent that always times out concresces with reason `lifetime`.
29. **A hold while another agent counts down.** No fixed point is declared until the counting agent wakes and is either held or invoked.
30. **A halt-latched agent.** It is skipped at DISTRIBUTE and listed in the receipt's `latched`. It is not live (Q1), so the other agents proceed and the formation completes without it, naming it in the completing receipt. If every agent is latched, no live agent remains and the formation completes as `all_concrescent` at that tick's ADVANCE with no calls. Cleared before completion, a latched ACTIVE agent is invoked at the next DISTRIBUTE.
31. **A spec from an unregistered layer.** The session layer, or a sublayer inserted after `create`, is out of band: `SheafBreachError` under `sheaf_check = "raise"`; under `"log"` the layer is registered, logged and observed.
32. **A legacy callable passed to a memory formation.** `run_memory_tick` raises TypeError before the first call, instead of turning every call into an error that counts toward the lifetime cap.
33. **A repeated or unsorted target.** `AgentViewSpec` raises ValueError, and the native planner rejects the same input.
34. **`read_scope` below `full_distance`.** FULL is capped at `read_scope` (Q2), so with `read_scope = 0` every prim other than the agent's targets renders as a headline or a DUPLICATE line. No V1 rule has this shape.
35. **A shadowed write by a weaker layer.** The trail records the new stack, so the sheaf check and history see it, but the winning digest is unchanged, so `changed_tick`, other agents' views and their state digests do not move.

---

## 8. Test Strategy (for CRUCIBLE) and Evaluation Plan

### 8.1 Invariants (run on every commit)

- **Legacy suite.** All 138 existing tests pass with no change to any of them.
- **Legacy prompt snapshot.** `build_agent_prompt` output for a fixed agent and stage matches a stored golden string byte for byte.
- **SYNAPSE envelope.** A subprocess runs `python -I -B -c "import sys; sys.path.insert(0, root); import src.stage; print(sorted(sys.modules))"`. The module set equals the baseline captured before M0, and contains no `pydantic`, `anthropic`, `src.memory` or `octavius_native`. Module-set equality is the per-commit invariant. Start-up time is a benchmark, not an invariant: `scripts/bench_substrate.py --startup` records the median of 5 runs at each milestone and fails only above 1,000 ms, a quarter of SYNAPSE's 4.0 s budget. CRUCIBLE's repeat of this command gave batch medians from 169 to 361 ms on this shared machine (A.8), so a ratio gate would fail on noise.
- **Frozen files.** `git diff --stat 2f75e8e -- src/stage src/__init__.py` is empty.

### 8.2 Physics Tests (C7: verify the physics, not only the code)

1. **Attractor basin.** The placeholder memory formation completes at `tick_count = 2` with 9 calls, every agent concrescent, and `completion = "all_concrescent"`.
2. **Submission versus satiety.** A shadowed agent whose target is still unpopulated at the stronger layer is FRUSTRATED and refractory, not concrescent. A shadowed agent whose target is populated is SATIATED.
3. **Steric hindrance.** Two agents write different text to one target in the same tick. Only the stronger sublayer gains, and the weaker one's text is in its own layer and absent from the composed value.
4. **Sheaf integrity.** An `Sdf` edit to an agent layer between ticks raises `SheafBreachError` at the next MEASURE, and so does an `emit_resolvin` call between ticks. The same edit made through `apply_intents` inside AUTHOR does not.
5. **Weismann barrier.** A write aimed at `/octavius/grammar/...` or `/octavius/intent/...` is rejected and no spec appears in any layer. `WritablePath.check` raises `WeismannViolationError`.
6. **D1.** `apply_intents` called from a `threading.Thread` raises `ThreadAffinityError`, and the layer is unchanged.
7. **D3.** With `call_timeout_s = 0.05`, a callable that sleeps past it sends the agent to refractory. It is not invoked on the next tick and is invoked on the tick after, with an unchanged digest.
8. **D4 and memo hold.** A frustrated agent with `refractory_ticks = 2` is not invoked for two ticks. On the third it is held when nothing it would see and nothing in its status block has changed since the call that frustrated it, even though that call itself saw changed items; it is invoked when anything changed. One frustration sets up each branch.
9. **Fixed point.** A formation whose live agents are all held in one tick, with an unchanged heads digest, completes with `completion = "fixed_point"` and reports the residual gradient. With one agent still counting down, it does not complete until that agent wakes.
10. **Lifetime cap.** An agent that writes new text on every call concresces after exactly `rule.max_ticks` invocations.
11. **Refractory ends.** The scenario of A.9 (one agent fails on tick 0) run on the memory path invokes that agent again on tick 2, and the formation completes.
12. **Halt latch.** A latched agent is never invoked or held, the other agents proceed, and the formation completes without it, with the agent named in the completing receipt's `latched` and its status unchanged. Cleared before completion, the agent is invoked at the next DISTRIBUTE. With every agent latched, the formation completes at the first ADVANCE with no calls.
13. **Placeholder isolation.** Two placeholder formations run back to back in one process, in either order, and both complete at `tick_count = 2` with 9 calls.

### 8.3 Memory Tests

- **No loss.** After a `nothing_to_add` reply, and after a whole-content sentinel, the previous content is still the composed value.
- **No repetition.** Three targets receive three different contents, and no rendered view contains the same blob twice.
- **History.** `trail.history` holds every distinct stack observed, in order, `trail.blob` returns the text of every digest in it, and `trail.content_losses()` is 0 after a formation in which every section was rewritten at least twice.
- **Rebuild.** `rebuild()` on an unchanged stage gives the sealed heads digest. It restores heads only; history and blobs are unchanged.
- **Shadowed writes stay out of views.** A weaker layer's write to a prim another agent owns changes the trail's stack, not `changed_tick`, not the other agents' rendered views and not their state digests.
- **Reproducibility.** Two runs with the same scripted callable produce identical heads digests at every tick.
- **Resolvins agree.** After a memory formation, `count_resolvins(stage)` equals the number of agent-ticks with positive gain.

### 8.4 Planner Tests

- **Exact cost.** For every agent in seeded stages, the UTF-8 length of `stable` plus `volatile` equals `plan.used_bytes`. The status block is added later by `build_request` and is not counted.
- **Budget.** `used_bytes` never exceeds the budget unless `over_budget` is set, and then only by the targets.
- **Determinism.** The same inputs give equal plans, item for item.
- **Duplicates.** Equal digests render as DUPLICATE after the first occurrence that shows text (FULL or EXCERPT), own targets included. Empty and container paths never become DUPLICATE.
- **Distance.** On a seeded tree where an agent targets one leaf of a section, its sibling leaves are at distance 1 and leaves of other top-level sections at distance 2. On the patent skeleton, where each rule targets every leaf of its section, the other sections' leaves are at distance 2. On seeded trees, the one-pass distance equals a brute-force minimum over targets of the climb to the lowest common ancestor.
- **Read scope.** With `read_scope = 1`, other sections' leaves render HEADLINE; with `read_scope = 2`, they render EXCERPT. With `read_scope = 0` and `full_distance = 1`, a prim at distance 1 renders HEADLINE, because FULL is capped at `read_scope`.
- **Spec validation.** A repeated or unsorted target raises ValueError, in both planners.
- **Links.** A `depends_on` link brings a distant section to distance 1, so it renders FULL. Its own siblings keep their tree distance.
- **Empty and container paths.** Their HEADLINE forms render as specified.
- **Oracle properties (M1).** The oracle planner runs on at least 2,000 seeded random cases from one generator, which §8.6 reuses in M2. The cases cover tree shapes, links, text sizes, duplicate digests, budgets from 1 (the smallest valid budget, §5.5) to `2**64 - 1`, and read scopes both below and above `full_distance`. Every plan must satisfy four properties, checked from the plan and its inputs alone:
  1. **Targets are never cut.** The plan opens with the spec's targets in ascending path id, each once, at distance 0, at FULL or DUPLICATE, whatever the budget. No target appears later in the plan.
  2. **`used_bytes` stays within the budget unless `over_budget` is set.** `used_bytes` equals the saturating sum of the items' `cost_bytes`. When `over_budget` is false, `used_bytes <= budget_bytes`. When it is true, the plan holds only the targets, and their cost alone exceeds the budget.
  3. **FULL appears only within `min(full_distance, read_scope)`.** Every FULL item has `distance <= min(full_distance, read_scope)`.
  4. **DUPLICATE points only at FULL or EXCERPT.** Every DUPLICATE item's `duplicate_of` names an earlier item in the same plan. That item's level is FULL or EXCERPT, and its digest id equals the DUPLICATE item's, which is never -1. Every other item has `duplicate_of = -1`.

  The Budget, Duplicates and Read scope bullets above test these rules on fixtures; this bullet tests them on random inputs. M2 conformance checks that the native planner equals the oracle. These properties check that the oracle obeys §6.3, which conformance cannot do. A failing case goes to FORGE with its seed. The property is not weakened to pass (C7).

### 8.5 Tool Tests

- **Every rejection reason** in `REJECTION_REASONS`, each with a minimal reply.
- **Schema shapes.** Each definition is valid JSON Schema with `additionalProperties: false`, and the `section` enum equals the agent's targets.
- **Text fallback.** One target applies it; several targets give `no_intent`.
- **Wrong callable.** A legacy three-argument callable passed to a memory formation raises TypeError before any call.
- **Truncation.** A scripted reply with `stop_reason = "max_tokens"` and a malformed last call applies the complete calls only.
- **List-op composition.** Two agents link the same `from` prim; the composed relationship holds both targets. This test runs first in M1, because it fixes how links compose under pxr 26.03.

### 8.6 Native Tests (M2)

- **Conformance.** At least 2,000 seeded random cases from the §8.4 oracle-properties generator (tree shapes, links, sizes, budgets, read scopes, duplicate digests). The full plan tuples from native and oracle are compared with `==`.
- **Edges.** A single node; a chain 10,000 deep; a star of 10,000 leaves; duplicate links; self-links (both reject); zero targets (both reject); budget 1; budget near `u64::MAX`.
- **Loader matrix.** `OCTAVIUS_NATIVE` set to `1`, `require` and `0`, plus an absent, a broken and an incompatible wheel (fakes). REQUIRE without a wheel makes pytest exit with a usage error.
- **Qualification.** A real formation under AUTO with the wheel installed makes native calls greater than zero and no unexpected fallback.
- **Markers.** `native` tests skip visibly without the wheel. `native_fallback` marks tests that expect a fallback, and any other fallback fails the test.

### 8.7 Evaluation Plan (live, with a hard spend cap)

**Budget.** All live runs in M0 and M1 together stay under $5.00. `scripts/eval_formation.py` stops a run when the tracked spend passes its cap, using the per-model prices it is given. The cap is a command-line argument, `--cap-usd`, defaulting to the value in the table below, and prices come from `--price-in` and `--price-out` per million tokens.

| Run | Path | Model setting | Cap | Purpose |
|---|---|---|---|---|
| E0 | Legacy, exactly as it stands | `OCTAVIUS_MODEL_OVERRIDE=haiku` (every rule on Haiku 5.5) and `OCTAVIUS_THINKING=disabled` (Decision 4) | $1.00 | Baseline: ticks, calls, tokens, wall time, spend |
| E1a, E1b | Memory | Same as E0 | $1.00 each | Two runs to see run-to-run spread |
| E2 (optional) | Memory | Shorthands as the grammar names them | $1.50 | Quality on the intended tiers |

**The legacy arm.** `scripts/eval_formation.py --path legacy` reproduces `scripts/first_formation_live.py`'s loop as it stands, including its `emit_resolvin` and `record_write` of `target_paths[0]` after each `run_tick` (lines 160-170), so E0 measures the system as built (Decision 7). Its one callable, `make_legacy_arm_callable(calls)`, sends the request that `tracked_callable` sends today (lines 55-73) plus `thinking_param()`, and appends one `CallReceipt` per call with latency, usage and stop reason. Both arms apply `OCTAVIUS_MODEL_OVERRIDE` after loading the grammar, as the live script does. The memory arm calls `run_formation` and nothing else between ticks: the memory path emits resolvins inside EVALUATE, and a copy of the live script's post-tick emission would raise `SheafBreachError` at the next MEASURE.

**What is measured.** From the receipts: ticks, calls, input, output and cached tokens, wall time per tick and per formation, spend, completion reason, rejections and truncation rate.

**Quality.** Structural checks: every targeted section populated, no sentinel string in the artifact, no section identical to another, and `trail.content_losses()` equal to 0. Then a side-by-side read of the E0 and E1 artifacts by Joe at the M1 gate.

**Scale bench.** `scripts/bench_substrate.py --agents 200 --prims 2000`, legacy against the memory path with the oracle planner, and in M2 with the native planner. It reports non-LLM ms per tick and prompt bytes per agent.

### 8.8 Acceptance Criteria

| Criterion | Target | Milestone |
|---|---|---|
| Legacy suite | 138 pass, no test changed | Every milestone |
| SYNAPSE envelope | Module set unchanged (every commit); start-up median under 1,000 ms (benchmark) | Every milestone |
| Placeholder memory formation | Completes at `tick_count = 2` with 9 calls | M1 |
| Live calls, E1 against E0 | At most 40% of E0, in both E1a and E1b | M1 |
| Live wall time, E1 against E0 | At most 50% of E0, in both E1a and E1b | M1 |
| Content-loss events (`trail.content_losses()`) | 0 | M1 |
| Repeated blobs in any rendered view | 0 | M1 |
| Non-LLM time per tick at 200 / 2,000, oracle planner | At most 2,000 ms (8,412 ms today) | M1 |
| View bytes per agent at 200 / 2,000 | At most 24,000 unless own targets alone exceed it (about 213,000 chars today) | M1 |
| Native planner | Bit-identical; at least 10× the oracle; at least 100 ms saved per tick at 200 / 2,000 | M2 |
| Cache reads on ticks after the first, current tier | Present on at least 80% of calls | M3 |
| Resume after a kill at a random tick | Heads digest equals the manifest's last line | M4 |

If a live target in M1 is missed, the result goes to Joe with the receipts. The targets are not lowered to pass (C7).

---

## 9. Build Plan (MOE Roles)

Each milestone runs the module cycle from `CLAUDE.md`. FORGE implements this document one file at a time and runs the suite after each file. CRUCIBLE, in a fresh context, reads this document and the code and writes the tests, and never fixes. FORGE fixes what CRUCIBLE reports. MACROPHAGE runs `ruff`, `mypy` and the completeness audit. Every role boundary is a commit with its prefix. Work runs as one mission at a time; only read-only reviews run in parallel.

| Milestone | Scope | Exit | Tag |
|---|---|---|---|
| **M0 Instrument** | `src/memory/__init__.py` (empty), `receipts.py`, model map overrides, `scripts/bench_substrate.py`, `scripts/eval_formation.py`, envelope baseline capture | Bench reproduces Appendix A.2 within ±20%; E0 recorded | None |
| **M1 Memory path, Python** | `types`, `config`, `trail`, `graph`, `views`, `intents`, `cadence`, `runtime`, `memory_tick`, `request_callable`, orchestrator dispatch | Every M1 row of §8.8 | `v0.10.0` |
| **M2 Native planner** | `_native`, `kernel`, `rust/octavius_native/`, conformance and qualification tests | The gate in §6.6, merged or recorded | `v0.11.0` if merged |
| **M3 Caching and read round** | Cache breakpoints, `read_tools.py` | Returns to Joe as an addendum gate first | Decided at that gate |
| **M4 Durability** | `store.py` (per-tick layer export, JSONL manifest, resume, fossil export), three MCP tools | Returns to Joe as an addendum gate first | Decided at that gate |

**Lint scope.** For this module MACROPHAGE runs `ruff check src/ tests/ scripts/`, so the two new scripts are covered, and `cargo clippy --release` plus `cargo fmt --check` on the crate in M2.

**Cost posture.** One live-API budget covers M0 and M1 ($5.00, §8.7). M2 makes no API calls. The model that runs FORGE and CRUCIBLE is a setting, not part of this design. Spec-bound building fits a mid tier. Gates and design changes fit the strongest tier.

**Rollback.** The memory path is opt-in, so turning it off is `memory=None`. Every role boundary is a commit, so any boundary can be restored.

---

## 10. Decisions for the Gate

Each decision has a recommended option. A recommendation is not a choice; nothing proceeds until Joe answers.

**Gate answer, 2026-12-19:** Joe approved the design and the recommended option on all seven decisions. The approval covers M0, M1 and M2 (Decision 5); M3 and M4 return as addenda with their own gate.

**Corrections after the gate (2026-12-19, CRUCIBLE review).** None of these changes what Decisions 1 to 7 say. Each one either fills a gap in the specification or makes a test measurable.

- **Halt latch.** DISTRIBUTE skips latched agents, as the legacy path does, and a test is added (§6.1, §8.2.12). How they count for completion is Q1 below.
- **Trail.** A content-addressed blob store keeps the text of every observed opinion, so "never loses an opinion" holds for text and not only for digests. Content loss is defined as `content_losses()`. `rebuild()` restores heads only (§4.1, §5.4).
- **What views see.** `changed_tick` and `changed_since` follow the winning digest, so a shadowed peer write never moves another agent's view or state digest. The full stack still drives the sheaf check (§5.4, §5.6).
- **Memo digest.** It is now canonical: items, levels and text digests in path-id order, plus the status block. A frustrated agent whose world did not change is held at its first wake, as Decision 1(c) intends (§5.6, §6.4(c)).
- **Placeholder.** It decides from content, using the view's empty targets, and keeps no state. The walkthrough still ends at `tick_count = 2` after 9 calls (§5.11, §6.4).
- **Status block.** It lives only in `build_request`, so the exact-cost test compares `stable` plus `volatile` (§5.6, §8.4).
- **Sheaf coverage.** Agent notes and resolvin names are observed at MEASURE and ADVANCE in named digest groups (§6.1, §6.2).
- **Planner.** The planner is written as normative pseudocode. Repeated targets are rejected, and DUPLICATE references only items that show text (§5.5, §6.3).
- **Start-up check.** The per-commit invariant is module-set equality. Timing moves to the benchmark, with a 1,000 ms ceiling, and `src/__init__.py` is frozen (§4.1, §8.1, §8.8).
- **E0 plumbing.** One named legacy-arm callable sends the thinking field and records usage. E0 reproduces the live script's loop as it stands, and both arms use `OCTAVIUS_MODEL_OVERRIDE=haiku`. `wrap_legacy_callable` is dropped (§5.3, §5.12, §8.7).
- **Smaller items.** A type check stops a legacy callable from reaching the memory path. Unknown layers are specified. The timeout is injectable. E1a and E1b must each meet the ratio targets. The M3 history tool no longer names the authoring rule. The build commands run from the repository root (§5.4, §5.10, §6.5, §6.6, §8).

**Questions after the gate, answered 2026-12-19.** Joe chose the recommended option on all three. Q1 and Q2 are applied in this document; Q3 keeps Decision 4 as approved.

- **Q1. A halt-latched agent and completion (touches Decision 1(d)).**
  *Recommended:* stop counting a latched agent as live. Completion then ignores it, and the receipt names it. *Turns on:* whether halting one agent should hold the whole formation open until `run_formation`'s 50-tick limit, which is what the approved rule and the legacy path do today. *Other paths:* keep the approved rule; or concresce a latched agent with a new reason `halt`, which writes a fossil and cannot be undone by clearing the latch. **Answer:** recommended, applied in §5.8, §6.1, §6.4(d), §7 (30), §8.2 (12) and A2.
- **Q2. `read_scope` below `full_distance` (touches amendment A3, Decision 6).**
  *Recommended:* cap FULL at `min(full_distance, read_scope)`, so `read_scope` stays the read radius ARCH §4.2 defines and A3's wording holds in this corner. *Turns on:* which setting wins when a rule's `read_scope` is 0. No V1 rule has that shape, so nothing changes at V1. *Other path:* keep FULL-first. **Answer:** recommended, applied in §5.2, §6.3 (prose and pseudocode), §7 (34) and §8.4.
- **Q3. Model variables (touches Decision 4).**
  *Recommended:* keep Decision 4 as approved, with the three `OCTAVIUS_MODEL_*` variables beside the existing `OCTAVIUS_MODEL_OVERRIDE`. Each points one tier at any model id without a code change, which keeps the execution model swappable. *Turns on:* three extra environment variables against one. CRUCIBLE proposed dropping them and using only the override. *Other path:* that, which leaves E0 and E1 unchanged. **Answer:** recommended; Decision 4 stands as approved, and M0 builds it.

**Added after the gate, 2026-12-19, at Joe's request.** §8.4 gains the oracle property checks for the planner, and §8.6 draws its conformance cases from the same generator. This adds tests only, and Decisions 1 to 7 are unchanged. A scratch transcription of the §6.3 pseudocode satisfied all four properties on 5,000 seeded cases. The checks caught four deliberately broken planners: FULL-first without the Q2 cap, HEADLINE registering a digest, a skipped budget check, and a target dropped for budget.

**A4 settled, 2026-12-19.** Joe chose the recommended option: the agent timeout is 30 s, as in `src/tick/invoker.py:27` and the README. This closes the point Decision 6 left open and changes none of Decisions 1 to 7. A4 is now approved text, like A1 to A3 (§11). ARCHITECTURE.md and D3's example in `CLAUDE.md` stay as they are until Joe applies the amendments. No code changes, so E0 still measures the system as built (Decision 7).

1. **Cadence rulings (§6.4: gain this tick, `nothing_to_add`, memo hold inside refractory, fixed point with lifetime cap, refractory countdown).**
   *Recommended:* approve all five. *Turns on:* whether v means "new structure this tick", as ARCH §3.3's text says, or "standing ownership", as the current code computes. Without (a), no formation can reach a fixed point.

2. **Seam shape and order (§6.6).**
   *Recommended:* Python oracle first in M1; one Rust seam, the view planner, in M2, merged only through the measured gate. *Other paths:* Rust first, which puts the least valuable work first at V1 scale; or a wider Rust kernel (trail, digests, detectors), which has no measured need, because `hashlib` and the macrophage sweep already take milliseconds.

3. **Tool mode (§6.5).**
   *Recommended:* write intents as output, prefetch by default, the read round opt-in with at most one round (M3). *Turns on:* whether agents should pull memory at the cost of a second round trip per tick. Prefetch keeps one call per agent per tick.

4. **Model ids and the execution model (F13).**
   *Recommended:* map `haiku`, `sonnet` and `opus` to `claude-haiku-5-5`, `claude-sonnet-5-5` and `claude-opus-5-5`; add the three `OCTAVIUS_MODEL_*` overrides and `OCTAVIUS_THINKING`; run E0 and E1 with all three shorthands on Haiku 5.5 with thinking off on both paths. *Turns on:* spend and a fair A/B against fidelity to the grammar's tiers. Haiku 5.5 is the cheapest and fastest current model, accepts forced tool choice, and accepts thinking turned off at high effort or below. On the 5.5 tier thinking is on by default and counts inside the 1,000-token CFL cap, so leaving it on would cut visible output on both paths. On Sonnet 5.5 and Opus 5.5 thinking cannot be fully turned off, which needs its own look before E2. Today's `sonnet` id fails on every call.
   *Other path:* run E0 and E1 on `claude-haiku-4-5-20251001`, which is listed active and already mapped, with no thinking change; its retirement is announced as not sooner than 2026-10-15, with no date set. Its listed price is ten times Haiku 5.5's starting price, and its 4,096-token cache minimum means M3 cannot be measured on it.

5. **Scope of this gate.**
   *Recommended:* this approval covers M0, M1 and M2. M3 and M4 come back as addenda with their own gate. *Turns on:* how much to commit to before E1 shows whether the cadence rulings deliver.

6. **ARCHITECTURE.md amendments (§11).**
   *Recommended:* approve A1 to A3 as text to apply when Joe chooses; ARCHITECTURE.md stays locked until then. Settle A4 separately.

7. **Adjacent findings (§12).**
   *Recommended:* run E0 on the legacy path exactly as it stands, so the baseline is the system as built, and open one FIX ticket per §12 item after the M1 gate. The refractory wake-up (§12.1) and the sentinel (§12.7) come first, because both lose work today. *Turns on:* whether E0 should measure today's system or a repaired one.

---

## 11. ARCHITECTURE.md Amendments (applied 2026-12-19)

Joe applied A1 to A4 to ARCHITECTURE.md on 2026-12-19, A4 to D3's example in `CLAUDE.md` (`timeout=30.0`), and a comment to D2's example saying that it computes standing ownership, not gain this tick (A1). The text below is the record of what was proposed and approved.

- **A1, ARCH §3.3 and D2.** v is the gain this tick: target prims where the agent authored a new digest this tick and won `PropertyStack[0]`. Standing ownership is a separate measure.
- **A2, ARCH §3.4, ARCH §3.6 and ARCH §7.1.** A refractory agent counts down once per tick in which it is not invoked and wakes at zero. A waking agent whose request is unchanged and whose last completed call produced no gain stays refractory for one more tick (memo hold). A tick in which no agent is invoked, every live agent (neither concrescent nor halt-latched) is held and the heads digest is unchanged completes the formation as a fixed point, and the residual gradient is reported.
- **A3, ARCH §4.2.** `max_ticks` is enforced as the agent's lifetime. `read_scope`, in parent levels, is the distance up to which other prims render as excerpts. `tool_budget` entry `"memory_read"` enables the read round.
- **A4, ARCH §7.2.** The agent timeout disagrees across four sources:
  - **7 s:** ARCHITECTURE.md (the §7.1 COLLECT line at `ARCHITECTURE.md:477`, §7.2 at `:488`, and the §8 constraint table at `:519`) and D3's example (`CLAUDE.md:343`).
  - **30 s:** the code and the README (`src/tick/invoker.py:27`, `README.md:104` and `README.md:399`).

  Commit `e4fa2e0` (2026-04-02) raised `AGENT_TIMEOUT_SECONDS` from 7.0 to 30.0 because "real Anthropic calls need more time". Its message records that the first live formation then ran all 25 ticks. This design uses `AGENT_TIMEOUT_SECONDS` as it stands (§5.2, §6.1).

  *Recommended:* 30 s wins. When Joe applies the amendments, ARCH §7.1, §7.2 and §8 read 30 seconds, and D3's example reads `timeout=30.0`. No code changes.

  *Evidence:*
  - According to `e4fa2e0`, real calls needed more than 7 s, and with 30 s the first live formation "runs all 25 ticks". This is weaker evidence than it looks:
    - "Timed out at 7 s" is inferred from the commit message.
    - No call latency was recorded.
    - The run used the old Sonnet id.
    - The same commit also added the refractory skip (F14), so it is not a clean comparison of 7 s against 30 s.
  - A reply may run to 1,000 output tokens (`MAX_TOKENS_PER_TICK`, `src/tick/invoker.py:30`). Finishing one in 7 s takes an average of about 143 tokens per second, with the wait for the first token counted. Finishing it in 30 s takes about 33. These figures are arithmetic on the cap, not measurements.
  - On the legacy path a timeout is permanent. The timed-out agent stays REFRACTORY for the rest of the formation and is never invoked again (F14, A.9, §12.1). A cap that cuts valid calls removes agents, not ticks.
  - The memory path reads `MemoryConfig.call_timeout_s`. It defaults to the constant and can be injected (§5.2), so neither value blocks M1.

  *Turns on:* bounding a hung call's stall to 7 s instead of 30 s, against letting valid long replies finish. E0 and E1 record each call's latency (§5.3), so a tighter value can come later from those measurements rather than from the 7 s figure.

  *Other path:* 7 s wins, and a FIX commit sets `AGENT_TIMEOUT_SECONDS` back to 7.0.
  - **What else changes:** this document's `call_timeout_s = 30.0` default (§5.2, which a test holds equal to the constant) and the "(30 s)" in §6.1, plus `README.md:104`, `:378` and `:399`.
  - **Cost:** made before E0, it changes the system E0 measures (Decision 7).
  - **Cost:** until §12.1 is fixed, it can permanently drop agents whose calls run long.
  - **Gain:** the legacy suite drops from about 61 s to about 15 s. The two timeout tests (`tests/test_tick.py:139` and `:211`) each wait out the full timeout, 30.00 s apiece today.

  *Decisions touched:* Decision 6, which left A4 open. Settling A4 completes Decision 6 without changing A1 to A3 or the lock on ARCHITECTURE.md. The recommended option touches no other decision. The other path touches Decision 7 if it lands before E0.

  **Answer, 2026-12-19:** recommended. Joe settled A4 at 30 s. A4 joins A1 to A3 as approved text, to be applied to ARCHITECTURE.md and to D3's example in `CLAUDE.md` when Joe chooses. Both files stay locked until then. No code changes.

---

## 12. Adjacent Findings (other modules; this design changes none of them)

1. **Refractory never ends on the legacy path.** See F14 and A.9. A FIX would count refractory down for agents not invoked, without re-classifying them. It changes legacy behaviour, so it needs its own decision; the test at `tests/test_tick.py:223` still holds under it, because a timed-out agent is REFRACTORY in the tick it times out.
2. **`max_ticks` is not enforced** on the legacy path.
3. **An unassigned section.** `competitive_landscape` is in the skeleton, and no rule targets it, so the gradient cannot fall below 1/12 = 0.083 (`README.md:214`).
4. **Siblings that never contribute.** With `branching = 2` and identical targets, the weaker sibling is invoked once and concresces at tick 0. That is 3 of the 6 tick-0 calls.
5. **Partial write history.** `scripts/first_formation_live.py:167-170` records only `target_paths[0]`, and the macrophage's history is a module global that persists across formations unless reset.
6. **Resolvin accounting.** `src/tick/orchestrator.py:182` truncates `int(v * rate)`, so a rate of 0.8 with a gain of 1 adds nothing. `run_formation` writes no resolvin prims, so three measures of resolvins disagree.
7. **Legacy data loss.** F3 also holds on the legacy path. A one-line FIX in `src/tick/invoker.py` (skip authoring a whole-content sentinel) would stop it, but it changes legacy behaviour and needs its own decision.
8. **Grammar parameters are dropped.** `src/grammar/parser.py:132` sets `parameters={}`, so `alpha` is always 1.0.
9. **Declared tools without an implementation.** The patent grammar's `tool_budget` entries name `web_search`, `document_read` and `code_read` (`grammars/patent_application/grammar.usda:23`, `:39`, `:55`); no code reads `tool_budget`.
10. **A missing conventions mirror.** The sibling memory project's `docs/substrate-conventions.md` expects an Octavius copy; none exists.
11. **Timeout mismatch.** See A4.
12. **SYNAPSE branch drift.** The integration notes name SYNAPSE `v5.67.2`; the checkout on this machine is on `feat/apex-rig-control` at `v5.104.2-5`. The worker's Octavius calls are unchanged.
13. **A file-backed stage loses its topology on the first compose.** `create_stage(path)` (`src/stage/topology.py:60`) authors the hierarchy without saving, and `compose_stage` then reloads the root from disk (`src/stage/composer.py:21-22`), so every choke prim disappears (A.6). Both scripts use anonymous stages, so no current run is affected.

---

## 13. Risks

1. **Models may rarely call `nothing_to_add`.** Then formations end by lifetime caps, up to tick 20 instead of 25. E1 measures it. If it happens, options go to Joe: lower `max_ticks` in the grammar, or a stronger "done" instruction. Weakening the gain definition into a text differ is ruled out by D2.
2. **Tool JSON uses output tokens inside the CFL cap.** Several small calls bound the loss from truncation to the last call. If more than 10% of calls in E1 are truncated, that goes to Joe; the cap is physics and is not changed quietly.
3. **Thinking on current-tier models.** It counts inside `max_tokens` (Appendix C), which shrinks visible output. Decision 4 avoids it for E0 and E1.
4. **Building the wheel on Windows.** It needs MSVC and maturin. The wheel is optional and the oracle always works.
5. **List-op composition of relationships.** Settled: under pxr 26.03, appended targets from two layers compose to both (CRUCIBLE, `listop_check.py`). The first M1 test (§8.5) stays as a guard.
6. **Artifact quality.** New prompts can change what the models write. The E0 and E1 side-by-side read at the M1 gate is the check.
7. **Scope creep.** M3 and M4 have their own gates.

---

## Appendix A — Measurements (2026-12-19, this workstation, Python 3.12.10, OpenUSD 26.03)

Measurement scripts and raw output were kept outside the repository. M0 brings `scripts/bench_substrate.py` into the repository so these numbers can be re-run.

### A.1 V1-scale tick (6 agents, 12 schema paths, 3,500-char responses, 9 runs × 8 ticks)

Non-LLM time, median per tick over 9 runs: 2.85 ms on tick 0, then 1.17 to 1.23 ms on ticks 1 to 7. Tick 0 is higher because six agents are invoked instead of three and three agents concresce. Uninstrumented wall time: 2.96 ms on tick 0, then 1.10 to 1.37 ms.

### A.2 Scale sweep (legacy tick with an instant fake model; 2,000-char content)

"ms per tick" is the median tick wall time over every measured run and tick (5 to 7 runs × 3 ticks after one warm-up run); the fake model call takes under 1.5 ms. "LOD share" is the median, over the same run-ticks, of `compute_lod_assignments` plus `filter_stage_for_agent` divided by all timed steps except the fake call. Prompt chars are the median per invoked agent from tick 1 on.

| Agents | Artifact prims | ms per tick | LOD share | Median prompt chars per agent |
|---|---|---|---|---|
| 6 | 12 | 1.2 | 55.5% | 8,604 |
| 10 | 50 | 9.9 | 84.8% | 12,718 |
| 50 | 500 | 450.7 | 96.4% | 59,054 |
| 50 | 2,000 | 1,962.0 | 97.3% | 212,852 |
| 200 | 500 | 2,211.2 | 96.4% | 59,072 |
| 200 | 2,000 | 8,411.6 | 97.9% | 212,861 |

At 200 agents and 2,000 prims, tick 1 (median of runs): `filter_stage_for_agent` 6,887.8 ms over 200 calls (81.5% of timed steps), `compute_lod_assignments` 1,386.2 ms (16.4%), `build_agent_prompt` 100.5 ms, `compute_gradient` 40.5 ms, every other step under 12 ms. The prompt total was 42,572,560 chars for the tick.

### A.3 Placeholder patent formation, 25 ticks

Sublayer order, strongest first: `prior_art_researcher_0`, `prior_art_researcher_1`, `claims_drafter_0`, `claims_drafter_1`, `spec_writer_0`, `spec_writer_1`. Global gradient 0.0833 from tick 0. The `_1` siblings concresce on tick 0. The `_0` winners are ACTIVE with gain 3, 2 and 3 and local gradient 0.00 on every tick through 24. `agent.tick_count` at the end: 25 for winners, 1 for siblings, against `max_ticks` of 15, 20 and 20. `formation.completed = False`. `run_formation(max_ticks=60)` ends with `tick_count = 60` and the same statuses.

### A.4 Sentinel

After tick 3 with scripted `[SECTION COMPLETE]` replies, the winner's composed `content` at all three prior-art targets is `[SECTION COMPLETE]`. Its tick-2 text, header `RESP#0000010`, is found in no layer, root or agent. The winner stays ACTIVE with `cadence.v = 3.0` and is invoked again on tick 4.

### A.5 Views and prompts

For `claims_drafter_0`, `specification/detailed_description` (3,500 chars composed) is SUMMARY and renders as `Summary: /octavius/artifact/specification/detailed_description | 0 descendant prims, 1 authored attrs`. Prompt sizes at tick 1 and tick 5 are equal: 13,377 chars for prior art with 7,000 duplicate (52.3%), 9,818 for claims with 3,500 duplicate (35.6%), 13,310 for specification with 7,000 duplicate (52.6%). Identical leading text between tick 1 and tick 5: 613, 568 and 517 chars. On an empty stage at tick 0: 2,760 and 2,714 chars.

### A.6 What `run_formation` calls, and what persists

Over 25 ticks: `emit_resolvin`, `record_write`, `find_stale_resolvins`, `archive_to_fossil_record`, `compute_temperature`, `compute_temperature_map`, `tag_prim`, `is_protected`, `find_expired_tags` 0 calls each; `sweep` 25 when passed; `enter_concrescence` 3; `compute_semantic_gain` 78. `/octavius/resolvins` has 0 children; `total_resolvins` is 175. Every `/octavius/agents/*/state` and `plasmids` prim has no attributes. No agent sublayer holds a spec under `/octavius/agents`. The root layer is anonymous. A separate probe called `create_stage(path)`, authored content, then called `compose_stage`: the reload at `src/stage/composer.py:21-22` left every choke prim and `/octavius` itself invalid, and the file on disk held only its 11-byte creation state.

### A.7 Rust LOD spike (std only, release build, same rule as `compute_lod_assignments`)

200 agents × 2,001 paths, 2,003 interned nodes. Interning 0.41 to 0.74 ms. LOD for all agents, median of 31 batches × 50 iterations per process run: 2.53, 3.67, 3.76, 3.07 and 3.63 ms in the first five runs, and 4.54, 4.86 and 4.63 ms in three re-runs while other sessions shared the machine. Per-agent FULL, SCHEMA and SUMMARY counts are identical to Python's (4, 47 and 1,950 per agent; totals 800, 9,400 and 390,000). Python's `compute_lod_assignments` on the same input: 1,383 to 1,419 ms per tick.

### A.8 Process start-up (`python -I`, 5 runs, median)

`python -c "pass"` 33.3 ms. Plus `from pxr import Usd, Sdf`: 187.3 ms. Plus `import src.stage` topology and composer and `create_stage()`: 192.6 ms. `import src.tick.orchestrator`, which pulls pydantic: 985.6 ms.

CRUCIBLE repeated the §8.1 envelope command (`python -I -B`, `import src.stage`) in 4 batches of 5 runs. The batch medians were 361, 359, 172 and 169 ms. The envelope holds 114 modules, and pydantic is not among them.

### A.9 Refractory on the legacy path (patent formation, placeholder model, 8 ticks)

`claims_drafter_0`'s call fails on tick 0, once by raising and once by exceeding a timeout lowered to 0.05 s in memory. Both runs give the same trace: the agent is REFRACTORY with counter 1 on every tick from 0 to 7, is never invoked again, and its `tick_count` stays 0. `claims_drafter_1` takes its sections and stays ACTIVE. `enter_refractory` is called once, on tick 0. The formation does not complete. Calls per tick: 6, then 3.

---

## Appendix B — Sibling Conventions and the SYNAPSE Contract

### B.1 The seam rule this design follows

The sibling memory project's ruling O27 (`docs/v7/RULINGS.md:32-33`, ruled 2026-10-15): "Rust enters only behind a pure seam with an exact Python oracle, where it buys speed or a guarantee." Its README adds that the Python code is the oracle: "If a conformance test goes red, the Rust is wrong, never the test." That matches C7 here.

### B.2 Conventions adopted (patterns only; no code is imported)

A separate top-level module with its own `Cargo.toml` and maturin `pyproject.toml`; `publish = false`; `crate-type = ["cdylib", "rlib"]` so `cargo test` covers the kernels; abi3 at the package's minimum Python; a release profile with no fast-math; one loader with an environment switch whose OFF mode never imports the wheel; `NATIVE_API` exported from the first release; `native_status()` with call and fallback counts and the extension file's sha256; differential conformance with `==`; `native` and `native_fallback` test markers; verification by commit and file hash, never by version; the wheel never installed into Houdini.

### B.3 What stays elsewhere

Utility decay, attention logs, write-ahead durability, vector recall and cold-tier USD authoring belong to the sibling memory project. The SQLite trace store, SDR encoding and the two-tier runtime belong to the sibling cognition project. Octavius keeps multi-agent shared-stage coordination, which the sibling memory project's own instructions assign to it. The stage is the interface; no Python import crosses projects.

### B.4 SYNAPSE: what is frozen

SYNAPSE's worker (`python/synapse/loop/worker.py`) runs a fresh `python -I -B` per call with a 4.0 s budget, adds the Octavius root to `sys.path`, and calls `create_stage()`, `add_sublayer(stage, layer)` and `compose_stage(stage)`. It checks that composition leaves the anonymous sublayer's exported text unchanged, reads `/octavius/artifact/context.synapse:context` back through the composed stage, and hashes `src/stage/composer.py`. Frozen therefore: the `src` package name, those three signatures, `create_stage()` returning an anonymous-root stage, `compose_stage` not reloading anonymous roots, nothing authored by `create_stage` shadowing that attribute, the `src/stage/__init__.py` import closure (`pxr` and the standard library), no stdout output on that path, and the start-up time. This design changes no file under `src/stage/`.

### B.5 Rust and OpenUSD

Pure-Rust USD readers exist, and two pure-Rust composition engines describe LIVRPS composition, one of them nine days old with partial value resolution by its own account. Bindings to the C++ library exist and none claims production readiness. None claims result parity with `pxr`, and a separate engine cannot see `pxr`'s in-process layer registry, so anonymous layers would have to cross as exported text. That is why no Rust code here reads or writes USD.

---

## Appendix C — Claude API Facts Used (official documentation, fetched 2026-12-19)

- **Retired model.** `claude-sonnet-4-20250514` retired on 2026-06-15; "Requests to retired models fail." Listed replacement `claude-sonnet-5-5`. (Model deprecations.)
- **Current lineup.** `claude-haiku-5-5` (fastest, from $0.10 input and $0.50 output per million tokens), `claude-sonnet-5-5` ($2 and $10), `claude-opus-5-5` ($4 and $20). `claude-haiku-4-5-20251001` ($1 and $5; retirement "not sooner than" 2026-10-15, no date announced) and `claude-opus-4-6` ($5 and $25) are active. (Models overview, pricing.)
- **Cache minimums.** 512 tokens on the 5.5 models; 4,096 on Haiku 4.5 and Opus 4.6. Below the minimum, the prompt is processed without caching "and returns no error". Default lifetime 5 minutes, refreshed on each read. "Cache hits require 100 percent identical prompt segments." The cache follows the order tools, then system, then messages; changing tool definitions invalidates everything, and changing `tool_choice` or thinking settings invalidates the messages. (Prompt caching.)
- **Parallel requests.** "A cache entry becomes available only after the first response starts. To get cache hits on parallel requests, wait for the first response before you send the rest." This is why M3 orders each request role first: each agent reads the entry its own request wrote one tick earlier. (Prompt caching.)
- **Tool use.** "By default, Claude may call multiple tools in a single response." Forced tool choice (`any` or `tool`) returns a 400 error on Opus 5.5 and Sonnet 5.5. `strict: true` guarantees inputs match the schema; the first use of a schema adds a compile delay, and compiled grammars are cached for 24 hours from last use; at most 20 strict tools per request. A response cut at `max_tokens` may hold an incomplete tool call, and the docs advise retrying with a higher `max_tokens`, which the CFL cap rules out here. (Define tools, parallel tool use, strict tool use, stop reasons.)
- **Thinking.** The 5.5 models have adaptive thinking on by default. "`max_tokens`, which includes all thinking Claude generates in the current turn, is enforced as a strict limit." Thinking cannot be turned off on Opus 5.5; Sonnet 5.5 accepts only `between_tools`; Haiku 5.5 accepts `disabled` at `high` effort or below. (Extended thinking.)
- **Tokenizer.** The newer tokenizer produces about 30% more tokens for the same text. (Pricing.)
- **Rate limits.** Cache reads do not count toward input-token rate limits. (Rate limits.)

---

## Appendix D — How This Document Was Produced (MOE pass record)

- **SCOUT (read-only).** Read the sibling projects' seam rule, loader, packaging and tests, and the SYNAPSE worker's exact calls and limits. Findings in Appendix B. Nothing in any repository was modified.
- **FORGE-scout (measurement only).** Ran the placeholder formation, behaviour checks, the scale sweep, the start-up timings and the std-only Rust spike, writing only to a scratch directory. It confirmed the Octavius working tree unchanged before and after. Findings in Appendix A.
- **EXPERT (read-only).** Collected the Claude API facts in Appendix C from the official documentation.
- **ARCHITECT.** Wrote this document from the code at `2f75e8e`, the findings above and ARCHITECTURE.md.
- **MACROPHAGE (read-only audit).** Checked the protocol's required contents, naming against ruff, undefined names, numbers and cross-references, dependencies, markers and settings. It reported 17 findings, and ARCHITECT fixed all of them before the gate commit.
- **CRUCIBLE (adversarial review).** Re-ran the walkthrough, the refractory countdown, file-backed composition, list-op composition and the envelope timing under pxr 26.03, using scratch scripts only. It reported 1 blocker, 11 important and 4 minor findings against the pre-MACROPHAGE text. Findings 2 and 7 were already closed by the MACROPHAGE fixes, and findings 1, 8 and 15 partly. The rest are fixed in the post-gate corrections (§10). Three choices that would change approved text went to Joe as Q1 to Q3, from findings 1, 8 and 12. He chose the recommended option on each.
