import json
from google import genai
from app.core.state import AgentState, HypothesisRecord
from app.core.config import settings

# Initialise the Gemini client once at module load
_client = genai.Client(api_key=settings.GEMINI_API_KEY)

_SYSTEM_PROMPT = """You are ARES, an autonomous planetary-science reasoning agent.
Your job is to generate a rigorous, falsifiable scientific hypothesis about a
lunar regolith sample based on the researcher's question and any prior
experimental results already recorded in memory.

Respond ONLY with a valid JSON object matching this exact schema:
{
  "hypothesis": "<one-sentence falsifiable hypothesis>",
  "predicted_composition": {"<mineral_or_element>": <fraction_0_to_1>, ...},
  "confidence": <float between 0.0 and 1.0>,
  "reasoning": "<detailed scientific reasoning citing sample context>"
}

Rules:
- predicted_composition values must sum to <= 1.0
- confidence must reflect genuine epistemic uncertainty; do not exceed 0.65 on iteration 1
- reasoning must reference the scientific question explicitly
- Do NOT wrap the JSON in markdown fences
"""

def hypothesis_node(state: AgentState) -> dict:
    """
    Phase 1: Hypothesis Generation
    Calls Gemini 1.5 Pro to generate a structured, falsifiable hypothesis
    grounded in the researcher's scientific question and prior experiment memory.
    """
    current_iteration = state.iteration + 1

    # Build the user prompt from the scientific question and experiment memory
    memory_summary = ""
    if state.experimental_memory:
        lines = []
        for exp_id, record in state.experimental_memory.items():
            lines.append(
                f"- [{exp_id}] {record.instrument}: {record.raw_results_summary} "
                f"(RAG status: {record.rag_verification_status}, "
                f"confidence: {record.confidence_score:.2f})"
            )
        memory_summary = "Prior experiments:\n" + "\n".join(lines)
    else:
        memory_summary = "No prior experiments recorded — this is the first iteration."

    prior_hypotheses = ""
    if state.hypotheses:
        last = state.hypotheses[-1]
        prior_hypotheses = (
            f"Most recent hypothesis (iteration {last.iteration}): "
            f"{last.hypothesis} (confidence: {last.confidence:.2f})"
        )

    user_prompt = f"""
Scientific question: {state.scientific_question}
Sample ID: {state.sample_id}
Current iteration: {current_iteration}

{memory_summary}

{prior_hypotheses}

Generate the next hypothesis.
""".strip()

    # Call Gemini 1.5 Pro
    response = _client.models.generate_content(
        model="gemini-1.5-pro",
        contents=user_prompt,
        config={"system_instruction": _SYSTEM_PROMPT}
    )

    raw_text = response.text.strip()

    # Parse the JSON response
    try:
        data = json.loads(raw_text)
        record = HypothesisRecord(
            hypothesis=data["hypothesis"],
            predicted_composition=data["predicted_composition"],
            confidence=float(data["confidence"]),
            reasoning=data["reasoning"],
            iteration=current_iteration
        )
    except (json.JSONDecodeError, KeyError) as e:
        # Fallback: create a minimal record with the raw LLM output as reasoning
        record = HypothesisRecord(
            hypothesis="Unable to parse structured hypothesis — see reasoning.",
            predicted_composition={},
            confidence=0.1,
            reasoning=f"LLM parse error: {e}. Raw output: {raw_text}",
            iteration=current_iteration
        )

    return {
        "iteration": current_iteration,
        "hypotheses": state.hypotheses + [record]
    }
