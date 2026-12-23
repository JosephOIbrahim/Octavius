# Full guide

[Back to the README](../README.md)

The complete reference. The README is the short version.

---

## Octavius

**Patent Pending** | Apache 2.0 | [Architecture](../ARCHITECTURE.md)

A choreographic agent substrate where autonomous agents coordinate through compositional awareness on a shared USD stage. Agents don't message each other --- they read and write to a shared environment. Coordination emerges from the physics of the substrate, not from orchestration logic.

```
v0.9.1 --- Specification release. No code changed.
           ARCHITECTURE.md amendments A1-A4 applied. Memory substrate design approved.
v0.9.0 --- First live formation. Real LLM agents. Intrinsic concrescence.
           6 agents spawn, 3 shadowed by LIVRPS, 8 artifact sections authored.
           Physics verified with real Anthropic API calls.
138 tests passing.
```

---

SYNAPSE v5.67.2 uses Octavius's private context composition in its optional
memory LOOP. See the [integration record](synapse-loop.md) for the exact
qualified sources and scope; the SYNAPSE path does not run agent formation.

---

## How to Read This Page

This page has four main parts, and you can read them in any order.

**The idea** explains what Octavius is and why it coordinates agents the way it does. It is short, and it is the best place to start if the project is new to you.

**The diagrams** show the moving parts. Each one carries a label. *As built* means the diagram matches the code in this release. *As specified* means it follows [ARCHITECTURE.md](../ARCHITECTURE.md), and the code does not do all of it yet.

**Getting started** takes you from a fresh clone to a running formation in five steps. If you only want to run it, go straight to [Getting Started](#getting-started).

**Status and roadmap** says what works today, what does not work yet, and what comes next.

---

## What Makes This Different

Every multi-agent framework coordinates agents through message passing. Octavius coordinates agents through **stigmergy** --- agents modify a shared substrate, and other agents react to the modified environment. Like termites building arches, like neurons in a bioelectric field, like dancers in a Busby Berkeley choreography.

The substrate is **USD (Universal Scene Description)** --- a hierarchical, composable, deterministically-resolved state system. Its composition engine (LIVRPS) is a mathematical sheaf --- a categorical gluing functor that computes the unique global truth from local agent contributions.

Agents are **dissipative structures** --- they emerge to resolve an informational gradient (user intent) and naturally perish when the gradient is flat. No timeouts. No kill signals. Intrinsic completion through cadence.

---

## Core Concepts

These are the terms the rest of the page uses. Each one is a single idea.

| Concept | What It Means |
|---|---|
| Thermodynamic Chamber | The architect designs conditions, not agents |
| Stigmergic Coordination | Agents coordinate through shared substrate, not messages |
| Dissipative Agents | Agents exist to resolve gradients, perish when done |
| Intrinsic Cadence | Completion is a structural property, not an external signal |
| Compositional Sheaf | USD LIVRPS as algebraic topology --- math IS the implementation |
| Choke Prims | Shared target paths where agents must compete |
| Steric Hindrance | LIVRPS shadowing redundant contributions at shared paths |
| Semantic Gain | Real work = new content authored this tick that wins composition (A1), not token count |
| Resolvin Quorum | Exhaust tokens accumulate toward formation phase transitions |
| Fixed Point | A tick with no calls, every live agent held and nothing new composed ends the formation (A2) |

---

## Architecture Diagrams

### System Architecture (as specified)

Every prim in this diagram exists on the stage today. The arrows are the flows the spec describes. Two of them, resolvin prims and the fossil record, are not written by today's tick loop yet (memory design, finding F7).

```mermaid
graph TB
    subgraph "The Thermodynamic Chamber"
        Intent["User Intent<br/>(Highest LIVRPS Priority)"]
        
        subgraph "USD Stage (Global Section)"
            Artifact["/octavius/artifact/<br/>Choke Prims (Target Skeleton)"]
            Agents["/octavius/agents/<br/>Per-Agent Sublayers"]
            Resolvins["/octavius/resolvins/<br/>Shared Resolvin Namespace"]
            Grammar["/octavius/grammar/<br/>L-System Rules (Read-Only)"]
            Immune["/octavius/immune/<br/>Macrophage System"]
            Fossil["/octavius/fossil_record/<br/>Lignified Branches"]
        end
        
        Intent -->|"Gradient Injection"| Artifact
        Agents -->|"Author Opinions"| Artifact
        Artifact -->|"LIVRPS Composition"| Agents
        Agents -->|"Emit Tokens"| Resolvins
        Resolvins -->|"Quorum Sensing"| Grammar
        Immune -->|"Sweep & Validate"| Agents
    end
    
    style Intent fill:#e1f5fe
    style Artifact fill:#fff3e0
    style Grammar fill:#f3e5f5
    style Immune fill:#e8f5e9
    style Fossil fill:#efebe9
```

---

### Agent Lifecycle (as specified, amended in v0.9.1)

An agent lives through a small set of states. This diagram follows ARCHITECTURE.md §3.3 to §3.6 and §4.2, including amendments A1 to A3.

```mermaid
stateDiagram-v2
    [*] --> Emergence: Grammar evaluates axiom
    Emergence --> Active: Agent spawned with sublayer

    Active --> Active: Gain this tick > 0, Gradient > 0
    Active --> Frustrated: Gain this tick = 0, Gradient > 0 (shadowed by LIVRPS)
    Active --> Satiated: Gain this tick = 0, Gradient = 0 (territory complete)
    Active --> Refractory: D3 --- call timed out or failed, 1 tick

    Frustrated --> Refractory: D4 --- sleep, don't migrate (V1)
    Refractory --> Refractory: Count down once per tick not invoked
    Refractory --> Active: Wake at zero, fresh composed read

    Satiated --> Concrescence: Terminal state authoring
    Concrescence --> [*]: Lignification (read-only USD state)

    note left of Frustrated
        Steric Hindrance:
        LIVRPS rejected this
        agent's contribution.
        Task isn't done ---
        agent adapts.
    end note

    note right of Refractory
        Memo hold (A2):
        a waking agent whose
        request is unchanged and
        whose last call produced
        no gain stays refractory
        one more tick.
    end note

    note right of Concrescence
        Objective Immortality:
        Agent's authored state
        persists as composed
        USD data forever.
        Lifetime (A3): an agent
        invoked max_ticks times
        also concresces.
    end note
```

Today's tick loop does not yet do three things shown here. It counts standing ownership as gain, so an agent that holds its sections stays active. It never counts refractory down, so a refractory agent does not wake and the memo hold never applies. It does not enforce `max_ticks` as a lifetime. [Known Gaps](#known-gaps) has the details.

---

### Tick Cycle (as specified, amended in v0.9.1)

Every change to the stage happens inside this cycle. Calls to the model run in parallel, and every write to USD happens on one thread.

```mermaid
flowchart LR
    C[1. COMPOSE<br/>LIVRPS] --> M[2. MEASURE<br/>Gradient + Gain]
    M --> D[3. DISTRIBUTE<br/>LOD-Filtered Prompts]
    D --> I[4. INVOKE<br/>Parallel LLM Calls]
    I --> CO[5. COLLECT<br/>30s Hard Timeout]
    CO --> A[6. AUTHOR<br/>Single-Thread USD]
    A --> E[7. EVALUATE<br/>Rulkov Map Cadence<br/>Refractory Countdown]
    E --> IM[8. IMMUNE<br/>Macrophage Sweep]
    IM --> Q[9. QUORUM<br/>Resolvin Check]
    Q --> AD[10. ADVANCE<br/>Tick t+1<br/>Fixed-Point Check]
    AD --> C
    AD -->|"Fixed point"| Done(["Formation complete"])
    
    style C fill:#e3f2fd
    style I fill:#fff8e1
    style A fill:#fce4ec
    style IM fill:#e8f5e9
    style Q fill:#f3e5f5
    style Done fill:#efebe9
```

Steps 7 and 10 follow the amended spec. Today's tick loop does not count refractory down and has no fixed-point check, so a formation runs until its tick cap. The memory path adds both in milestone M1.

---

### Grammar System (as specified)

The grammar decides which agents exist and what they compete for. It lives behind the Weismann Barrier, so no code path writes to it.

Spawning agents and generating the choke prims work as drawn. The phase change works differently today. A quorum moves the formation to the next name in the grammar's phase list (research, synthesis, review), but no rules are swapped yet.

```mermaid
graph TD
    subgraph "Weismann Barrier (Read-Only)"
        Axiom["Axiom: 'decompose'"]
        Rules["Production Rules"]
        Skeleton["Target Skeleton Definition"]
        Variants["Variant Sets<br/>(Formation Phases)"]
    end
    
    Axiom -->|"Evaluate"| Branches["Branch Topology<br/>(Agent Spawn Specs)"]
    Skeleton -->|"Generate"| Choke["Choke Prims<br/>/octavius/artifact/*"]
    Rules -->|"Configure"| Branches
    Branches -->|"Spawn"| A1["Agent 1"]
    Branches -->|"Spawn"| A2["Agent 2"]
    Branches -->|"Spawn"| AN["Agent N"]
    
    Resolvins2["Resolvin<br/>Accumulation"] -->|"Quorum<br/>Threshold"| Variants
    Variants -->|"Swap"| Rules
    
    style Axiom fill:#f3e5f5
    style Choke fill:#fff3e0
    style Resolvins2 fill:#e8f5e9
```

---

### Module Map (as built)

Each phase of the build is one package under `src/`. An arrow means the package it points to imports the package it starts from. The scripts in `scripts/` import every package and wire them together, so the immune system reaches the tick loop as an argument, not as an import. Only the scripts' three inputs that nothing else imports are drawn.

```mermaid
graph LR
    subgraph "Phase 1: Foundation"
        Stage["stage/<br/>topology, composer,<br/>gradient, semantic_gain,<br/>lod_mask, temperature"]
    end
    
    subgraph "Phase 2: Grammar"
        GrammarMod["grammar/<br/>parser, evaluator,<br/>skeleton, transform"]
    end
    
    subgraph "Phase 3: Agent"
        Agent["agent/<br/>cadence, satiety,<br/>refractory, concrescence,<br/>loop"]
    end
    
    subgraph "Phase 4: Tick"
        Tick["tick/<br/>orchestrator, invoker,<br/>quorum, reflex"]
    end
    
    subgraph "Phase 5-6: Systems"
        ImmuneMod["immune/<br/>macrophage, decay,<br/>tolerance"]
        Resolvin["resolvin/<br/>emitter, sensor"]
    end
    
    subgraph "LLM Integration"
        LLM["llm/<br/>prompt_builder,<br/>anthropic_callable"]
    end
    
    subgraph "Phase 7-8: Interface"
        MCP["mcp/<br/>server, tools"]
        Scripts["scripts/<br/>health_check,<br/>first_formation,<br/>first_formation_live"]
    end
    
    Stage --> GrammarMod
    Stage --> Agent
    Stage --> Tick
    Stage --> ImmuneMod
    Stage --> Resolvin
    Stage --> MCP
    GrammarMod --> Agent
    GrammarMod --> Tick
    Agent --> Tick
    Agent --> ImmuneMod
    Agent --> LLM
    LLM --> Tick
    Resolvin --> MCP
    Tick --> Scripts
    ImmuneMod --> Scripts
    MCP --> Scripts
    
    style Stage fill:#e3f2fd
    style Tick fill:#fff8e1
    style Agent fill:#fce4ec
    style LLM fill:#e0f2f1
```

---

## First Live Formation Results (v0.9.0)

The patent application grammar ran end-to-end with real Anthropic API calls (Claude Sonnet + Opus):

```
6 agents spawn        2 researchers (Sonnet), 2 claims drafters (Opus), 2 spec writers (Sonnet)
3 agents shadowed     LIVRPS steric hindrance --- weaker opinions rejected on tick 0
3 agents active       Winners author to 8 choke prims across 25 ticks
3 phases traversed    research -> synthesis -> review via resolvin quorum sensing
175 resolvins emitted Accumulating across the full formation lifecycle
8 sections authored   Prior art, claims, specification --- real structured content
Gradient: 1.0 -> 0.083  Near-complete artifact (only unassigned section remains)

Cost: ~222K input / ~66K output tokens (~$0.14 Haiku --- $1.66 Sonnet)
```

The agents don't know about each other. They read the same stage. They write to shared paths. LIVRPS resolves who wins. The losers feel the substrate resist. That's the whole idea.

These are the recorded results of that run. The Sonnet model it used has since been retired, so Step 5 below runs on Haiku instead. At Haiku 4.5's listed price, the same token counts would cost about $0.55.

---

## Getting Started

This takes five steps and about five minutes. At the end, you will see agents running.

---

### Before You Start

You need two things installed. If you're an artist with Houdini/Solaris experience, you probably have both already.

| What | Why | How to check |
|---|---|---|
| **Python 3.12** | Runtime (the version Octavius is tested on) | `python --version` should say 3.12.x |
| **Git** | To clone this repo | `git --version` should show anything |

> **Don't have Python 3.12?**
> - **Windows:** Download from [python.org/downloads](https://www.python.org/downloads/release/python-31210/). Check "Add to PATH" during install.
> - **Mac:** `brew install python@3.12`
> - **Linux:** `sudo apt install python3.12 python3.12-venv`

---

### Step 1 of 5 --- Get the code

```bash
git clone https://github.com/JosephOIbrahim/Octavius.git
cd Octavius
```

**You should see:** A folder with `ARCHITECTURE.md`, `CLAUDE.md`, `README.md`, `src/`, `tests/`, etc.

---

### Step 2 of 5 --- Create an isolated environment

This keeps Octavius's dependencies separate from everything else on your machine. Nothing outside this folder gets touched.

**Windows (PowerShell or CMD):**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**Mac / Linux:**
```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

**You should see:** Your terminal prompt now starts with `(.venv)`. That means you're inside the isolated environment.

> **If `python` gives you 3.13 or 3.14:** Use `python3.12` explicitly instead of `python` in every command below.

---

### Step 3 of 5 --- Install dependencies

```bash
pip install usd-core pydantic anthropic httpx pytest pytest-asyncio
```

This installs everything Octavius needs: USD (the scene description engine), Pydantic, the Anthropic SDK and pytest. The scripts run straight from this folder, so there is nothing else to install.

> **Why not `pip install -e ".[dev]"`?** It fails today. The build settings in `pyproject.toml` don't say which folder holds the package, and `usd-core` isn't in its dependency list.

**You should see:** A wall of text ending with `Successfully installed ...` and a list of packages including `usd-core`.

> **If this fails:** The most common issue is Python version. Octavius is tested on Python 3.12. Run `python --version` inside your `.venv` to double-check.

---

### Step 4 of 5 --- Verify everything works

```bash
python scripts/health_check.py
```

**You should see:**
```
============================================================
OCTAVIUS HEALTH CHECK
============================================================

[USD]
  USD version: (0, 26, 11)

[Modules]
  src.stage: OK
  src.grammar: OK
  src.agent: OK
  src.tick: OK
  src.immune: OK
  src.resolvin: OK
  src.mcp: OK

[Grammar]
  Grammar: patent_application (3 rules, 4 skeleton sections)

============================================================
ALL CHECKS PASSED
============================================================
```

**If something says FAILED:** Read the error message. It almost always tells you exactly what's missing.

---

### Step 5 of 5 --- Run your first formation

You have two options. The **placeholder** run needs no API key. The **live** run uses real LLM agents.

**Option A --- Placeholder (no API key, instant):**
```bash
python scripts/first_formation.py
```
Uses placeholder responses. You'll see the full physics --- steric hindrance, quorum sensing, phase transitions --- but the artifact content won't be meaningful.

**Option B --- Live with real LLM agents:**

Read this first. Two of the grammar's three rules use `sonnet`, which maps to `claude-sonnet-4-20250514`. Anthropic retired that model on 2026-06-15, so those calls fail. A failed call leaves its agent refractory for the rest of the run.

Until milestone M0 updates the model map, run every agent on Haiku. The `haiku` setting maps to `claude-haiku-4-5-20251001`, which Anthropic listed as active on 2026-12-19.

**Mac / Linux:**
```bash
export ANTHROPIC_API_KEY="your-key-here"
export OCTAVIUS_MODEL_OVERRIDE=haiku
python scripts/first_formation_live.py
```

**Windows PowerShell:**
```powershell
$env:ANTHROPIC_API_KEY="your-key-here"
$env:OCTAVIUS_MODEL_OVERRIDE="haiku"
python scripts/first_formation_live.py
```

**Windows CMD:**
```bat
set ANTHROPIC_API_KEY=your-key-here
set OCTAVIUS_MODEL_OVERRIDE=haiku
python scripts/first_formation_live.py
```

**What you'll see (live):**

1. The patent application grammar loads, with 3 rules and 12 choke prims.
2. Six agents spawn: two prior-art researchers, two claims drafters and two spec writers.
3. On tick 0, **steric hindrance fires**, and LIVRPS composition shadows three of the agents.
4. The three winners keep authoring for up to 25 ticks. Resolvins accumulate, and the formation moves through its phases.
5. Structured content appears in the prior art, claims and specification sections.
6. The v0.9.0 run used about 222,000 input and 66,000 output tokens. At Haiku 4.5's listed price of $1 per million input tokens and $5 per million output tokens, that is about $0.55.

The live route was last run in full at v0.9.0, with the Sonnet and Opus mix shown above.

---

### Running the tests

```bash
python -m pytest tests/ -v
```

138 tests. Should all pass. Takes about 60 seconds (two tests intentionally wait out the 30s timeout to verify the timeout mechanism works).

---

### Where to Go Next

- **Read [ARCHITECTURE.md](../ARCHITECTURE.md)** to understand the physics.
- **Write your own grammar.** Create a `.usda` file under `grammars/`, following the patent application example.
- **Tune the prompt builder.** `src/llm/prompt_builder.py` controls gradient-aware urgency and the agent instructions.
- **Adjust the rest period.** Each grammar rule sets `refractory_ticks`. The 30-second call timeout is a constant in `src/tick/invoker.py`. A rule's `max_ticks` is parsed but not enforced yet, and each script sets its own tick cap: 10 for the placeholder run and 25 for the live run.

---

## Engineering Constraints

| Constraint | Source | Default |
|---|---|---|
| CFL Condition | Rulkov Map dynamics | 1000 tokens/agent/tick |
| Weismann Barrier | Muller's Ratchet prevention | /grammar/ is read-only |
| Platform Capacity | Grand Central model | 10 concurrent agents (V1) |
| Refractory Period | Hypersynchrony prevention | 2 ticks hard lockout |
| API Timeout | Tick synchronization | 30 seconds per agent |
| Semantic LOD | Context window protection | 3 tiers (Full/Schema/Summary) |
| Phase Lock | Sheaf integrity | No state changes outside tick cycle |
| USD Authoring | Segfault prevention | Single-threaded (D1) |

---

## Status and Roadmap

### What Works Today

The legacy tick loop runs a whole formation, with placeholder or live agents. Agents spawn from the grammar, LIVRPS composition decides every winner, steric hindrance fires at the choke prims, and resolvin quorum moves the formation through its phases. All 138 tests pass.

Release v0.9.1 changes no code. It applies amendments A1 to A4 to ARCHITECTURE.md and publishes the approved [memory substrate design](designs/memory_design.md).

---

### Known Gaps

The memory design measured the current code before it proposed any change. These are the gaps that matter most when you run Octavius today.

1. **Winners do not finish on their own.** Gain counts standing ownership, so an agent that holds its sections stays active, and the formation runs to its tick cap (finding F1). The amended spec counts gain this tick (A1) and completes at a fixed point (A2).
2. **Refractory agents never wake.** An agent that times out, fails or is frustrated stays refractory for the rest of the run, so D4's retry never happens (finding F14). The amended spec counts refractory down (A2).
3. **`[SECTION COMPLETE]` overwrites content.** A reply that holds only the sentinel replaces the agent's earlier text (finding F3).
4. **The `sonnet` model id is retired.** Calls to it fail (finding F13). Step 5 shows how to run on Haiku for now.
5. **The substrate slows down at scale.** At 200 agents and 2,000 prims, the substrate's own work takes about 8.4 seconds per tick, most of it spent filtering the stage once for each agent. Each prompt then holds about 213,000 characters, a size set by the number of prims rather than the number of agents (findings F9 and F10).

The memory path in milestone M1 addresses gaps 1, 2, 3 and 5. Milestone M0 updates the model map. Fixes for the legacy path itself, starting with the refractory countdown and the sentinel, follow the M1 gate.

The design lists [every finding with its evidence](designs/memory_design.md#2-findings-that-drive-the-design), along with the [adjacent findings](designs/memory_design.md#12-adjacent-findings-other-modules-this-design-changes-none-of-them) in other modules.

---

### Roadmap: the Memory Substrate

Octavius already treats each agent's USD sublayer as its memory. The [memory design](designs/memory_design.md) adds an opt-in memory path around it. USD stays canonical, and it still decides every winner.

The memory path adds four things:

- **A provenance trail.** It is content-addressed and append-only, so no opinion authored through the tick cycle is ever lost.
- **Budgeted views.** A section graph gives each agent a distance-ordered slice of the composed artifact that fits its budget.
- **Write-intent tools.** Agents answer with tool calls instead of free text, including an explicit `nothing_to_add`.
- **A fixed point.** Cadence rulings let a formation stop when a tick changes nothing that survives composition.

The path is opt-in. With `FormationState(memory=None)`, which stays the default, every existing code path runs exactly as it does today.

Milestone M0 has not started, so nothing in the two diagrams below exists in `src/` yet.

**The milestones (planned):**

```mermaid
flowchart LR
    M0["M0 Instrument<br/>receipts, benchmark,<br/>baseline evaluation"] --> M1["M1 Memory path<br/>Python, opt-in<br/>tag v0.10.0"]
    M1 --> M2["M2 Native planner<br/>Rust, optional<br/>merges only if it clears the gate"]
    M1 -.->|"addendum gate first"| M3["M3 Caching and<br/>read round"]
    M1 -.->|"addendum gate first"| M4["M4 Durability"]
    
    style M0 fill:#e3f2fd
    style M1 fill:#fff8e1
    style M2 fill:#fce4ec
```

**One tick on the memory path (planned):**

```mermaid
flowchart TD
    Stage["Composed USD stage<br/>canonical, decides every winner"] -->|"one read pass per tick"| Snap["Snapshot"]
    Snap --> Trail["Provenance trail<br/>content-addressed, append-only"]
    Snap --> Plan["View planner<br/>budgeted, distance-ordered"]
    Plan --> Req["One request per agent"]
    Req -->|"parallel calls, no USD access"| Tools["Write-intent tools<br/>write_section, link_sections,<br/>note_to_self, nothing_to_add"]
    Tools -->|"single-thread Sdf writes"| Stage
    Trail --> Seal["Heads digest<br/>sealed at ADVANCE"]
    Seal -->|"digest unchanged and every live agent held"| FP(["Fixed point:<br/>formation complete"])
    
    style Stage fill:#fff3e0
    style Trail fill:#e8f5e9
    style Plan fill:#e3f2fd
    style FP fill:#efebe9
```

Rust enters only in M2, as an exact copy of the Python view planner. It merges only if its plans are identical to Python's, it runs at least ten times faster, and it saves at least 100 ms per tick at 200 agents and 2,000 prims. No Rust code reads or writes USD.

---

## Theoretical Lineage

Prigogine (dissipative structures) . Whitehead (process philosophy) . Sheaf Theory (algebraic topology) . Haken (synergetics / slaving principle) . England (dissipative adaptation) . Rulkov (discrete excitable dynamics) . Friston (active inference) . Uri Alon (incoherent feed-forward loops) . Kaneko (coupled map lattices) . Kuramoto (synchronization) . Lindenmayer (L-systems) . Grasse (stigmergy) . Serhan (resolution pharmacology) . Levin (bioelectric fields)

---

## Relationship to Harlo

Octavius and [Harlo](https://github.com/JosephOIbrahim/Harlo) are different products on the same substrate shelf.

| | Harlo | Octavius |
|---|---|---|
| Philosophy | Conservation (protect the human) | Multiplication (extend the human) |
| Agents | Single cognitive twin | Many choreographic agents |
| Substrate | USD cognitive state | USD semantic work state |
| Termination | Human burnout / session lifecycle | Intrinsic cadence / dissipative resolution |

Both built on USD composition. Shared substrate layer extracted later when both products are mature.

---

## License

Apache License 2.0. Patent Pending.

Aspects of this architecture are the subject of pending US patent applications. The Apache 2.0 license includes a patent grant for users of this software.

---

*Built from the inside out. Five rounds of theoretical development. Grounded in physics. The chamber is built. The agents fall.*
