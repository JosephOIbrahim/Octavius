# Agent Module Design — The Dissipative Structure

**Module:** `src/agent/`
**Architecture Sections:** §3.1–§3.6, D2, D3, D4
**Author:** ARCHITECT

---

## Module Purpose

Implements the agent lifecycle: the closed loop of sense→react→inhibit→emit→resolvin→rest, driven by Rulkov Map cadence dynamics and semantic gain measurement.

---

## Public API

### `src/agent/cadence.py` — Rulkov Map Discrete Excitable Dynamics

```python
class CadenceState(BaseModel):
    v: float       # Fast variable — Semantic Gain (current tick)
    w: float       # Slow variable — Resolvin accumulation
    refractory: int  # Ticks remaining in refractory period

def update_cadence(state: CadenceState, semantic_gain: int, local_gradient: float,
                   resolvin_rate: float) -> CadenceState:
    """Single Rulkov Map tick update."""
```

### `src/agent/satiety.py` — Semantic Gain + Gradient → Agent Status

```python
class AgentStatus(str, Enum):
    ACTIVE = "active"
    FRUSTRATED = "frustrated"     # Contact inhibition
    SATIATED = "satiated"         # Epistemic satiety → concrescence
    REFRACTORY = "refractory"     # Hard API lockout
    CONCRESCENCE = "concrescence" # Terminal state

def classify_agent_status(semantic_gain: int, local_gradient: float,
                          cadence: CadenceState) -> AgentStatus:
    """Classify agent status per §3.4 table."""
```

### `src/agent/refractory.py` — Hard API Lockout Manager

```python
def enter_refractory(cadence: CadenceState, ticks: int) -> CadenceState:
    """Put agent into refractory period (hard API lockout)."""

def is_refractory(cadence: CadenceState) -> bool:
    """Check if agent is in refractory period."""

def tick_refractory(cadence: CadenceState) -> CadenceState:
    """Decrement refractory counter by one tick."""
```

### `src/agent/concrescence.py` — Terminal State Authoring + Lignification

```python
def enter_concrescence(stage: Usd.Stage, agent_id: str, agent_layer: Sdf.Layer) -> None:
    """Transition agent to terminal read-only state (lignification)."""
```

### `src/agent/loop.py` — Core Agent Loop

```python
class AgentState(BaseModel):
    agent_id: str
    rule: GrammarRule
    cadence: CadenceState
    status: AgentStatus
    layer_id: str
    target_paths: list[str]
    tick_count: int

def create_agent(spec: BranchSpec, layer: Sdf.Layer) -> AgentState:
    """Initialize agent state from a BranchSpec."""

def should_invoke(agent: AgentState) -> bool:
    """Whether this agent should be invoked this tick (not refractory, not done)."""
```

---

## Dependencies

- **Imports:** `pydantic`, `pxr`, `src/stage/` (semantic_gain, gradient), `src/grammar/` (GrammarRule)
- **Imported by:** `src/tick/orchestrator`

---

## Test Strategy

1. Cadence: Rulkov map updates correctly with gain/gradient inputs
2. Satiety: Correct status classification for all 4 cases in §3.4
3. Refractory: Enter/exit/tick-down behavior, is_refractory checks
4. Concrescence: Agent marked terminal, sublayer transitions
5. Loop: Agent creation from BranchSpec, should_invoke logic
