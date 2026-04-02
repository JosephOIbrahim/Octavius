# Grammar Module Design — The L-System Engine

**Module:** `src/grammar/`
**Architecture Sections:** §4.1, §4.2, §4.3, §4.4
**Author:** ARCHITECT
**Status:** Design complete

---

## Module Purpose

Parses grammar definitions from USD prims into runtime objects, evaluates axioms to produce branch topologies, generates target skeletons (choke prims), and manages formation transforms via variant set swaps.

---

## Public API

### `src/grammar/parser.py` — Grammar USD Prim → Runtime Object

```python
from pydantic import BaseModel

class GrammarRule(BaseModel):
    name: str
    condition: str           # When this rule fires
    branching: int           # Number of child branches to spawn
    agent_model: str         # "haiku" | "sonnet" | "opus"
    tool_budget: list[str]   # Allowed tools for spawned agents
    scope: str               # USD prim path — readable stage region
    target_paths: list[str]  # Choke prims — where agent MUST author
    output_schema: str       # Required structure of authored state
    max_ticks: int           # CFL-informed maximum lifetime
    resolvin_rate: float     # Resolvin emission per unit of semantic gain
    inhibit_scope: int       # Lateral inhibition radius in parent levels
    read_scope: int          # Composed stage read radius in parent levels
    refractory_ticks: int    # Mandatory rest ticks (default 2)

class Grammar(BaseModel):
    name: str
    axiom: str               # Initial decomposition rule
    growth_mode: str         # "determinate" | "limit_cycle"
    rules: list[GrammarRule]
    target_skeleton: dict[str, list[str]]  # Section → subsections
    parameters: dict[str, str | int | float]
    variant_sets: list[str]  # Formation phase names (ordered)

def parse_grammar_from_stage(stage: "Usd.Stage", grammar_name: str) -> Grammar:
    """Parse a grammar definition from /octavius/grammar/{grammar_name}/ prims."""

def parse_grammar_from_usda(usda_path: str) -> Grammar:
    """Parse a grammar from a standalone .usda file."""
```

### `src/grammar/evaluator.py` — Axiom Evaluation → Branch Topology

```python
class BranchSpec(BaseModel):
    agent_id: str            # Generated unique ID
    rule: GrammarRule        # The rule that spawned this branch
    target_paths: list[str]  # Concrete choke prim paths assigned

def evaluate_axiom(grammar: Grammar) -> list[BranchSpec]:
    """Evaluate the grammar's axiom to produce the initial set of agent branches.
    
    Each rule in the grammar that matches the axiom condition generates
    `rule.branching` number of BranchSpec entries.
    """
```

### `src/grammar/skeleton.py` — Target Skeleton Generation

```python
def generate_skeleton(grammar: Grammar, stage: "Usd.Stage") -> list[str]:
    """Generate the target skeleton under /octavius/artifact/ from the grammar.
    
    Delegates to topology.scaffold_choke_prims with the grammar's
    target_skeleton definition.
    
    Returns list of created choke prim paths.
    """
```

### `src/grammar/transform.py` — Formation Transforms (Variant Set Swaps)

```python
def get_current_phase(grammar: Grammar, phase_index: int) -> str:
    """Return the current formation phase name."""

def advance_phase(grammar: Grammar, phase_index: int) -> int | None:
    """Advance to next formation phase. Returns new index, or None if exhausted."""

def apply_variant_set(stage: "Usd.Stage", grammar: Grammar, phase_name: str) -> None:
    """Apply a variant set swap to active agents for generation transition."""
```

---

## Grammar USDA File Format

### `grammars/patent_application/grammar.usda`

Defines the patent application grammar per §4.2 with axiom, rules, skeleton.

### `grammars/patent_application/skeleton.usda`

Defines the target skeleton structure for patent applications.

---

## Dependencies

- **Imports:** `pxr` (Usd, Sdf), `pydantic`, `src/stage/topology` (scaffold_choke_prims)
- **Imported by:** `src/tick/orchestrator`, `src/agent/loop`
- **Weismann Barrier (§4.1):** This module READS grammar prims. It never writes to `/octavius/grammar/`.

---

## Edge Cases

1. Grammar with 0 rules → empty BranchSpec list (no agents spawn)
2. Rule with branching=0 → rule exists but spawns nothing
3. Missing grammar prim → raise ValueError with clear message
4. Variant set exhausted → advance_phase returns None (determinate growth absorbing state)

---

## Test Strategy

1. Parse well-formed grammar USDA → correct Grammar object
2. Evaluate axiom → correct number of BranchSpec entries
3. Skeleton generation → choke prims created at correct paths
4. Phase advancement → correct sequence, None on exhaustion
5. Weismann barrier → parser reads, never writes
