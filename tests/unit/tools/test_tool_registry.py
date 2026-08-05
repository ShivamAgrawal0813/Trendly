"""
Unit tests for ToolRegistry.
"""

from typing import Any
from app.tools.base import BaseTool, ToolResult
from app.tools.registry import ToolRegistry
from pydantic import BaseModel, Field


class DummyInput(BaseModel):
    query: str = Field(...)


class DummyTool(BaseTool):
    name = "dummy_tool"
    description = "A dummy tool for unit testing"
    input_schema = DummyInput

    def execute(self, tool_input: Any) -> ToolResult:
        return ToolResult(success=True, data={"echo": tool_input.query})


def test_tool_registry_register_and_get():
    """Test registering and retrieving tools."""
    registry = ToolRegistry()
    tool = DummyTool()
    registry.register(tool)

    retrieved = registry.get_tool("dummy_tool")
    assert retrieved is not None
    assert retrieved.name == "dummy_tool"


def test_tool_registry_list_tools():
    """Test listing tools."""
    registry = ToolRegistry()
    registry.register(DummyTool())
    tool_list = registry.list_tools()

    assert len(tool_list) == 1
    assert tool_list[0]["name"] == "dummy_tool"


def test_tool_registry_execute_tool():
    """Test executing tool via registry."""
    registry = ToolRegistry()
    registry.register(DummyTool())

    res = registry.execute_tool("dummy_tool", {"query": "hello"})
    assert res.success is True
    assert res.data["echo"] == "hello"
    assert "execution_time_ms" in res.metadata
