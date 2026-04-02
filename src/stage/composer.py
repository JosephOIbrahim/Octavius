"""LIVRPS composition wrapper and stage compose trigger.

Architecture ref: §2.1 (Stage Topology).
USD composes lazily via LIVRPS (Local, Inherits, VariantSets, References,
Payloads, Specializes). This module provides helpers for sublayer management
and triggering recomposition.
"""

from __future__ import annotations

from pxr import Sdf, Usd


def compose_stage(stage: Usd.Stage) -> None:
    """Ensure USD composition is current.

    USD composes lazily via LIVRPS. For in-memory stages with anonymous
    sublayers, composition is already up-to-date — Reload() would destroy
    anonymous layer edits. For file-backed stages, we reload.
    """
    if not stage.GetRootLayer().anonymous:
        stage.Reload()


def add_sublayer(
    stage: Usd.Stage, layer: Sdf.Layer, position: int | None = None
) -> None:
    """Insert a sublayer into the stage's root layer stack.

    Position controls LIVRPS priority (lower index = stronger opinion).
    Intent sublayer should always be index 0 (strongest).

    Args:
        stage: The Octavius USD stage.
        layer: The sublayer to add.
        position: Stack index. None = append (weakest opinion).
    """
    root_layer = stage.GetRootLayer()
    if position is None:
        root_layer.subLayerPaths.append(layer.identifier)
    else:
        sub_paths = list(root_layer.subLayerPaths)
        sub_paths.insert(position, layer.identifier)
        root_layer.subLayerPaths.clear()
        for p in sub_paths:
            root_layer.subLayerPaths.append(p)


def get_sublayer_stack(stage: Usd.Stage) -> list[Sdf.Layer]:
    """Return the current sublayer stack in priority order (strongest first)."""
    root_layer = stage.GetRootLayer()
    layers: list[Sdf.Layer] = []
    for path in root_layer.subLayerPaths:
        layer = Sdf.Layer.Find(path)
        if layer is not None:
            layers.append(layer)
    return layers


def get_composed_prim_paths(
    stage: Usd.Stage, root: str = "/octavius/artifact"
) -> list[str]:
    """Return all composed prim paths under a root path.

    Traverses the composed stage from the given root, returning paths of
    all descendant prims. Used for gradient measurement and LOD mask computation.
    """
    root_prim = stage.GetPrimAtPath(root)
    if not root_prim.IsValid():
        return []
    paths: list[str] = []
    for prim in Usd.PrimRange(root_prim):
        paths.append(str(prim.GetPath()))
    return paths
