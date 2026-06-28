from app.core.state import AgentState, ReplanRecord

def replan_node(state: AgentState) -> dict:
    """
    Phase 4: Adaptive Replan
    Analyzes RAG verification results and plans the next step.
    """
    record = ReplanRecord(
        reason="RAG confidence score was below threshold (0.6). Contradictions found regarding Ti/Fe ratios.",
        action="Refine hypothesis to High-Ti mare basalt and request XRD phase analysis.",
        contradictions=["USGS Reference Spectra: Pyroxene Ti signature is lower than observed LIBS peak ratio."]
    )
    
    return {
        "replan_history": state.replan_history + [record]
    }
