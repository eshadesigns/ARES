from app.core.state import AgentState, Citation

def hypothesis_rag_node(state: AgentState) -> dict:
    """
    Hypothesis RAG Gate (between Phase 1 and Phase 2).

    Checks whether the freshly generated hypothesis is grounded in the
    peer-reviewed lunar mineralogy literature BEFORE committing instrument
    resources to test it.

    Behaviour:
    - Embeds the latest hypothesis text and queries ChromaDB.
    - Returns a `hypothesis_rag_score` (0.0–1.0) and the supporting /
      contradicting citations.
    - If the score is below 0.5, the hypothesis is flagged as ungrounded and
      the graph loops back to hypothesis_node so Gemini can revise it,
      injecting the contradicting passages into state so the next call has
      richer context.

    This is a placeholder — real ChromaDB embedding query goes here
    """
    if not state.hypotheses:
        return {}

    latest = state.hypotheses[-1]

    # -----------------------------------------------------------------
    # Placeholder: mock RAG score
    # On iteration 1 score is 0.35 (ungrounded) → forces re-hypothesis
    # On subsequent iterations score is 0.75 (grounded) → proceed
    # -----------------------------------------------------------------
    score = 0.35 if state.iteration <= 1 else 0.75
# These should come from ChromaDB later. 
    relationship = "supporting" if score >= 0.5 else "contradicting"
    citation = Citation(
        source="USGS Spectral Library v7",
        passage=(
            "Ilmenite (FeTiO3) is a primary oxide mineral in high-Ti Apollo 17 "
            "mare basalts. Strong Fe and Ti LIBS signatures are diagnostic."
        ),
        similarity=score,
        relationship=relationship,
    )

    return {
        "hypothesis_rag_score": score,
        "rag_citations": state.rag_citations + [citation],
    }
