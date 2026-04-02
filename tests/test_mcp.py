"""Crucible tests for MCP module — server and tools."""

from __future__ import annotations

from pxr import Sdf

from src.agent.loop import create_agent
from src.grammar.parser import GrammarRule
from src.mcp.server import ToolRegistry
from src.mcp.tools import get_artifact_content, get_formation_status, inspect_stage
from src.stage.topology import create_stage, register_agent, scaffold_choke_prims


def _make_rule() -> GrammarRule:
    return GrammarRule(name="test", target_paths=["/octavius/artifact/sec/a"])


class TestToolRegistry:
    def test_register_and_list(self):
        reg = ToolRegistry()
        reg.register("test_tool", "A test", {"type": "object"}, lambda: "ok")
        tools = reg.list_tools()
        assert len(tools) == 1
        assert tools[0]["name"] == "test_tool"

    def test_call_tool(self):
        reg = ToolRegistry()
        reg.register("add", "Add numbers", {}, lambda a, b: a + b)
        result = reg.call_tool("add", {"a": 1, "b": 2})
        assert result == 3

    def test_call_unknown_tool_raises(self):
        reg = ToolRegistry()
        try:
            reg.call_tool("nope", {})
            assert False, "Should raise"
        except KeyError:
            pass

    def test_to_json(self):
        reg = ToolRegistry()
        reg.register("t", "desc", {}, lambda: None)
        j = reg.to_json()
        assert "t" in j
        assert "desc" in j


class TestTools:
    def test_inspect_stage(self):
        stage = create_stage()
        scaffold_choke_prims(stage, {"sec": ["a"]})
        result = inspect_stage(stage)
        assert "artifact_paths" in result
        assert result["resolvin_count"] == 0

    def test_get_formation_status(self):
        stage = create_stage()
        paths = scaffold_choke_prims(stage, {"sec": ["a"]})
        layer = register_agent(stage, "a1")
        agent = create_agent("a1", _make_rule(), layer, ["/octavius/artifact/sec/a"])

        status = get_formation_status(
            agents=[agent], tick_count=5, phase_index=0,
            total_resolvins=3, schema_paths=paths, stage=stage,
        )
        assert status["tick"] == 5
        assert status["n_active"] == 1

    def test_get_artifact_content(self):
        stage = create_stage()
        scaffold_choke_prims(stage, {"sec": ["a"]})
        # Author some content
        prim = stage.GetPrimAtPath("/octavius/artifact/sec/a")
        prim.CreateAttribute("content", Sdf.ValueTypeNames.String).Set("test data")

        content = get_artifact_content(stage)
        assert "/octavius/artifact/sec/a" in content
        assert content["/octavius/artifact/sec/a"] == "test data"

    def test_get_artifact_content_empty(self):
        stage = create_stage()
        scaffold_choke_prims(stage, {"sec": ["a"]})
        content = get_artifact_content(stage)
        # No content authored yet
        assert "/octavius/artifact/sec/a" not in content
