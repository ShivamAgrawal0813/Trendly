"""
LangGraph StateGraph Workflow Construction.

Assembles Planner -> Router -> ToolExecutor -> Responder graph topology.
"""

from langgraph.graph import END, START, StateGraph
from app.agents.planner import planner_node
from app.agents.responder import responder_node
from app.agents.router import route_tools_or_response
from app.agents.state import AgentState
from app.agents.tool_executor import tool_executor_node

# Construct StateGraph
workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("planner", planner_node)
workflow.add_node("tool_executor", tool_executor_node)
workflow.add_node("responder", responder_node)

# Add Edges
workflow.add_edge(START, "planner")
workflow.add_conditional_edges(
    "planner",
    route_tools_or_response,
    {
        "tool_executor": "tool_executor",
        "responder": "responder",
    },
)
workflow.add_edge("tool_executor", "responder")
workflow.add_edge("responder", END)

# Compile Executable Application Graph
agent_app = workflow.compile()
