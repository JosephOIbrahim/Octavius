"""3-tier Semantic LOD filtering for context window protection.

Architecture ref: §2.3 (The Mean Field).

LOD0 (Full):    Agent's own target paths + immediate neighbors
LOD1 (Schema):  Keys and structure, no values
LOD2 (Summary): Single-line structural summary
"""

from __future__ import annotations

from enum import IntEnum

from pxr import Usd


class LODLevel(IntEnum):
    FULL = 0     # LOD0: Full resolution
    SCHEMA = 1   # LOD1: Schema only — keys, no values
    SUMMARY = 2  # LOD2: Summary — single line


def _path_depth(path: str) -> int:
    """Count the number of components in a prim path."""
    return len([p for p in path.strip("/").split("/") if p])


def _common_prefix_depth(a: str, b: str) -> int:
    """Depth of the longest common prim path prefix."""
    parts_a = a.strip("/").split("/")
    parts_b = b.strip("/").split("/")
    common = 0
    for pa, pb in zip(parts_a, parts_b):
        if pa == pb:
            common += 1
        else:
            break
    return common


def _hop_distance(a: str, b: str) -> int:
    """Compute hop distance between two prim paths in the hierarchy tree.

    Distance = (depth_a - common_depth) + (depth_b - common_depth).
    Sibling prims have distance 2, parent-child distance 1.
    """
    depth_a = _path_depth(a)
    depth_b = _path_depth(b)
    common = _common_prefix_depth(a, b)
    return (depth_a - common) + (depth_b - common)


def compute_lod_assignments(
    agent_target_paths: list[str],
    all_artifact_paths: list[str],
    max_hops: int = 2,
) -> dict[str, LODLevel]:
    """Assign LOD level to each artifact path based on topological distance.

    LOD0: Agent's own target paths + paths within 1 hop
    LOD1: Paths within max_hops
    LOD2: Paths beyond max_hops

    Args:
        agent_target_paths: Paths the agent is targeting.
        all_artifact_paths: All paths in the artifact skeleton.
        max_hops: Distance threshold for LOD1→LOD2 transition.

    Returns:
        Dict mapping each artifact path to its LOD level.
    """
    assignments: dict[str, LODLevel] = {}

    for art_path in all_artifact_paths:
        if art_path in agent_target_paths:
            assignments[art_path] = LODLevel.FULL
            continue

        min_dist = min(
            (_hop_distance(art_path, tp) for tp in agent_target_paths),
            default=999,
        )

        if min_dist <= 1:
            assignments[art_path] = LODLevel.FULL
        elif min_dist <= max_hops:
            assignments[art_path] = LODLevel.SCHEMA
        else:
            assignments[art_path] = LODLevel.SUMMARY

    return assignments


def filter_stage_for_agent(
    stage: Usd.Stage,
    lod_assignments: dict[str, LODLevel],
) -> dict[str, str]:
    """Generate a filtered view of the stage for an agent's context window.

    LOD0: Full serialized prim data (attributes + values)
    LOD1: Attribute names only, no values
    LOD2: Single-line summary

    Returns:
        Dict mapping prim paths to their filtered string representation.
    """
    result: dict[str, str] = {}

    for prim_path, lod in lod_assignments.items():
        prim = stage.GetPrimAtPath(prim_path)
        if not prim.IsValid():
            result[prim_path] = "<not defined>"
            continue

        if lod == LODLevel.FULL:
            lines = [f"Prim: {prim_path}"]
            for attr in prim.GetAttributes():
                val = attr.Get()
                lines.append(f"  {attr.GetName()} = {val}")
            children = list(prim.GetAllChildren())
            if children:
                lines.append(f"  children: {[str(c.GetPath()) for c in children]}")
            result[prim_path] = "\n".join(lines)

        elif lod == LODLevel.SCHEMA:
            attr_names = [attr.GetName() for attr in prim.GetAttributes()]
            n_children = len(list(prim.GetAllChildren()))
            authored = len(list(prim.GetAuthoredAttributes()))
            result[prim_path] = (
                f"Schema: {prim_path} | attrs: {attr_names} | "
                f"{authored} authored | {n_children} children"
            )

        else:  # LODLevel.SUMMARY
            n_children = len(list(Usd.PrimRange(prim))) - 1  # exclude self
            authored = len(list(prim.GetAuthoredAttributes()))
            result[prim_path] = (
                f"Summary: {prim_path} | {n_children} descendant prims, "
                f"{authored} authored attrs"
            )

    return result
