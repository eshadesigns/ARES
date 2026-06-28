from app.core.state import AgentState, HypothesisRecord

def hypothesis_node(state: AgentState) -> dict:
    """
    Phase 1: Hypothesis Gen
    LLM generates a structured hypothesis JSON with predicted mineral composition.
    """
    # Increment iteration and add a placeholder hypothesis for initial testing
    current_iteration = state.iteration + 1
    
    # Placeholder record
    record = HypothesisRecord(
        hypothesis="Sample is likely a Fe-Ti rich mare basalt based on preliminary visual dark glass cues.",
        predicted_composition={"Fe": 0.15, "Ti": 0.05},
        confidence=0.5,
        reasoning="Initial visual inspection indicates high abundance of dark regolith material.",
        iteration=current_iteration
    )
    
    return {
        "iteration": current_iteration,
        "hypotheses": state.hypotheses + [record]
    }
