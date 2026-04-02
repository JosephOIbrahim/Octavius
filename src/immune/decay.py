"""Stigmergic decay — unreferenced prims archived to payload.

Architecture ref: §5.1 (Macrophage Agents).

Prims in /octavius/resolvins/ and /octavius/agents/ unreferenced
for N ticks → archive to Payload.
"""

from __future__ import annotations

from pxr import Usd

from src.stage.topology import FOSSIL_RECORD_PATH, RESOLVINS_PATH


def find_stale_resolvins(
    stage: Usd.Stage,
    current_tick: int,
    max_age_ticks: int = 10,
) -> list[str]:
    """Find resolvin tokens older than max_age_ticks.

    Resolvin prims are expected to have a 'tick' attribute indicating
    when they were authored. Stale resolvins are candidates for decay.

    Args:
        stage: The Octavius stage.
        current_tick: Current tick count.
        max_age_ticks: Maximum age before a resolvin is considered stale.

    Returns:
        List of stale resolvin prim paths.
    """
    stale: list[str] = []
    resolvins_prim = stage.GetPrimAtPath(RESOLVINS_PATH)
    if not resolvins_prim.IsValid():
        return stale

    for child in resolvins_prim.GetAllChildren():
        tick_attr = child.GetAttribute("tick")
        if tick_attr and tick_attr.HasAuthoredValue():
            authored_tick = int(tick_attr.Get())
            if current_tick - authored_tick > max_age_ticks:
                stale.append(str(child.GetPath()))
        else:
            # No tick attribute — consider stale
            stale.append(str(child.GetPath()))

    return stale


def archive_to_fossil_record(
    stage: Usd.Stage,
    prim_path: str,
    archive_id: str,
) -> str:
    """Move a prim's data to the fossil record (payload archive).

    Creates a fossil record entry and marks the original for removal.

    Args:
        stage: The Octavius stage.
        prim_path: Path of the prim to archive.
        archive_id: Unique identifier for the archive entry.

    Returns:
        Path of the created fossil record prim.
    """
    from pxr import Sdf

    fossil_path = f"{FOSSIL_RECORD_PATH}/{archive_id}"
    stage.DefinePrim(fossil_path)
    fossil_prim = stage.GetPrimAtPath(fossil_path)
    if fossil_prim.IsValid():
        fossil_prim.CreateAttribute(
            "source_path", Sdf.ValueTypeNames.String
        ).Set(prim_path)
        fossil_prim.CreateAttribute(
            "archived", Sdf.ValueTypeNames.Bool
        ).Set(True)

    return fossil_path
