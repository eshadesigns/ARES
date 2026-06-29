from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Tuple

class HypothesisRecord(BaseModel):
    hypothesis: str
    predicted_composition: Dict[str, float]  # e.g. {"ilmenite": 0.72}
    confidence: float
    reasoning: str
    iteration: int

class ToolCallRecord(BaseModel):
    tool: str
    params: Dict[str, Any]
    target: Optional[str] = None

class SensorData(BaseModel):
    # This model is frozen to prevent post-hoc modifications (Safety Wall 2)
    model_config = {"frozen": True}
    
    instrument: str
    raw_data: Dict[str, Any]
    processed_peaks: Optional[List[Dict[str, Any]]] = None

class Citation(BaseModel):
    source: str
    passage: str
    similarity: float
    relationship: str  # supporting, contradicting, neutral

class ReplanRecord(BaseModel):
    reason: str
    action: str
    contradictions: List[str]

class ExperimentRecord(BaseModel):
    # Enforce immutability (Safety Wall)
    model_config = {"frozen": True}

    experiment_id: str
    iteration: int
    instrument: str
    parameters: Tuple[Tuple[str, Any], ...]  # Immutable tuple of key-value pairs
    raw_results_summary: str
    scientific_interpretation: str
    rag_verification_status: str  # e.g. "verified", "contradicted", "unverified"
    confidence_score: float
    citations: Tuple[str, ...] = Field(default_factory=tuple)


class AgentState(BaseModel):
    sample_id: str
    scientific_question: str = ""          # The driving scientific question for this experiment
    iteration: int = 0
    hypotheses: List[HypothesisRecord] = Field(default_factory=list)
    tool_calls: List[ToolCallRecord] = Field(default_factory=list)
    sensor_results: Dict[str, SensorData] = Field(default_factory=dict)
    rag_citations: List[Citation] = Field(default_factory=list)
    confidence_score: float = 0.0
    hypothesis_rag_score: float = 0.0      # RAG gate score for the current hypothesis
    replan_history: List[ReplanRecord] = Field(default_factory=list)
    experimental_memory: Dict[str, ExperimentRecord] = Field(default_factory=dict)
    termination_reason: Optional[str] = None

