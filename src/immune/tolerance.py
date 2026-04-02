"""CD47 tolerance tags — "do not eat me" markers.

Architecture ref: §5.2 (Tolerance Tags).

Any agent can tag a sibling's output with a CD47 tolerance marker.
Shields tagged prim from macrophage cleanup for N ticks.
No LLM required — tags are standard USD metadata.
"""

from __future__ import annotations

from pxr import Sdf, Usd

from src.stage.topology import IMMUNE_PATH

TOLERANCE_ROOT = f"{IMMUNE_PATH}/tolerance_tags"


def tag_prim(
    stage: Usd.Stage,
    prim_path: str,
    tagged_by: str,
    ttl_ticks: int = 5,
    current_tick: int = 0,
) -> str:
    """Apply a CD47 tolerance tag to a prim path.

    Args:
        stage: The Octavius stage.
        prim_path: The prim to protect from macrophage cleanup.
        tagged_by: Agent ID that applied the tag.
        ttl_ticks: How many ticks the tag persists.
        current_tick: Current tick count.

    Returns:
        Path of the tolerance tag prim.
    """
    # Use sanitized prim path as tag name
    tag_name = prim_path.strip("/").replace("/", "_")
    tag_path = f"{TOLERANCE_ROOT}/{tag_name}"

    stage.DefinePrim(tag_path)
    tag_prim_obj = stage.GetPrimAtPath(tag_path)
    if tag_prim_obj.IsValid():
        tag_prim_obj.CreateAttribute(
            "protected_path", Sdf.ValueTypeNames.String
        ).Set(prim_path)
        tag_prim_obj.CreateAttribute(
            "tagged_by", Sdf.ValueTypeNames.String
        ).Set(tagged_by)
        tag_prim_obj.CreateAttribute(
            "expires_tick", Sdf.ValueTypeNames.Int
        ).Set(current_tick + ttl_ticks)

    return tag_path


def is_protected(stage: Usd.Stage, prim_path: str, current_tick: int = 0) -> bool:
    """Check if a prim path has an active tolerance tag.

    Args:
        stage: The Octavius stage.
        prim_path: Path to check.
        current_tick: Current tick count.

    Returns:
        True if the prim has an unexpired tolerance tag.
    """
    tag_name = prim_path.strip("/").replace("/", "_")
    tag_path = f"{TOLERANCE_ROOT}/{tag_name}"

    tag_prim_obj = stage.GetPrimAtPath(tag_path)
    if not tag_prim_obj.IsValid():
        return False

    expires_attr = tag_prim_obj.GetAttribute("expires_tick")
    if expires_attr and expires_attr.HasAuthoredValue():
        expires = int(expires_attr.Get())
        return current_tick < expires

    return False


def find_expired_tags(stage: Usd.Stage, current_tick: int) -> list[str]:
    """Find all expired tolerance tags.

    Returns:
        List of tag prim paths that have expired.
    """
    expired: list[str] = []
    root = stage.GetPrimAtPath(TOLERANCE_ROOT)
    if not root.IsValid():
        return expired

    for child in root.GetAllChildren():
        expires_attr = child.GetAttribute("expires_tick")
        if expires_attr and expires_attr.HasAuthoredValue():
            if current_tick >= int(expires_attr.Get()):
                expired.append(str(child.GetPath()))

    return expired
