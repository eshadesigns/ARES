from langgraph.graph import StateGraph, END
from app.core.state import AgentState
from app.agent.edges import route_after_rag, route_after_replan

# Import nodes
from app.agent.nodes.hypothesis import hypothesis_node
from app.agent.nodes.tool_select import tool_selector_node
from app.agent.nodes.tool_exec import tool_executor_node
from app.agent.nodes.analyze import analysis_node
from app.agent.nodes.rag_verify import rag_verifier_node
from app.agent.nodes.replan import replan_node

# Initialize graph with our AgentState Pydantic schema
workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("hypothesis", hypothesis_node)
workflow.add_node("tool_select", tool_selector_node)
workflow.add_node("tool_exec", tool_executor_node)
workflow.add_node("analyze", analysis_node)
workflow.add_node("rag_verify", rag_verifier_node)
workflow.add_node("replan", replan_node)

# Set entry point
workflow.set_entry_point("hypothesis")

# Add edges
workflow.add_edge("hypothesis", "tool_select")
workflow.add_edge("tool_select", "tool_exec")
workflow.add_edge("tool_exec", "analyze")
workflow.add_edge("analyze", "rag_verify")

# Conditional edges (Safety Wall 3 and Replan loop)
workflow.add_conditional_edges(
    "rag_verify",
    route_after_rag,
    {
        "replan": "replan",
        "accept": END
    }
)

workflow.add_conditional_edges(
    "replan",
    route_after_replan,
    {
        "new_hypothesis": "hypothesis",
        "terminate": END
    }
)

# Compile graph
app_graph = workflow.compile()
