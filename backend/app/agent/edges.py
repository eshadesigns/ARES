from app.core.state import AgentState

# Thresholds
_HYPOTHESIS_RAG_THRESHOLD = 0.5   # Below this: hypothesis is ungrounded → regenerate
_ANALYSIS_RAG_THRESHOLD   = 0.6   # Below this: finding unverified → replan
_MAX_ITERATIONS            = 5

def route_after_hypothesis_rag(state: AgentState) -> str:
    """
    Gate between Phase 1 (Hypothesis Gen) and Phase 2 (Tool Selection).

    If the hypothesis is not sufficiently grounded in literature
    (score < 0.5), loop back to hypothesis_node so Gemini can revise
    it using the contradicting citations now stored in rag_citations.

    A hard cap of MAX_ITERATIONS prevents infinite loops.
    """
    if state.iteration >= _MAX_ITERATIONS:
        return "proceed"   # Force forward even if ungrounded — will terminate later
    if state.hypothesis_rag_score < _HYPOTHESIS_RAG_THRESHOLD:
        return "regenerate"
    return "proceed"

def route_after_data_analysis_rag(state: AgentState) -> str:
    """
    Gate after Phase 3 (RAG Verification).

    Safety Wall 3: if the analysis-level confidence is below 0.6,
    force a full replan with contradictions injected into the prompt.
    """
    if state.confidence_score < _ANALYSIS_RAG_THRESHOLD:
        return "replan"
    return "accept"

def route_after_replan(state: AgentState) -> str:
    """
    Decides whether to run another hypothesis cycle or terminate.
    """
    if state.iteration >= _MAX_ITERATIONS or state.termination_reason:
        return "terminate"
    return "new_hypothesis"
