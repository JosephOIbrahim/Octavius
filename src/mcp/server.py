"""MCP server for Octavius — tool registration over stdio.

Architecture ref: §10.

V1 provides a minimal MCP server that exposes Octavius formation tools.
The actual MCP protocol implementation would use mcp-python or similar;
this module defines the tool registry and dispatch interface.
"""

from __future__ import annotations

import json
import logging
from typing import Any

logger = logging.getLogger(__name__)


class ToolRegistry:
    """Registry of MCP tools that can be exposed to a human client."""

    def __init__(self) -> None:
        self._tools: dict[str, dict[str, Any]] = {}
        self._handlers: dict[str, Any] = {}

    def register(
        self,
        name: str,
        description: str,
        parameters: dict[str, Any],
        handler: Any,
    ) -> None:
        """Register a tool with the MCP server.

        Args:
            name: Tool name (e.g., "inspect_stage").
            description: Human-readable description.
            parameters: JSON Schema for tool parameters.
            handler: Callable that implements the tool.
        """
        self._tools[name] = {
            "name": name,
            "description": description,
            "parameters": parameters,
        }
        self._handlers[name] = handler

    def list_tools(self) -> list[dict[str, Any]]:
        """Return list of registered tool definitions."""
        return list(self._tools.values())

    def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        """Dispatch a tool call to its handler.

        Args:
            name: Tool name.
            arguments: Tool arguments.

        Returns:
            Tool result.

        Raises:
            KeyError: If tool name is not registered.
        """
        if name not in self._handlers:
            raise KeyError(f"Unknown tool: {name}")
        return self._handlers[name](**arguments)

    def to_json(self) -> str:
        """Serialize tool definitions to JSON (for MCP protocol)."""
        return json.dumps(self.list_tools(), indent=2)
