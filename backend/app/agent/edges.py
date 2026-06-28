from app.core.state import AgentState

def route_after_rag(state: AgentState) -> str:
    """
    Decides whether to route to replan or terminate (END) based on RAG confidence.
    """
    # Safety Wall 3: If confidence is below 0.6, force a replan
    if state.confidence_score < 0.6:
        return "replan"
    return "accept"

def route_after_replan(state: AgentState) -> str:
    """
    Decides whether to run another iteration or terminate if max iterations reached.
    """
    if state.iteration >= 5 or state.termination_reason:
        return "terminate"
    return "new_hypothesis"
