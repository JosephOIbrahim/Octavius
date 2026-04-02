"""Immune module — innate immunity (V1).

Macrophage sweep, stigmergic decay, and CD47 tolerance tags.
Zero API calls — all fast Python heuristics.
"""

from src.immune.decay import archive_to_fossil_record, find_stale_resolvins
from src.immune.macrophage import MacrophageReport, record_write, reset_history, sweep
from src.immune.tolerance import find_expired_tags, is_protected, tag_prim

__all__ = [
    "MacrophageReport",
    "archive_to_fossil_record",
    "find_expired_tags",
    "find_stale_resolvins",
    "is_protected",
    "record_write",
    "reset_history",
    "sweep",
    "tag_prim",
]
