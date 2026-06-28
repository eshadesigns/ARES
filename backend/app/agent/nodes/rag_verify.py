from app.core.state import AgentState, Citation

def rag_verifier_node(state: AgentState) -> dict:
    """
    Phase 3: RAG Verification Gate
    Queries ChromaDB for literature matching the candidate findings.
    If confidence is low (< 0.6), it forces a replan.
    """
    # Mock behavior: Low confidence (0.4) on first iteration to trigger replan,
    # High confidence (0.9) on second iteration to terminate.
    confidence = 0.4 if state.iteration <= 1 else 0.9
    
    citation = Citation(
        source="NASA PDS Lunar Sample Compendium",
        passage="Apollo 17 mare basalts are characterized by high TiO2 contents, with ilmenite being the dominant oxide phase.",
        similarity=0.85,
        relationship="supporting" if confidence >= 0.6 else "contradicting"
    )
    
    return {
        "confidence_score": confidence,
        "rag_citations": state.rag_citations + [citation]
    }
