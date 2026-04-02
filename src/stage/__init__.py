"""Stage module — the thermodynamic chamber foundation.

Provides stage creation, LIVRPS composition, gradient measurement,
semantic gain, LOD filtering, and substrate temperature.
"""

from src.stage.composer import (
    add_sublayer,
    compose_stage,
    get_composed_prim_paths,
    get_sublayer_stack,
)
from src.stage.gradient import compute_gradient, compute_local_gradient
from src.stage.lod_mask import LODLevel, compute_lod_assignments, filter_stage_for_agent
from src.stage.semantic_gain import compute_gain_ratio, compute_semantic_gain
from src.stage.temperature import compute_temperature, compute_temperature_map
from src.stage.topology import (
    AGENTS_PATH,
    ARTIFACT_PATH,
    FOSSIL_RECORD_PATH,
    GRAMMAR_PATH,
    IMMUNE_PATH,
    INTENT_PATH,
    RESOLVINS_PATH,
    ROOT_PATH,
    create_stage,
    get_agent_prim_path,
    register_agent,
    scaffold_choke_prims,
)

__all__ = [
    "AGENTS_PATH",
    "ARTIFACT_PATH",
    "FOSSIL_RECORD_PATH",
    "GRAMMAR_PATH",
    "IMMUNE_PATH",
    "INTENT_PATH",
    "LODLevel",
    "RESOLVINS_PATH",
    "ROOT_PATH",
    "add_sublayer",
    "compose_stage",
    "compute_gain_ratio",
    "compute_gradient",
    "compute_lod_assignments",
    "compute_local_gradient",
    "compute_semantic_gain",
    "compute_temperature",
    "compute_temperature_map",
    "create_stage",
    "filter_stage_for_agent",
    "get_agent_prim_path",
    "get_composed_prim_paths",
    "get_sublayer_stack",
    "register_agent",
    "scaffold_choke_prims",
]
