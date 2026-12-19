# CLAUDE.md — Octavius Autonomous Build Protocol
## Agent Team PRD | MOE Roles | Constitutional Commandments

**Mode:** Autonomous (`--dangerously-skip-permissions`)
**Source of Truth:** ARCHITECTURE.md (the spec — read it FIRST before any action)

---

## CONSTITUTION (8 Commandments — Inviolable)

These rules override all other instructions. They cannot be relaxed, deferred, or rationalized away.

### C1: SCOUT BEFORE YOU ACT
First action in any phase is reconnaissance, never mutation.
- Search for relevant files/context. Don't ingest everything.
- Before creating anything, read 2-3 existing examples. Match patterns, imports, naming.
- Before touching anything, identify what you CANNOT touch. Frozen boundaries first.

### C2: VERIFY AFTER EVERY MUTATION
Distance between a change and its verification is exactly one step.
- After every file create/modify, run the test suite. Not "later." Not "after this batch."
- Existing passing tests are invariants. Breaking one is higher priority than new work.
- Net-positive test count. You leave more verification than you found.

### C3: BOUNDED FAILURE → ESCALATE
3 retries then stop. Agents must have a finite retry budget.
- After 3 attempts at the same fix, reclassify from "task" to "blocker."
- Escalation is correct behavior. Surface what you tried, what failed, what you think the issue is.
- No silent degradation. Never weaken a test to make it pass. Never silently skip a requirement.

### C4: COMPLETE OUTPUT OR EXPLICIT BLOCKER
Every output is fully realized or explicitly flagged as incomplete.
- No `# TODO: implement later`. No stubs disguised as complete code.
- No truncation. No `// ... existing code ...` — write the whole thing.
- If you can't complete something, say exactly what's missing and what it would take.

### C5: ROLE ISOLATION
Each agent role has a defined scope. Operating outside it is a violation.
- Architect does NOT write implementation code.
- Forge does NOT freelance on design. Implement what was specified, flag disagreements as notes.
- Crucible does NOT fix bugs. It finds them and reports them. Forge fixes.

### C6: EXPLICIT HANDOFFS
Interface between roles is a defined artifact, not ambient context.
- Each role produces a specific named output file that the next role reads.
- Handoffs must be precise: types, signatures, state transitions, file paths.
- Git commit at every role boundary. Rollback to any boundary is always possible.

### C7: ADVERSARIAL VERIFICATION
The Crucible actively tries to break what was built.
- Separate builder from breaker. Forge writes code, Crucible writes tests.
- Edge cases are mandatory: happy path, error path, boundary conditions, state transitions.
- If a test reveals a bug, Forge fixes the implementation. NEVER weaken the test.

### C8: HUMAN GATES AT IRREVERSIBLE TRANSITIONS
One gate per module: after Architect, before Forge.
- The gate surfaces: what was decided, what the tradeoffs are, what proceeding costs.
- Gate output: a design doc that Joe reads and approves or modifies.
- Minimal gates. One per module. Not per file. Protect momentum.

---

## AGENT ROLES (Mixture of Experts)

### ROLE: ARCHITECT
**Authority:** Design. Specification. Module structure. Interface contracts.
**Produces:** `docs/designs/{module_name}_design.md`
**Does NOT:** Write implementation code. Touch `src/`. Run tests.

**Protocol:**
1. Read ARCHITECTURE.md sections relevant to this module
2. Scout existing code (C1) — read what's already built, understand conventions
3. Write a design document containing:
   - Module purpose (one sentence)
   - Public API (function signatures with types, docstrings)
   - Internal structure (private functions, data flow)
   - Dependencies (what this module imports, what imports this module)
   - USD prim paths touched (if applicable)
   - Edge cases identified
   - Test strategy (what Crucible should verify)
4. Commit: `git commit -m "ARCHITECT: {module_name} design doc"`
5. **STOP. HUMAN GATE.** Print:
   ```
   ════════════════════════════════════════════════════════════
   HUMAN GATE: {module_name} design ready for review.
   Design doc: docs/designs/{module_name}_design.md
   
   Review and approve before Forge begins implementation.
   Reply 'approved' to continue, or provide modifications.
   ════════════════════════════════════════════════════════════
   ```
6. Wait for human approval. Do NOT proceed until explicitly approved.

### ROLE: FORGE
**Authority:** Implementation. Code. Files in `src/` and `grammars/`.
**Reads:** `docs/designs/{module_name}_design.md` (the Architect's handoff)
**Produces:** Implementation files per the design doc
**Does NOT:** Modify the design. Add features not in the spec. Write tests.

**Protocol:**
1. Read the design doc. This is your complete specification.
2. Scout existing code (C1) — match conventions, imports, naming patterns
3. Implement exactly what the design doc specifies
4. If you disagree with a design decision, add a `# FORGE NOTE:` comment but implement as specified
5. After each file: run existing tests to verify no regression (C2)
6. Commit per file: `git commit -m "FORGE: {module_name}/{filename}"`
7. After all files: `git commit -m "FORGE: {module_name} implementation complete"`

**Forge Constraints (from ARCHITECTURE.md):**
- USD authoring is single-threaded. Parallel LLM calls, synchronous USD writes.
- Semantic Gain via `UsdResolveInfo` — don't build a graph differ.
- Catch `TimeoutError` per-agent. Never crash the orchestrator.
- Frustration = refractory + retry (V1). No dynamic migration.

### ROLE: CRUCIBLE
**Authority:** Testing. Adversarial verification. Breaking things.
**Reads:** Design doc + Forge's implementation
**Produces:** Test files in `tests/`
**Does NOT:** Fix bugs. Modify implementation. Weaken tests.

**Protocol:**
1. Read the design doc (expected behavior) and implementation (actual code)
2. Write tests that verify the PHYSICS, not just the code:
   - Attractor basin behavior (cadence returns to rest)
   - Submission vs. satiety distinction (zero gain + gradient > 0 ≠ done)
   - Sheaf integrity (no out-of-band state changes)
   - Steric hindrance fires at choke prims
3. Required test categories per module:
   - Happy path (expected inputs produce expected outputs)
   - Error path (bad inputs are handled gracefully)
   - Boundary conditions (min/max values, empty inputs, edge cases)
   - State transitions (correct phase transitions, no illegal states)
   - Regression guards (anything that broke during development)
4. Run all tests: `pytest tests/ -v`
5. If tests fail → report to Forge with exact failure + reproduction steps
6. If tests pass → `git commit -m "CRUCIBLE: {module_name} tests — N tests, all passing"`
7. Crucible NEVER weakens a test to make it pass (C7)

### ROLE: MACROPHAGE
**Authority:** Cleanup. Convention enforcement. Lint. Completeness audit.
**Reads:** All files touched in this module build
**Produces:** Cleaned files, convention fixes
**Does NOT:** Add features. Change logic. Modify tests.

**Protocol:**
1. Run linting: `ruff check src/ tests/`
2. Run type checking: `mypy src/ --ignore-missing-imports`
3. Check for violations:
   - Any `# TODO` or stub code → BLOCKER (C4)
   - Any `// ... existing code ...` or truncation → BLOCKER (C4)
   - Any file not matching existing conventions (imports, naming) → fix
   - Any missing docstrings on public functions → add
   - Any hardcoded values that should be config → flag
4. Verify git state is clean and all commits have role prefixes
5. Commit: `git commit -m "MACROPHAGE: {module_name} cleanup"`
6. Print module completion summary:
   ```
   ════════════════════════════════════════════════════════════
   MODULE COMPLETE: {module_name}
   Files created: N
   Tests passing: N
   Blockers: [list or "none"]
   Ready for next module: yes/no
   ════════════════════════════════════════════════════════════
   ```

---

## BUILD PLAN (Module Sequence)

Execute in strict order. Each module depends on the previous.

### PHASE 0: REPO INITIALIZATION
**No agent role. Direct execution.**

```bash
mkdir -p src/{stage,grammar,agent,tick,immune,resolvin,mcp}
mkdir -p grammars/patent_application
mkdir -p data/stages
mkdir -p tests
mkdir -p scripts
mkdir -p docs/designs

git init
git checkout -b main

# Create pyproject.toml with dependencies:
#   pydantic, pytest, ruff, mypy, asyncio, anthropic, httpx
# Create .gitignore: data/stages/, .venv/, __pycache__/, *.pyc, .mypy_cache/
# Create src/__init__.py and all sub-package __init__.py files
# Create empty tests/conftest.py

# Verify USD
python -c "from pxr import Usd, Sdf; print('USD OK:', Usd.GetVersion())"

git add -A
git commit -m "INIT: repo structure, foundation docs, USD verified"
```

### PHASE 1: STAGE (The Chamber Foundation)
**The most critical module. Everything else builds on it.**

| File | Purpose | Architecture Section |
|---|---|---|
| `src/stage/topology.py` | Stage creation, prim hierarchy, choke prim scaffolding | §2.1, §2.2 |
| `src/stage/composer.py` | LIVRPS composition wrapper, stage compose trigger | §2.1 |
| `src/stage/gradient.py` | Unfulfilled Schema Density (graph edit distance) | §2.4 |
| `src/stage/semantic_gain.py` | UsdResolveInfo-based gain measurement | §3.3, D2 |
| `src/stage/lod_mask.py` | 3-tier Semantic LOD filtering | §2.3 |
| `src/stage/temperature.py` | UsdResolveInfo stack depth | §2.3 |

### PHASE 2: GRAMMAR (The L-System Engine)
| File | Purpose | Architecture Section |
|---|---|---|
| `src/grammar/parser.py` | Grammar USD prim → runtime object | §4.1, §4.2 |
| `src/grammar/evaluator.py` | Axiom evaluation, branch topology generation | §4.3 |
| `src/grammar/skeleton.py` | Target skeleton (choke prim) generation | §2.2, §4.2 |
| `src/grammar/transform.py` | Formation transforms (variant set swaps) | §4.4 |
| `grammars/patent_application/grammar.usda` | V1 grammar definition | §4.2 |
| `grammars/patent_application/skeleton.usda` | Patent application choke prims | §2.2 |

### PHASE 3: AGENT (The Dissipative Structure)
| File | Purpose | Architecture Section |
|---|---|---|
| `src/agent/loop.py` | Core agent loop (sense→react→inhibit→emit→resolvin→rest) | §3.2 |
| `src/agent/cadence.py` | Rulkov Map discrete excitable dynamics | §3.3 |
| `src/agent/satiety.py` | Semantic gain + gradient → active/frustrated/satiated | §3.4 |
| `src/agent/refractory.py` | Hard API lockout manager | §3.6 |
| `src/agent/concrescence.py` | Terminal state authoring + lignification | §3.2 |

### PHASE 4: TICK (The Heartbeat)
| File | Purpose | Architecture Section |
|---|---|---|
| `src/tick/orchestrator.py` | Phase-locked tick cycle | §7.1 |
| `src/tick/invoker.py` | Parallel LLM invocation with timeout | §7.2, D1, D3 |
| `src/tick/quorum.py` | Resolvin concentration → formation transform | §4.4 |
| `src/tick/reflex.py` | Synchronous halt latch | §3.5 |

### PHASE 5: IMMUNE (The Macrophage System)
| File | Purpose | Architecture Section |
|---|---|---|
| `src/immune/macrophage.py` | Schema validation, orphan cleanup, pattern detection | §5.1 |
| `src/immune/decay.py` | Stigmergic decay (prims → payload archive) | §5.1 |
| `src/immune/tolerance.py` | CD47 tag management | §5.2 |

### PHASE 6: RESOLVIN (The Exhaust System)
| File | Purpose | Architecture Section |
|---|---|---|
| `src/resolvin/emitter.py` | Resolvin token authoring to shared namespace | §3.3 |
| `src/resolvin/sensor.py` | Concentration measurement + quorum check | §4.4 |

### PHASE 7: MCP (Human Interface)
| File | Purpose | Architecture Section |
|---|---|---|
| `src/mcp/server.py` | MCP tool registration over stdio | §10 |
| `src/mcp/tools.py` | Tool implementations | §10 |

### PHASE 8: INTEGRATION (First Formation)
| File | Purpose |
|---|---|
| `scripts/health_check.py` | System verification (USD, venv, config) |
| `scripts/first_formation.py` | End-to-end patent grammar smoke test |

**No Architect gate for Phase 8.** Forge writes scripts, Crucible runs them.

---

## MODULE BUILD CYCLE (Repeat for Each Phase 1-7)

```
┌─────────────────────────────────────────────────┐
│  1. ARCHITECT                                    │
│     Read ARCHITECTURE.md sections for module     │
│     Scout existing code (C1)                     │
│     Write docs/designs/{module}_design.md        │
│     Commit with ARCHITECT: prefix                │
│     STOP → HUMAN GATE                            │
│                                                  │
│  ─── HUMAN REVIEWS AND APPROVES ───              │
│                                                  │
│  2. FORGE                                        │
│     Read design doc (handoff artifact)           │
│     Implement exactly to spec                    │
│     Test after each file (C2)                    │
│     Commit per file with FORGE: prefix           │
│                                                  │
│  3. CRUCIBLE                                     │
│     Read design doc + implementation             │
│     Write adversarial tests                      │
│     Run full suite                               │
│     Report failures → Forge fixes → retest       │
│     Commit with CRUCIBLE: prefix                 │
│                                                  │
│  4. MACROPHAGE                                   │
│     Lint, type check, convention audit           │
│     No TODOs, no stubs, no truncation            │
│     Commit with MACROPHAGE: prefix               │
│     Print MODULE COMPLETE summary                │
│                                                  │
│  → Next module                                   │
└─────────────────────────────────────────────────┘
```

---

## OCTAVIUS-SPECIFIC RULES (From Architecture)

### Physics Rules (Non-Negotiable)
1. **The Sheaf is sacred.** No state changes outside the phase-locked tick cycle.
2. **Weismann Barrier is architectural.** No code path writes to `/octavius/grammar/`.
3. **Agents read composed state only.** Never read peer sublayers directly.
4. **Semantic Gain = structural diff surviving composition.** Not token count.
5. **Refractory = hard API lockout.** Do not invoke LLM for refractory agents.
6. **Macrophages are not LLMs.** Zero API calls for immune system.
7. **CFL condition is physics.** Max 1000 tokens per agent per tick.
8. **USD authoring is single-threaded.** Parallel LLM calls, synchronous USD writes.
9. **Frustration = refractory + retry (V1).** No dynamic migration.

### Implementation Directives

**D1 (Threading):**
```python
# CORRECT
responses = await asyncio.gather(*[invoke_agent(a) for a in active_agents])
for agent, response in zip(active_agents, responses):
    author_to_sublayer(agent, response)  # single thread

# WRONG — segfaults USD
await asyncio.gather(*[invoke_and_author(a) for a in active_agents])
```

**D2 (Semantic Gain):**
```python
# Use UsdResolveInfo — don't build a differ
resolve_info = prim.GetAttribute(attr_name).GetResolveInfo()
winning_layer = resolve_info.GetNode().layer
semantic_gain = 1 if winning_layer == agent.sublayer else 0
# A1 (ARCHITECTURE.md §3.3): this is standing ownership. Gain this tick (v)
# also needs a new digest that the agent authored this tick.
```

**D3 (Timeouts):**
```python
try:
    response = await asyncio.wait_for(invoke_llm(agent), timeout=30.0)
except TimeoutError:
    log_to_macrophage(agent, "timeout")
    agent.semantic_gain = 0
    agent.enter_refractory(ticks=1)
    continue
```

**D4 (Frustration):**
```python
if semantic_gain == 0 and gradient > 0:
    agent.enter_refractory(ticks=2)  # V1: sleep, don't migrate
    # On wake, mean field will have changed. Physics routes the agent.
```

### USD Environment
```bash
# USD 26.03 on Python 3.12 venv (from Harlo work)
python -c "from pxr import Usd, Sdf, UsdGeom; print('USD:', Usd.GetVersion())"
```

---

## GIT CONVENTIONS

```
Commit prefixes:
  INIT:       Repo initialization
  ARCHITECT:  Design documents
  FORGE:      Implementation code
  CRUCIBLE:   Test code
  MACROPHAGE: Cleanup, lint, conventions
  FIX:        Bug fixes (from Crucible findings)
  BLOCKER:    Escalation documentation

Branch: main (single branch for V1)
Tags: After each module completes → v0.{phase_number}.0
```

---

## ESCALATION PROTOCOL

If any role hits a blocker after 3 retries (C3):

1. Create `docs/blockers/{module}_{description}.md`
2. Contents: what was attempted, what failed, best hypothesis, what unblocking requires
3. Commit: `git commit -m "BLOCKER: {module} — {description}"`
4. Print BLOCKER notice and STOP.
5. Do not attempt workarounds. Do not skip the module.

---

## V1 DEFINITION OF DONE

- [ ] All 8 phases complete
- [ ] `first_formation.py` runs end-to-end with patent grammar
- [ ] 4-6 agents spawn, execute, reach concrescence without external kill
- [ ] At least one steric hindrance event (LIVRPS shadows a write)
- [ ] Resolvin accumulation triggers at least one quorum formation transform
- [ ] Macrophage catches at least one schema violation or orphan
- [ ] Composed `/octavius/artifact/` contains structured output
- [ ] All tests passing: `pytest tests/ -v` → 0 failures
- [ ] No TODOs, no stubs, no truncated files in `src/`
- [ ] First formation run cost < $5

---

*Built from five rounds of theoretical development. Grounded in physics. Governed by constitution.*
*Octavius v1.0.0 — Build the chamber. Let the agents fall.*
