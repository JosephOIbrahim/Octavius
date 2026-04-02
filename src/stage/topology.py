"""Stage topology: creation, prim hierarchy, choke prim scaffolding, agent registration.

Architecture refs: §2.1 (Stage Topology), §2.2 (Choke Prims).
"""

from __future__ import annotations

from pxr import Sdf, Usd

# Canonical root prim paths per ARCHITECTURE.md §2.1
ROOT_PATH = "/octavius"
INTENT_PATH = f"{ROOT_PATH}/intent"
ARTIFACT_PATH = f"{ROOT_PATH}/artifact"
AGENTS_PATH = f"{ROOT_PATH}/agents"
RESOLVINS_PATH = f"{ROOT_PATH}/resolvins"
GRAMMAR_PATH = f"{ROOT_PATH}/grammar"
IMMUNE_PATH = f"{ROOT_PATH}/immune"
FOSSIL_RECORD_PATH = f"{ROOT_PATH}/fossil_record"

# Intent sub-prims
INTENT_SUBPRIMS = ["task", "schema", "success_criteria", "is_limit_cycle"]

# Immune sub-prims
IMMUNE_SUBPRIMS = ["macrophage_log", "lymph_node", "tolerance_tags"]

# Agent sub-prims
AGENT_SUBPRIMS = ["state", "plasmids", "metadata"]

# All top-level namespace paths
_ROOT_PRIMS = [
    INTENT_PATH,
    ARTIFACT_PATH,
    AGENTS_PATH,
    RESOLVINS_PATH,
    GRAMMAR_PATH,
    IMMUNE_PATH,
    FOSSIL_RECORD_PATH,
]


def create_stage(stage_path: str | None = None) -> Usd.Stage:
    """Create a new Octavius USD stage with the full prim hierarchy.

    Builds the canonical topology from ARCHITECTURE.md §2.1:
      /octavius/intent/    (task, schema, success_criteria, is_limit_cycle)
      /octavius/artifact/
      /octavius/agents/
      /octavius/resolvins/
      /octavius/grammar/
      /octavius/immune/    (macrophage_log, lymph_node, tolerance_tags)
      /octavius/fossil_record/

    Args:
        stage_path: File path for the root layer (.usda). None for in-memory stage.

    Returns:
        The initialized Usd.Stage with all root prims defined.
    """
    if stage_path is not None:
        stage = Usd.Stage.CreateNew(stage_path)
    else:
        stage = Usd.Stage.CreateInMemory()

    # Define root
    stage.DefinePrim(ROOT_PATH)

    # Define top-level namespaces
    for path in _ROOT_PRIMS:
        stage.DefinePrim(path)

    # Define intent sub-prims
    for sub in INTENT_SUBPRIMS:
        stage.DefinePrim(f"{INTENT_PATH}/{sub}")

    # Define immune sub-prims
    for sub in IMMUNE_SUBPRIMS:
        stage.DefinePrim(f"{IMMUNE_PATH}/{sub}")

    return stage


def scaffold_choke_prims(
    stage: Usd.Stage, skeleton: dict[str, list[str]]
) -> list[str]:
    """Create the target skeleton under /octavius/artifact/ from a grammar-defined structure.

    Forces topological collision for steric hindrance (§2.2).

    Args:
        stage: The Octavius USD stage.
        skeleton: Dict mapping section names to subsection name lists.
            Example: {"prior_art": ["domain_a", "domain_b"]}

    Returns:
        List of created choke prim paths.
    """
    paths: list[str] = []
    for section, subsections in skeleton.items():
        section_path = f"{ARTIFACT_PATH}/{section}"
        stage.DefinePrim(section_path)
        paths.append(section_path)
        for sub in subsections:
            sub_path = f"{section_path}/{sub}"
            stage.DefinePrim(sub_path)
            paths.append(sub_path)
    return paths


def register_agent(stage: Usd.Stage, agent_id: str) -> Sdf.Layer:
    """Create agent prim hierarchy and a new sublayer for the agent's opinions.

    Creates /octavius/agents/{agent_id}/ with state/, plasmids/, metadata/ sub-prims.
    Creates a new anonymous sublayer for the agent to author opinions into.

    Args:
        stage: The Octavius USD stage.
        agent_id: Unique agent identifier.

    Returns:
        The agent's sublayer (Sdf.Layer).
    """
    agent_root = get_agent_prim_path(agent_id)
    stage.DefinePrim(agent_root)
    for sub in AGENT_SUBPRIMS:
        stage.DefinePrim(f"{agent_root}/{sub}")

    # Create anonymous sublayer for agent opinions
    agent_layer = Sdf.Layer.CreateAnonymous(f"{agent_id}")

    # Insert as weakest opinion (append to sublayer stack)
    root_layer = stage.GetRootLayer()
    root_layer.subLayerPaths.append(agent_layer.identifier)

    return agent_layer


def get_agent_prim_path(agent_id: str) -> str:
    """Return canonical prim path for an agent: /octavius/agents/{agent_id}."""
    return f"{AGENTS_PATH}/{agent_id}"
