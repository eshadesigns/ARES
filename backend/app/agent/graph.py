from langgraph.graph import StateGraph, END
from app.core.state import AgentState
from app.agent.edges import (
    route_after_hypothesis_rag,
    route_after_data_analysis_rag,
    route_after_replan,
)

# Import nodes
from app.agent.nodes.hypothesis import hypothesis_node
from app.agent.nodes.hypothesis_rag import hypothesis_rag_node
from app.agent.nodes.tool_select import tool_selector_node
from app.agent.nodes.tool_exec import tool_executor_node
from app.agent.nodes.analyze import analysis_node
from app.agent.nodes.rag_verify import rag_verifier_node
from app.agent.nodes.replan import replan_node

# Initialize graph with our AgentState Pydantic schema
workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("hypothesis",     hypothesis_node)
workflow.add_node("hypothesis_rag", hypothesis_rag_node)   # NEW: Hypothesis RAG Gate
workflow.add_node("tool_select",    tool_selector_node)
workflow.add_node("tool_exec",      tool_executor_node)
workflow.add_node("analyze",        analysis_node)
workflow.add_node("rag_verify",     rag_verifier_node)
workflow.add_node("replan",         replan_node)

# Set entry point
workflow.set_entry_point("hypothesis")

# Phase 1 → Hypothesis RAG Gate
workflow.add_edge("hypothesis", "hypothesis_rag")

# Hypothesis RAG Gate: grounded → proceed to tool selection
#                      ungrounded → loop back to hypothesis gen
workflow.add_conditional_edges(
    "hypothesis_rag",
    route_after_hypothesis_rag,
    {
        "proceed":    "tool_select",
        "regenerate": "hypothesis",
    }
)

# Phase 2 → Phase 3
workflow.add_edge("tool_select", "tool_exec")
workflow.add_edge("tool_exec",   "analyze")
workflow.add_edge("analyze",     "rag_verify")

# Phase 3 RAG Gate (Safety Wall 3): accept → END, low confidence → replan
workflow.add_conditional_edges(
    "rag_verify",
    route_after_data_analysis_rag,
    {
        "replan": "replan",
        "accept": END,
    }
)

# Phase 4 Replan: new hypothesis or terminate
workflow.add_conditional_edges(
    "replan",
    route_after_replan,
    {
        "new_hypothesis": "hypothesis",
        "terminate":      END,
    }
)

# Compile graph
app_graph = workflow.compile()
