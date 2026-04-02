# Stage Module Design — The Thermodynamic Chamber Foundation

**Module:** `src/stage/`
**Architecture Sections:** §2.1, §2.2, §2.3, §2.4, §3.3 (Semantic Gain), D2
**Author:** ARCHITECT
**Status:** Design complete, awaiting gate approval

---

## Module Purpose

Creates and manages the USD stage topology that forms the thermodynamic chamber — the substrate on which all agent coordination emerges via LIVRPS composition.

---

## Public API

### `src/stage/topology.py` — Stage Creation & Choke Prim Scaffolding

```python
from pxr import Usd, Sdf

def create_stage(stage_path: str) -> Usd.Stage:
    """Create a new Octavius USD stage with the full prim hierarchy.
    
    Builds the canonical topology from ARCHITECTURE.md §2.1:
      /octavius/intent/
      /octavius/artifact/
      /octavius/agents/
      /octavius/resolvins/
      /octavius/grammar/
      /octavius/immune/
      /octavius/fossil_record/
    
    Args:
        stage_path: File path for the root layer (.usda).
    
    Returns:
        The initialized Usd.Stage with all root prims defined.
    """

def scaffold_choke_prims(stage: Usd.Stage, skeleton: dict[str, list[str]]) -> list[str]:
    """Create the target skeleton under /octavius/artifact/ from a grammar-defined structure.
    
    The skeleton dict maps section names to lists of subsection names.
    Example: {"prior_art": ["domain_a", "domain_b"], "claims": ["independent", "dependent"]}
    
    Forces topological collision for steric hindrance (§2.2).
    
    Args:
        stage: The Octavius USD stage.
        skeleton: Dict mapping section names to subsection name lists.
    
    Returns:
        List of created choke prim paths (e.g., ["/octavius/artifact/prior_art/domain_a", ...]).
    """

def register_agent(stage: Usd.Stage, agent_id: str) -> Sdf.Layer:
    """Create agent sublayer and prim hierarchy under /octavius/agents/{agent_id}/.
    
    Creates: state/, plasmids/, metadata/ subprims.
    Creates a new sublayer for the agent's authored opinions.
    
    Args:
        stage: The Octavius USD stage.
        agent_id: Unique agent identifier.
    
    Returns:
        The agent's sublayer (Sdf.Layer).
    """

def get_agent_prim_path(agent_id: str) -> str:
    """Return canonical prim path for an agent: /octavius/agents/{agent_id}."""
```

### `src/stage/composer.py` — LIVRPS Composition Wrapper

```python
from pxr import Usd, Sdf

def compose_stage(stage: Usd.Stage) -> None:
    """Trigger USD composition (flatten sublayer opinions via LIVRPS).
    
    After this call, reading any prim on the stage returns the composed
    global section — the resolved view after LIVRPS arbitration.
    
    In practice USD composes lazily, so this ensures composition is current
    by calling stage.Reload() if sublayers have been modified.
    """

def add_sublayer(stage: Usd.Stage, layer: Sdf.Layer, position: int | None = None) -> None:
    """Insert a sublayer into the stage's root layer stack.
    
    Position controls LIVRPS priority (lower index = stronger opinion).
    Intent sublayer should always be index 0 (strongest).
    
    Args:
        stage: The Octavius USD stage.
        layer: The sublayer to add.
        position: Stack index. None = append (weakest opinion).
    """

def get_sublayer_stack(stage: Usd.Stage) -> list[Sdf.Layer]:
    """Return the current sublayer stack in priority order (strongest first)."""

def get_composed_prim_paths(stage: Usd.Stage, root: str = "/octavius/artifact") -> list[str]:
    """Return all composed prim paths under a root path.
    
    Used for gradient measurement and LOD mask computation.
    """
```

### `src/stage/gradient.py` — Unfulfilled Schema Density

```python
def compute_gradient(
    stage: "Usd.Stage",
    schema_paths: list[str],
    artifact_root: str = "/octavius/artifact",
) -> float:
    """Compute the informational gradient: unfulfilled schema density.
    
    gradient = count_unpopulated / total_schema_properties
    
    1.0 = nothing populated (task just started)
    0.0 = fully populated (absorbing state)
    
    This is a Graph Edit Distance on USD schemas — integer counting,
    not floating-point similarity. Deterministic, fast, auditable. (§2.4)
    
    Args:
        stage: The composed Octavius stage.
        schema_paths: List of expected prim paths from the target skeleton.
        artifact_root: Root path of the artifact namespace.
    
    Returns:
        Float in [0.0, 1.0] representing unfulfilled density.
    """

def compute_local_gradient(
    stage: "Usd.Stage",
    schema_paths: list[str],
    agent_target_paths: list[str],
) -> float:
    """Compute gradient scoped to an agent's target paths only.
    
    Same formula as compute_gradient but filtered to the prim paths
    this agent is responsible for.
    """
```

### `src/stage/semantic_gain.py` — UsdResolveInfo-Based Gain Measurement

```python
from pxr import Usd, Sdf

def compute_semantic_gain(
    stage: Usd.Stage,
    agent_layer: Sdf.Layer,
    target_paths: list[str],
) -> int:
    """Measure how many of an agent's authored opinions survived LIVRPS composition.
    
    Uses UsdResolveInfo (D2) — does NOT build a graph differ.
    
    For each target path, checks if the winning layer in the resolve stack
    is the agent's sublayer. Gain = count of paths where agent won.
    
    Args:
        stage: The composed Octavius stage.
        agent_layer: The agent's sublayer.
        target_paths: Choke prim paths the agent authored to.
    
    Returns:
        Integer count of prims where agent's opinion won composition.
    """

def compute_gain_ratio(
    stage: Usd.Stage,
    agent_layer: Sdf.Layer,
    target_paths: list[str],
) -> float:
    """Semantic gain as a ratio: gain / len(target_paths).
    
    Returns 0.0 if target_paths is empty.
    """
```

### `src/stage/lod_mask.py` — 3-Tier Semantic LOD Filtering

```python
from enum import IntEnum

class LODLevel(IntEnum):
    FULL = 0       # LOD0: Full resolution — own sublayer + immediate neighbors
    SCHEMA = 1     # LOD1: Schema only — keys and structure, no values
    SUMMARY = 2    # LOD2: Summary — single-line structural summary

def compute_lod_assignments(
    agent_target_paths: list[str],
    all_artifact_paths: list[str],
    max_hops: int = 2,
) -> dict[str, LODLevel]:
    """Assign LOD level to each artifact path based on topological distance from agent.
    
    LOD0: Agent's own target paths + immediate neighbors (1 hop in skeleton tree)
    LOD1: Paths 2 hops away
    LOD2: Paths beyond 2 hops
    
    Distance is computed on the prim path hierarchy (parent/child relationships).
    
    Args:
        agent_target_paths: Paths the agent is targeting.
        all_artifact_paths: All paths in the artifact skeleton.
        max_hops: Distance threshold for LOD1→LOD2 transition.
    
    Returns:
        Dict mapping each artifact path to its LOD level.
    """

def filter_stage_for_agent(
    stage: "Usd.Stage",
    lod_assignments: dict[str, LODLevel],
) -> dict[str, str]:
    """Generate a filtered view of the stage for an agent's context window.
    
    LOD0 paths: Full serialized prim data (attributes + values)
    LOD1 paths: Attribute names only, no values. "N authored prims" count.
    LOD2 paths: Single-line summary. "3 agents active, 47 prims authored."
    
    Returns:
        Dict mapping prim paths to their filtered string representation.
    """
```

### `src/stage/temperature.py` — Substrate Temperature

```python
from pxr import Usd

def compute_temperature(stage: Usd.Stage, prim_path: str) -> int:
    """Compute substrate temperature at a prim path.
    
    Temperature = UsdResolveInfo stack depth = number of competing
    opinions at this path across all sublayers.
    
    High temperature = many agents competing (dense LIVRPS conflicts).
    Low temperature = uncontested territory.
    
    Args:
        stage: The composed Octavius stage.
        prim_path: Path to measure temperature at.
    
    Returns:
        Integer count of sublayers with opinions at this path.
    """

def compute_temperature_map(
    stage: Usd.Stage,
    prim_paths: list[str],
) -> dict[str, int]:
    """Compute temperature for multiple paths. Returns {path: temperature}."""
```

---

## Internal Structure

### Data Flow

```
User Intent → topology.create_stage() → composer.add_sublayer(intent)
Grammar      → topology.scaffold_choke_prims() → artifact skeleton exists
Agent spawn  → topology.register_agent() → agent sublayer exists
Per tick:
  composer.compose_stage() → global section updated
  gradient.compute_gradient() → overall task progress
  gradient.compute_local_gradient() → per-agent task progress
  semantic_gain.compute_semantic_gain() → did agent's writes survive?
  temperature.compute_temperature_map() → where is competition hot?
  lod_mask.compute_lod_assignments() → what does agent see?
  lod_mask.filter_stage_for_agent() → filtered context for LLM prompt
```

### Dependencies

- **Imports:** `pxr` (Usd, Sdf, UsdGeom) — USD Python bindings
- **Imported by:** `src/agent/` (cadence, satiety), `src/tick/` (orchestrator, invoker), `src/grammar/` (skeleton)
- **No circular dependencies.** Stage is the foundation layer.

### USD Prim Paths Touched

- `/octavius/` — root
- `/octavius/intent/` — task, schema, success_criteria, is_limit_cycle
- `/octavius/artifact/**` — choke prims (grammar-defined)
- `/octavius/agents/{agent_id}/` — state/, plasmids/, metadata/
- `/octavius/resolvins/` — shared resolvin namespace
- `/octavius/grammar/` — read-only grammar storage
- `/octavius/immune/` — macrophage_log/, lymph_node/, tolerance_tags/
- `/octavius/fossil_record/` — lignified branch payloads

---

## Edge Cases

1. **Empty skeleton:** `scaffold_choke_prims({})` → no choke prims, gradient = 0.0 immediately (degenerate case, should warn)
2. **Agent sublayer not in stack:** `compute_semantic_gain` with unregistered layer → gain = 0
3. **No authored attributes:** Temperature = 0 for paths with only prim definitions, no attribute opinions
4. **Concurrent sublayer modification:** USD authoring is single-threaded (D1). Composer assumes this invariant.
5. **Stage file on disk vs in-memory:** `create_stage` writes to disk. For tests, use `Usd.Stage.CreateInMemory()`.

---

## Test Strategy (for Crucible)

1. **topology:** Create stage, verify all root prims exist. Scaffold choke prims, verify paths. Register multiple agents, verify sublayers.
2. **composer:** Add sublayers at specific positions, verify stack order. Compose after sublayer edits, verify resolution.
3. **gradient:** Full skeleton unpopulated → 1.0. Fully populated → 0.0. Partial → correct ratio. Local gradient filters correctly.
4. **semantic_gain:** Agent wins composition → gain > 0. Agent shadowed → gain = 0. Uses UsdResolveInfo, not diffing.
5. **lod_mask:** Correct LOD assignment by distance. Filter output matches expected detail level.
6. **temperature:** Single opinion → 1. Multiple competing opinions → correct count. No opinions → 0.
