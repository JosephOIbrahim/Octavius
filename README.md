# Octavius

**Patent Pending** | Apache 2.0 | [Architecture](ARCHITECTURE.md)

A choreographic agent substrate where autonomous agents coordinate through compositional awareness on a shared USD stage. Agents don't message each other --- they read and write to a shared environment. Coordination emerges from the physics of the substrate, not from orchestration logic.

```
v0.8.0 --- All 8 phases built. First formation runs end-to-end.
138 tests passing. Physics verified.
```

---

## What Makes This Different

Every multi-agent framework coordinates agents through message passing. Octavius coordinates agents through **stigmergy** --- agents modify a shared substrate, and other agents react to the modified environment. Like termites building arches, like neurons in a bioelectric field, like dancers in a Busby Berkeley choreography.

The substrate is **USD (Universal Scene Description)** --- a hierarchical, composable, deterministically-resolved state system. Its composition engine (LIVRPS) is a mathematical sheaf --- a categorical gluing functor that computes the unique global truth from local agent contributions.

Agents are **dissipative structures** --- they emerge to resolve an informational gradient (user intent) and naturally perish when the gradient is flat. No timeouts. No kill signals. Intrinsic completion through cadence.

---

## System Architecture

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

## Agent Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Emergence: Grammar evaluates axiom
    Emergence --> Active: Agent spawned with sublayer
    
    Active --> Active: Semantic Gain > 0, Gradient > 0
    Active --> Frustrated: Gain = 0, Gradient > 0 (shadowed by LIVRPS)
    Active --> Satiated: Gain = 0, Gradient = 0 (territory complete)
    
    Frustrated --> Refractory: D4 --- sleep, don't migrate (V1)
    Refractory --> Active: Wake after N ticks, fresh composed read
    
    Satiated --> Concrescence: Terminal state authoring
    Concrescence --> [*]: Lignification (read-only USD state)
    
    note right of Frustrated
        Steric Hindrance:
        LIVRPS rejected this
        agent's contribution.
        Task isn't done ---
        agent adapts.
    end note
    
    note right of Concrescence
        Objective Immortality:
        Agent's authored state
        persists as composed
        USD data forever.
    end note
```

---

## Tick Cycle (Phase-Locked Heartbeat)

```mermaid
flowchart LR
    C[1. COMPOSE<br/>LIVRPS] --> M[2. MEASURE<br/>Gradient + Gain]
    M --> D[3. DISTRIBUTE<br/>LOD-Filtered Prompts]
    D --> I[4. INVOKE<br/>Parallel LLM Calls]
    I --> CO[5. COLLECT<br/>7s Hard Timeout]
    CO --> A[6. AUTHOR<br/>Single-Thread USD]
    A --> E[7. EVALUATE<br/>Rulkov Map Cadence]
    E --> IM[8. IMMUNE<br/>Macrophage Sweep]
    IM --> Q[9. QUORUM<br/>Resolvin Check]
    Q --> AD[10. ADVANCE<br/>Tick t+1]
    AD --> C
    
    style C fill:#e3f2fd
    style I fill:#fff8e1
    style A fill:#fce4ec
    style IM fill:#e8f5e9
    style Q fill:#f3e5f5
```

---

## Grammar System (L-System Engine)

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

## Module Architecture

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
    
    subgraph "Phase 7-8: Interface"
        MCP["mcp/<br/>server, tools"]
        Scripts["scripts/<br/>health_check,<br/>first_formation"]
    end
    
    Stage --> GrammarMod
    Stage --> Agent
    GrammarMod --> Agent
    Stage --> Tick
    Agent --> Tick
    GrammarMod --> Tick
    ImmuneMod --> Tick
    Resolvin --> Tick
    Tick --> MCP
    Tick --> Scripts
    
    style Stage fill:#e3f2fd
    style Tick fill:#fff8e1
    style Agent fill:#fce4ec
```

---

## First Formation Results

The patent application grammar runs end-to-end with placeholder LLM responses:

```
6 agents spawn       (2 researchers, 2 claims drafters, 2 spec writers)
3 agents shadowed    (LIVRPS steric hindrance --- weaker opinions rejected)
3 agents active      (winners author to 8 choke prims)
3 phases traversed   (research -> synthesis -> review via quorum sensing)
70 resolvins emitted (accumulating toward absorbing state)
Gradient: 1.0 -> 0.083  (near-complete artifact population)
Macrophage: catches re-entrant limit cycles (expected with placeholder LLM)
```

---

## Core Concepts

| Concept | What It Means |
|---|---|
| Thermodynamic Chamber | The architect designs conditions, not agents |
| Stigmergic Coordination | Agents coordinate through shared substrate, not messages |
| Dissipative Agents | Agents exist to resolve gradients, perish when done |
| Intrinsic Cadence | Completion is a structural property, not an external signal |
| Compositional Sheaf | USD LIVRPS as algebraic topology --- math IS the implementation |
| Choke Prims | Shared target paths where agents must compete |
| Steric Hindrance | LIVRPS shadowing redundant contributions at shared paths |
| Semantic Gain | Real work = structural diff surviving composition, not token count |
| Resolvin Quorum | Exhaust tokens accumulate toward formation phase transitions |

---

## Quickstart

```bash
# Prerequisites: Python 3.12, USD 26.03 (via usd-core)

# Clone and setup
git clone https://github.com/JosephOIbrahim/Octavius.git
cd Octavius
python -m venv .venv
.venv/Scripts/activate  # or source .venv/bin/activate on Linux/Mac
pip install -e ".[dev]"

# Verify
python scripts/health_check.py

# Run first formation (placeholder LLM)
python scripts/first_formation.py

# Run tests
pytest tests/ -v
```

---

## Engineering Constraints

| Constraint | Source | Default |
|---|---|---|
| CFL Condition | Rulkov Map dynamics | 1000 tokens/agent/tick |
| Weismann Barrier | Muller's Ratchet prevention | /grammar/ is read-only |
| Platform Capacity | Grand Central model | 10 concurrent agents (V1) |
| Refractory Period | Hypersynchrony prevention | 2 ticks hard lockout |
| API Timeout | Tick synchronization | 7 seconds per agent |
| Semantic LOD | Context window protection | 3 tiers (Full/Schema/Summary) |
| Phase Lock | Sheaf integrity | No state changes outside tick cycle |
| USD Authoring | Segfault prevention | Single-threaded (D1) |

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
