# Octavius: ARCHITECTURE.md
## A Choreographic Agent Substrate Built on Discrete Thermodynamic Principles

**Version:** 1.0.0 | **Author:** Joe Ibrahim | **Date:** April 2, 2026 | **Status:** LOCKED — Ready for implementation

**Amended:** 2026-12-19 — A1 to A4 from `docs/designs/memory_design.md` §11, in §3.3, §3.4, §3.6, §4.2, §7.1, §7.2 and §8

---

## 1. Core Thesis

Octavius is a **thermodynamic semantic engine.** It does not orchestrate agents. It creates thermodynamic conditions under which agent coordination is physically inevitable.

### Three Axioms

**Axiom 1 — The Substrate is a Sheaf.**
The USD composition hierarchy (DAG with LIVRPS resolution) is an Alexandrov topology with a categorical gluing functor. Agents author local sections. LIVRPS computes the unique global section. This is not an analogy — it is algebraic topology computed by Pixar's C++ composition engine.

**Axiom 2 — Agents are Dissipative Structures.**
They emerge on informational gradients injected by user intent, metabolize the gradient by authoring structured state, and perish when the gradient is flat. Their lifecycle follows Whitehead's Actual Occasions: arise → prehend → concresce → perish into objective immortality (read-only USD state).

**Axiom 3 — Coordination is Inevitable.**
Per Haken's Slaving Principle, the slow-moving order parameters (user intent, composed root state) slave the fast-moving agents. Per England's Dissipative Adaptation, the most coordinated configuration is the thermodynamic path of least action. Agents that fail to coordinate generate LIVRPS friction and are compositionally shadowed.

### The Architect's Directive

**Do not design agents. Design the thermodynamic chamber.**

1. Build the Sheaf — lock LIVRPS gluing axioms for perfect upward composition
2. Provide the Mean Field — ensure agents only read composed states
3. Inject the Gradient — user intent as informational weight at the root

If the chamber is built correctly, coordination is inevitable. Concrescence is guaranteed.

---

## 2. The Thermodynamic Chamber

### 2.1 USD Stage Topology

```
/octavius/                              # Stage root — the Global Section (camera view)
├── intent/                             # User intent (highest LIVRPS priority, immutable)
│   ├── task                            # Natural language task description
│   ├── schema                          # Target output schema (the completion skeleton)
│   ├── success_criteria                # Measurable completion criteria (if known)
│   └── is_limit_cycle                  # bool — grammar-declared growth mode
│
├── artifact/                           # CHOKE PRIMS — Shared Target Skeleton
│   ├── {section_a}/                    # Agents compete to author OVER these paths
│   ├── {section_b}/                    # Grammar defines the skeleton structure
│   └── {section_c}/                    # Forces topological collision for steric hindrance
│
├── agents/                             # Per-agent sublayers
│   ├── {agent_id}/                     # Agent's authored body (stateful sublayer)
│   │   ├── state/                      # Agent's working state
│   │   ├── plasmids/                   # Runtime micro-grammar variations (volatile)
│   │   └── metadata/                   # Agent config, grammar assignment, status
│   └── ...
│
├── resolvins/                          # SHARED resolvin namespace (not per-agent)
│   ├── {agent_id}_{tick}              # Resolvin tokens accumulate here
│   └── ...                             # Quorum sensing reads this namespace globally
│
├── grammar/                            # LOCKED — Weismann Barrier (read-only to agents)
│   ├── {grammar_name}/
│   │   ├── axiom                       # Initial decomposition rule
│   │   ├── rules/                      # L-system production rules
│   │   ├── parameters                  # Global grammar parameters
│   │   ├── variant_sets/               # Formation phases
│   │   └── topology                    # Turing pattern config (spot/stripe/custom)
│   └── ...
│
├── immune/                             # Immune system namespace
│   ├── macrophage_log/                 # Innate immunity action log
│   ├── lymph_node/                     # Adaptive immunity (V2 — deferred)
│   └── tolerance_tags/                 # CD47 "do not eat" tags
│
└── fossil_record/                      # Lignified branches (read-only USD Payloads)
    ├── {formation_id}/                 # Completed formation outputs
    └── ...
```

### 2.2 Choke Prims (Shared Target Skeleton)

**Problem solved:** Without shared target paths, agents write to isolated namespaces, LIVRPS never shadows anyone, and steric hindrance never fires.

**Mechanism:** The L-system grammar generates a **target skeleton** under `/octavius/artifact/` that defines the shared structure all agents must compose into. Agents author `over` opinions targeting these paths. LIVRPS determines which opinion wins at each path.

**Grammar responsibility:** Every grammar MUST define a target skeleton as part of its axiom evaluation. The skeleton provides enough shared structure for collision but enough open territory for divergent approaches.

**Example (Patent Application Grammar):**
```
/octavius/artifact/
├── prior_art/
│   ├── domain_a/
│   ├── domain_b/
│   └── domain_c/
├── claims/
│   ├── independent/
│   └── dependent/
├── specification/
│   ├── background/
│   ├── detailed_description/
│   └── embodiments/
└── competitive_landscape/
```

Multiple agents target the same paths (e.g., three research agents all authoring to `/artifact/prior_art/domain_a/`). LIVRPS resolves the winner. Losers feel the substrate resist.

### 2.3 The Mean Field (Gravitational Awareness)

**Implementation:** Agents ONLY read the composed stage (the global section). They never read individual peer sublayers directly.

**Per-tick agent input:**
1. **Composed root** (the mean field) — filtered through Semantic LOD Mask
2. **Own sublayer state** (the agent's body)
3. **Semantic Gain delta** — structural diff between agent's write-intent and what survived composition
4. **Substrate temperature** — `UsdResolveInfo` stack depth at target prims (density of LIVRPS conflicts)

**Semantic LOD Mask (Context Window Protection):**

At scale, passing the raw USDA of the entire composed stage blows the LLM context window.

```
LOD0 (Full Resolution):
  Agent's own sublayer + immediate topological neighbors in the target skeleton.
  Full text, values, and authored opinions.

LOD1 (Schema Only):  
  Distant branches in the target skeleton.
  Keys and structure without values. "This region exists and has N authored prims."

LOD2 (Summary):
  Branches beyond 2 hops in the target skeleton.
  Single-line structural summary. "3 agents active in /prior_art/, 47 prims authored."
```

LOD assignment is based on the agent's topological position relative to the target skeleton, computed before each tick's LLM invocation.

### 2.4 The Gradient (User Intent Injection)

**Implementation:** User intent is authored at `/octavius/intent/` with highest LIVRPS priority (immutable during formation lifecycle).

**Gradient measurement — Unfulfilled Schema Density:**

Do NOT use embedding cosine similarity. Use structural completion measurement.

```
gradient = unfulfilled_schema_density(intent.schema, composed_artifact)

where:
  intent.schema     = target USD schema topology (what the output should look like)
  composed_artifact = current state of /octavius/artifact/ (composed via LIVRPS)
  
  density = count of unpopulated schema properties / total schema properties
  
  gradient = 1.0  →  nothing populated (task just started)
  gradient = 0.0  →  fully populated (task complete — absorbing state)
```

This is a **Graph Edit Distance** on USD schemas — integer counting, not floating-point similarity. Deterministic, fast, and auditable.

---

## 3. Agent Lifecycle

### 3.1 The Agent Is the Loop

The agent is NOT the LLM. The agent is the closed loop:

```
┌─────────────────────────────┐
│  USD Sublayer (stateful body │
│  — the "slime trail")        │
│                              │
│  Accumulates state across    │
│  ticks. IS the agent's       │
│  memory, slow variable, body │
└──────────┬──────────────────┘
           │ reads at t
           │ writes at t+1
           │
┌──────────▼──────────────────┐
│  LLM (stateless transition   │
│  function)                   │
│                              │
│  v(t+1) = f(stage_t)        │
│  No persistent state.        │
│  Just the firing impulse.    │
└─────────────────────────────┘
```

**Biological analog:** Physarum polycephalum (slime mold) — navigates mazes with zero internal storage by secreting extracellular slime trails. The substrate IS the memory.

### 3.2 Lifecycle Phases

```
GRADIENT INJECTION
  User intent creates informational gradient at stage root.
  Grammar evaluates intent → produces target skeleton + branch topology.

EMERGENCE  
  Each branch instantiates as: LLM config + scoped USD sublayer + grammar constraints.
  Agent registered in /octavius/agents/{agent_id}/.

EXCURSION (Active Phase — Per Tick)
  1. SENSE:     Read composed root (LOD-filtered) + own sublayer + gradient delta
  2. REACT:     LLM generates response within grammar-defined constraints
  3. INHIBIT:   Author lateral inhibition signal to prevent neighbor duplication
  4. EMIT:      Write structured output to target skeleton paths (choke prims)
  5. PRESENT:   Tag anomalies → write to /octavius/immune/lymph_node/ (V2)
  6. RESOLVIN:  Author resolvin token to /octavius/resolvins/
  7. REST:      If in refractory period → skip this tick entirely (hard API lockout)

CADENCE CHECK (Per Tick — After Emit)
  Compute Semantic Gain: structural diff that survived LIVRPS composition
  Compute Local Gradient: unfulfilled schema density at agent's target paths
  
  CASE 1 — Active:      Semantic Gain > 0 → continue excursion
  CASE 2 — Frustrated:  Semantic Gain = 0, Gradient > 0 → agent was shadowed
                         but task isn't done. Migrate to different target path
                         or enter refractory + retry
  CASE 3 — Satiated:    Semantic Gain = 0, Gradient = 0 → substrate fully
                         satisfies intent at this location. Enter CONCRESCENCE

CONCRESCENCE
  Agent authors terminal state to sublayer.
  Sublayer transitions to read-only (lignification → moved to /fossil_record/).
  Agent is no longer invoked on subsequent ticks.

OBJECTIVE IMMORTALITY
  Lignified state persists as composed USD data.
  Read-only. Contributing to the mean field.
  The fossilized authored state IS the answer.
```

### 3.3 Cadence Engine (Rulkov Map)

The continuous FitzHugh-Nagumo model is replaced by the **Rulkov Map** — a discrete-time difference equation native to tick-based systems.

```
v(t+1) = F(v(t), w(t), I_ext)     # Fast variable — Semantic Gain
w(t+1) = w(t) + G(v(t))           # Slow variable — Resolvin accumulation

where:
  v = Semantic Gain this tick (composed structural diff, NOT token count)
  w = total resolvin count in /octavius/resolvins/ for this agent
  I_ext = local gradient (unfulfilled schema density at agent's target)
  
  F = generation function (LLM output → filtered by composition survival)
  G = resolvin emission rate (proportional to semantic gain, kinetically delayed)
```

**Gain this tick (amendment A1).** v is the gain this tick: target prims where the agent authored a new digest this tick and won `PropertyStack[0]`. Standing ownership is a separate measure.

**CFL Condition (Hard Engineering Constraint):**
Maximum tokens per agent per tick. Prevents chaotic bifurcation (period-doubling) when the discrete trajectory overshoots the attractor basin.

```
MAX_TOKENS_PER_TICK = 1000  # Starting value — calibrate empirically
```

This is not a cost control measure. It is a physics constraint preserving cadence dynamics.

### 3.4 Satiety via Steric Hindrance (Corrected)

**Mechanism:** LIVRPS enforces semantic steric hindrance at Choke Prims.

**Critical distinction — Submission vs. Satiety:**

| Condition | Semantic Gain | Local Gradient | Meaning | Action |
|---|---|---|---|---|
| Active | > 0 | > 0 | Contributing, task unfinished | Continue |
| Contact Inhibition | = 0 | > 0 | Shadowed, but task unfinished | Migrate or refractory+retry |
| Epistemic Satiety | = 0 | = 0 | Substrate satisfies intent here | Concrescence |

An agent that is merely LOSING a LIVRPS competition does not die. It adapts. An agent whose territory is COMPLETE perishes naturally.

**Fixed point (amendment A2).** A tick in which no agent is invoked, every live agent (neither concrescent nor halt-latched) is held (§3.6) and the heads digest is unchanged completes the formation as a fixed point, and the residual gradient is reported. The heads digest is the digest of the composed state the run tracks, sealed at ADVANCE (§7.1).

### 3.5 Reflex Arc (Synchronous Latch)

**Implementation:** Asynchronous detection, synchronous execution. The Sheaf is never broken.

```
DETECTION (Asynchronous — via SdfNotice or equivalent):
  Agent detects critical schema breach, hallucination cascade, or user interrupt.
  Agent flips a HALT_LATCH boolean in its local memory buffer.
  
EXECUTION (Synchronous — next phase-locked tick):
  Orchestrator checks HALT_LATCH before invoking agent's LLM.
  If latched → skip LLM generation → author Halt VariantSet to sublayer.
  The halt propagates through normal composition on the next tick.
```

**The phase-lock is sacred.** No state changes outside the tick cycle. Ever.

### 3.6 Refractory Period (Hard API Lockout)

**Problem solved:** Without refractory periods, two agents with conflicting opinions enter positive feedback loops (hypersynchrony / epileptic seizure).

**Mechanism:** When the Rulkov Map's slow variable ($w$) crosses the refractory threshold, or when an agent enters Contact Inhibition:

```
REFRACTORY STATE:
  Duration: N ticks (configurable per grammar, default 2)
  Behavior: Orchestrator physically SKIPS invoking this agent's LLM.
             No prompt sent. No API call made. No tokens consumed.
             Agent's sublayer is frozen for N ticks.
  Purpose:  Allows the global LIVRPS composition to settle.
            Prevents hallucination during rest phases.
  Countdown: Once per tick in which the agent is not invoked.
  Exit:     At zero, agent wakes and re-enters SENSE phase with fresh composed read.
  Memo hold: A waking agent whose request is unchanged and whose last completed
             call produced no gain stays refractory for one more tick.
```

Countdown, wake and memo hold: amendment A2.

---

## 4. Grammar System (L-System Engine)

### 4.1 Grammar Storage and Weismann Barrier

Grammars are stored under `/octavius/grammar/` and are **architecturally read-only** to agents. No agent can write to this namespace. Enforcement is structural (permission-based), not policy-based.

Only an offline **Meta-Evaluator** can modify grammars between task executions. This prevents Muller's Ratchet (accumulated grammar noise across generations).

### 4.2 Grammar Schema

```
Grammar Prim: /octavius/grammar/{grammar_name}
  ├── axiom:           string (initial decomposition rule)
  ├── growth_mode:     enum (determinate | limit_cycle)  # Grammar-declared, not detected
  ├── rules:           relationship[] → rule prims
  ├── target_skeleton: relationship → /octavius/artifact/ structure definition
  ├── parameters:      dict (global grammar parameters)
  └── variant_sets:    formation phases (research → synthesis → review)

Rule Prim: /octavius/grammar/{grammar_name}/rules/{rule_name}
  ├── condition:       string (when this rule fires)
  ├── branching:       int (child branches to spawn)
  ├── agent_model:     string (haiku | sonnet | opus — cost control lever)
  ├── tool_budget:     string[] (allowed tools for spawned agents)
  ├── scope:           string (USD prim path — readable stage region)
  ├── target_paths:    string[] (choke prims — where agent MUST author)
  ├── output_schema:   string (required structure of authored state)
  ├── max_ticks:       int (CFL-informed maximum lifetime)
  ├── resolvin_rate:   float (resolvin emission per unit of semantic gain)
  ├── inhibit_scope:   int (lateral inhibition radius in parent levels)
  ├── read_scope:      int (composed stage read radius in parent levels)
  └── refractory_ticks:int (mandatory rest ticks, default 2)
```

**Enforcement (amendment A3).** `max_ticks` is enforced as the agent's lifetime. `read_scope`, in parent levels, is the distance up to which other prims render as excerpts. `tool_budget` entry `"memory_read"` enables the read round (milestone M3 of the memory design, which returns to its own gate).

### 4.3 Turing Pattern Control

Tunable via grammar rule parameters:

```
SPOT TOPOLOGY (isolated specialist clusters):
  read_scope: 1 parent level (narrow)
  inhibit_scope: 3 parent levels (wide)
  
STRIPE TOPOLOGY (sequential pipeline stages):
  read_scope: 2 parent levels
  inhibit_scope: 2 parent levels (equal)

CUSTOM:
  Grammar declares "topology": "specialist_swarm" | "pipeline" | "custom"
  Read/inhibit scopes derived from topology declaration
```

**Pathological pattern:** Misaligned rates produce Belousov-Zhabotinsky oscillation (perpetual traveling waves consuming infinite compute). Macrophage temporal pattern detector catches this.

### 4.4 Formation Transforms (Generational Transitions)

**Quorum sensing** triggers generation transitions, not "all agents complete."

```
quorum_threshold = alpha * ln(N_active)

where:
  N_active = number of currently active (non-lignified) agents
  alpha = grammar-defined sensitivity parameter

When resolvin_count_in_shared_namespace > quorum_threshold:
  → Grammar evaluates next variant set
  → Active agents swap VariantSets (role change, not respawn)
  → New generation begins with transformed rules
  → Previous generation's authored state persists as composed context
```

Dynamic scaling prevents: half-pruned formations that never trigger transition.

### 4.5 Somatic Hypermutation (Plasmid Model)

```
RUNTIME:
  Agent encounters novel sub-problem not covered by grammar.
  Agent authors micro-grammar variation to /agents/{id}/plasmids/.
  Sibling agents may read and adopt the plasmid temporarily.
  Plasmids are VOLATILE — they do not survive formation lifecycle.

POST-TASK:
  Offline Meta-Evaluator reviews plasmids from completed formations.
  Successful plasmids (correlated with high semantic gain) promoted to germline.
  Failed plasmids discarded.
  
WEISMANN BARRIER: Plasmids NEVER touch /octavius/grammar/. 
Promotion is an offline, supervised operation.
```

---

## 5. Immune System (V1 — Innate Only)

Adaptive immunity (lymph nodes, T-cells, dendritic cells) is deferred to V2. V1 ships with innate immunity only.

### 5.1 Macrophage Agents

**Implementation:** Non-LLM agents. Fast Python heuristics. Zero API calls.

**Responsibilities:**
- **Schema validation:** Malformed prims → instant deletion
- **Orphan cleanup:** Agent sublayers without active agent → archive to fossil record
- **Stigmergic decay:** Prims in `/octavius/resolvins/` and `/octavius/agents/` unreferenced for N ticks → archive to Payload
- **Temporal pattern detection:** Agent rewriting same prim >3 consecutive ticks → flag as re-entrant limit cycle → force apoptosis
- **BZ oscillation detection:** Two agents alternating overwrites at same path → flag as hypersynchrony → force both to refractory

### 5.2 Tolerance Tags (CD47 — "Do Not Eat Me")

**Problem:** Creative lateral-thinking branches look anomalous to macrophages.

**Mechanism:** Any agent can tag a sibling's output with a CD47 tolerance marker at `/octavius/immune/tolerance_tags/{prim_path}`. This shields the tagged prim from macrophage cleanup for N ticks. After N ticks, the tag expires and normal rules apply.

**No LLM required.** Tags are authored as standard USD metadata. Macrophages check for tag existence before acting.

---

## 6. Growth Modes

### 6.1 Determinate Growth (Convergent Tasks)

```
growth_mode: determinate

Behavior:
  Grammar runs to exhaustion.
  All branches resolve via cadence.
  Absorbing state phase transition.
  Final tableau = composed /octavius/artifact/ IS the deliverable.
  Token Gravity: ENABLED (depth-based budget decay)
```

### 6.2 Limit Cycle (Open-Ended Tasks)

```
growth_mode: limit_cycle

Behavior:
  Meristematic root — never collapses.
  Active agents exist at branch tips only.
  Completed sub-tasks lignify into /fossil_record/ payloads.
  Non-Equilibrium Steady State: wake on input, process delta, rest.
  Token Gravity: DISABLED (meristematic root would suffocate)
  
Balance: 
  Macrophage decay rate matches new state authoring rate.
  Inflow = outflow. Fixed amplitude heartbeat.
```

**Mode is grammar-declared** (`is_limit_cycle` flag on intent prim). Dynamic detection is mathematically undecidable (the Halting Problem).

---

## 7. Tick Orchestration

### 7.1 Phase-Locked Tick Cycle

```
TICK t:
  1. COMPOSE:     USD stage composes all sublayers via LIVRPS → global section
  2. MEASURE:     Compute gradient, semantic gain deltas, substrate temperature
  3. DISTRIBUTE:  Build per-agent prompts with LOD-filtered composed state
  4. INVOKE:      Parallel LLM calls for all active, non-refractory agents
  5. COLLECT:     Gather responses (hard timeout: 30 seconds per agent)
  6. AUTHOR:      Write agent outputs to sublayers + resolvins to shared namespace
  7. EVALUATE:    Run cadence check (Rulkov Map) per agent; count refractory down (§3.6)
  8. IMMUNE:      Run macrophage sweep (schema, orphans, patterns)
  9. QUORUM:      Check resolvin concentration → formation transform if threshold met
  10. ADVANCE:    Increment tick counter, seal heads digest, check fixed point (§3.4) → TICK t+1
```

### 7.2 API Timeout

```
AGENT_TIMEOUT = 30 seconds

If an agent's LLM call does not return within timeout:
  → Agent misses this tick's composition
  → Agent enters forced refractory for 1 tick
  → The heartbeat waits for no cell
```

30 seconds: amendment A4. Commit `e4fa2e0` raised the value from 7 seconds because real calls needed more time; `src/tick/invoker.py` holds it as `AGENT_TIMEOUT_SECONDS`.

### 7.3 Scale Behavior

| Agent Count | Behavior | Notes |
|---|---|---|
| 2–4 | Optimal for V1 | High-fidelity collaborative processing |
| 5–10 | Standard formation | Typical grammar output |
| 10–50 | Large formation | LOD filtering critical for context windows |
| 50–200 | Ceiling | API sync barrier becomes dominant cost. Tick duration = slowest agent |
| 200+ | Not recommended V1 | Requires async tick architecture (future) |

---

## 8. Engineering Constraints

| Constraint | Source | Implementation | Default |
|---|---|---|---|
| CFL Condition | Rulkov Map dynamics | Max tokens per agent per tick | 1000 |
| Weismann Barrier | Muller's Ratchet prevention | /grammar/ is read-only to agents | Architectural |
| Platform Capacity | Grand Central model | Max concurrent active agents | 10 (V1) |
| Refractory Period | Hypersynchrony prevention | Hard API lockout for N ticks | 2 ticks |
| Token Gravity | Infinite branching prevention | Budget decays with hierarchy depth | Enabled (determinate) / Disabled (limit cycle) |
| Mean Field Only | O(N) scaling | Agents read composed root only | Architectural |
| Phase Lock | Sheaf integrity | No state changes outside tick cycle | Architectural |
| API Timeout | Tick synchronization | Hard timeout per LLM invocation | 30 seconds |
| Semantic LOD | Context window protection | Distance-based detail filtering | 3 tiers |

---

## 9. Relationship to Harlo (RAGU Model)

Octavius and Harlo are different products on the same substrate shelf.

| | Harlo | Octavius |
|---|---|---|
| Philosophy | Conservation (protect the human) | Multiplication (extend the human) |
| Agents | Single cognitive twin | Many choreographic agents |
| Substrate | USD cognitive state | USD semantic work state |
| Termination | Human burnout / session lifecycle | Intrinsic cadence / dissipative resolution |
| Shared | USD composition, LIVRPS, stage factory, MCP transport | Same |

**Current strategy:** Octavius is a standalone repo. Shared substrate layer extracted later when both products are mature enough to reveal the natural seam.

**Future integration path:** Harlo as root node managing human cognitive state. Octavius as branching layer extending human capacity. Harlo burnout detection triggers Octavius formation pauses. Octavius results feed into Harlo's cognitive twin for persistent memory.

---

## 10. V1 Scope (What Ships First)

### V1 Includes:
- USD stage topology with choke prims
- Single grammar (patent application)
- Tick orchestrator with phase-locked cycle
- Rulkov Map cadence engine with semantic gain measurement
- Steric hindrance satiety (corrected: submission vs. satiety)
- Resolvin accumulation in shared namespace
- Quorum sensing for formation transforms
- Refractory period with hard API lockout
- Semantic LOD mask (3-tier)
- Innate immune system (macrophages + tolerance tags)
- Determinate growth mode
- MCP server for human interaction

### V1 Defers:
- Adaptive immunity (lymph nodes, T-cells)
- Limit cycle growth mode
- Somatic hypermutation (plasmid model)
- Turing pattern tuning
- Reflex arc (synchronous latch)
- Multi-grammar support
- Fossil record querying
- Offline Meta-Evaluator for grammar evolution
- Harlo integration

### V1 Target:
Run the patent application grammar end-to-end. 4–6 agents. Observe cadence. Validate steric hindrance. Measure semantic gain. Produce a composed artifact. Dogfood on Octavius's own patent filing.

---

## 11. Theoretical Lineage

| Concept | Source | Application |
|---|---|---|
| Dissipative Structures | Prigogine (Nobel 1977) | Agent lifecycle |
| Process Philosophy | Whitehead (1929) | Agents as Actual Occasions |
| Sheaf Theory | Algebraic Topology | USD LIVRPS as categorical gluing |
| Mean-Field Theory | Statistical Mechanics | Agents read composed root only |
| Rulkov Map | Rulkov (2001) | Discrete excitable cadence dynamics |
| Active Inference | Friston | Epistemic satiety via prediction error minimization |
| IFFL (Type 1) | Uri Alon | Resolvin emission as delayed self-termination |
| Coupled Map Lattices | Kaneko | Discrete spatiotemporal dynamics |
| Kuramoto Synchronization | Kuramoto | Collective concrescence via coupling threshold |
| Slaving Principle | Haken (Synergetics) | Order parameters slave agent dynamics |
| Dissipative Adaptation | England (MIT) | Coordination as thermodynamic least action |
| L-Systems | Lindenmayer (1968) | Grammar-governed agent branching |
| Stigmergy | Grassé (1959) | Substrate-mediated coordination |
| Downward Causation | Ellis, Noble | LIVRPS constraining agent freedom |
| Steric Hindrance | Chemistry | LIVRPS shadowing as substrate resistance |
| Resolution Pharmacology | Serhan (2000s) | Self-terminating cascades |
| Bioelectric Fields | Levin | Tissue-level coordination gradients |
| Unfulfilled Schema Density | Architecture-native | Gradient measurement via graph edit distance |

---

## 12. Glossary

| Term | Definition |
|---|---|
| Absorbing State | Stage configuration from which the system cannot exit — the final tableau |
| Cadence | Intrinsic process shape that contains its own ending |
| Choke Prim | Shared target path in the artifact skeleton where agents must compete |
| Concrescence | Agent achieving satisfaction — the process completing its shape |
| CFL Condition | Max tokens per tick to prevent chaotic bifurcation |
| Dissipative Structure | Process that exists solely to resolve a thermodynamic gradient |
| Epistemic Satiety | Agent's discovery that its outputs produce zero new semantic gain |
| Formation | A group of agents executing a single generation of a grammar |
| Global Section | The composed USD root — the complete, conflict-resolved view |
| Gradient | Informational distance between user intent and current artifact state |
| Lignification | Branch transitioning from active to read-only (fossilization) |
| Mean Field | The composed stage state that all agents read — the collective gravity |
| Objective Immortality | Read-only USD state left behind by a perished agent |
| Resolvin | Exhaust token emitted by agent activity that accumulates toward completion |
| Semantic Gain | Structural diff that survived LIVRPS composition — real work, not word count |
| Steric Hindrance | LIVRPS rejecting redundant contributions at shared target paths |
| Target Skeleton | Grammar-defined artifact structure that agents compose into |
| Tick | One complete phase-locked cycle of sense-react-emit-compose |
| Weismann Barrier | Architectural read-only protection of the master grammar |

---

*Built from the inside out. Five rounds of theoretical development. Grounded in physics. Ready for code.*

*Octavius v1.0.0 — Build the chamber. Let the agents fall.*
