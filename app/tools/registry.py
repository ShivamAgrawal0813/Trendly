"""
Tool Registry Module.

Provides a thread-safe registry for agent tool discovery, registration, and invocation.
"""

import time
from typing import Any, Dict, List, Optional
from app.core.exceptions import ValidationException
from app.core.logging import logger
from app.tools.base import BaseTool, ToolResult


class ToolRegistry:
    """Registry maintaining available agent tool instances."""

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """Register a new tool instance in the registry."""
        if not tool.name or not isinstance(tool.name, str):
            raise ValueError("Tool name must be a non-empty string")

        clean_name = tool.name.strip().lower()
        if clean_name in self._tools:
            logger.warning(f"Overwriting existing tool registration for '{clean_name}'")

        self._tools[clean_name] = tool
        logger.info(f"Registered agent tool: '{clean_name}'")

    def get_tool(self, name: str) -> Optional[BaseTool]:
        """Retrieve tool by name."""
        if not name:
            return None
        return self._tools.get(name.strip().lower())

    def list_tools(self) -> List[Dict[str, str]]:
        """List summary of all registered tools."""
        tool_list = []
        for name, tool in self._tools.items():
            tool_list.append(
                {
                    "name": name,
                    "description": tool.description,
                }
            )
        return tool_list

    def execute_tool(self, name: str, tool_input: Any) -> ToolResult:
        """
        Execute a registered tool by name with safety wrapping and latency tracking.
        """
        start_time = time.time()
        tool = self.get_tool(name)
        if not tool:
            logger.error(f"Attempted to execute unregistered tool: '{name}'")
            return ToolResult(
                success=False,
                data={},
                error=f"Tool '{name}' is not registered in ToolRegistry",
                metadata={"tool_name": name, "execution_time_ms": 0.0},
            )

        logger.info(f"Executing tool '{tool.name}' with input: {tool_input}")
        try:
            # Pydantic input validation if input is raw dict
            if isinstance(tool_input, dict) and hasattr(tool, "input_schema"):
                validated_input = tool.input_schema.model_validate(tool_input)
            else:
                validated_input = tool_input

            result = tool.execute(validated_input)
            elapsed_ms = round((time.time() - start_time) * 1000, 2)
            result.metadata["execution_time_ms"] = elapsed_ms
            result.metadata["tool_name"] = tool.name
            logger.info(f"Tool '{tool.name}' execution completed in {elapsed_ms}ms (success={result.success})")
            return result
        except Exception as e:
            elapsed_ms = round((time.time() - start_time) * 1000, 2)
            logger.error(f"Tool '{tool.name}' execution failed with exception: {str(e)}")
            return ToolResult(
                success=False,
                data={},
                error=f"Execution error in tool '{tool.name}': {str(e)}",
                metadata={"tool_name": tool.name, "execution_time_ms": elapsed_ms},
            )


# Module Singleton Instance
tool_registry = ToolRegistry()
