"""
Tool Executor Node Module.

Invokes planned tools via the ToolRegistry and collects execution results.
"""

from typing import Any, Dict, List, Optional
from app.agents.state import AgentState
from app.core.logging import logger
from app.tools.registry import ToolRegistry, tool_registry as default_registry


class ToolExecutorNode:
    """Graph node executing selected tool calls."""

    def __init__(self, registry: Optional[ToolRegistry] = None):
        self.registry = registry or default_registry

    def __call__(self, state: AgentState) -> Dict[str, Any]:
        """Execute all planned tool calls in state."""
        tool_calls = state.get("tool_calls", [])
        tool_results: List[Dict[str, Any]] = list(state.get("tool_results", []))
        tools_used: List[str] = list(state.get("tools_used", []))

        logger.info(f"ToolExecutorNode executing {len(tool_calls)} planned tool calls...")

        for call in tool_calls:
            tool_name = call.get("tool", "")
            arguments = call.get("arguments", {})

            result = self.registry.execute_tool(tool_name, arguments)

            # Collect results and tools used
            result_dict = result.model_dump()
            result_dict["tool_name"] = tool_name
            tool_results.append(result_dict)

            if tool_name not in tools_used:
                tools_used.append(tool_name)

        logger.info(f"ToolExecutorNode completed. Total tools executed: {len(tools_used)}")
        return {
            "tool_results": tool_results,
            "tools_used": tools_used,
        }


# Module Singleton
tool_executor_node = ToolExecutorNode()
