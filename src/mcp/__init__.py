"""MCP module — human interface.

Tool registry and implementations for MCP-based interaction.
"""

from src.mcp.server import ToolRegistry
from src.mcp.tools import get_artifact_content, get_formation_status, inspect_stage

__all__ = [
    "ToolRegistry",
    "get_artifact_content",
    "get_formation_status",
    "inspect_stage",
]
