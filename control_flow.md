
<!-- @import "[TOC]" {cmd="toc" depthFrom=1 depthTo=6 orderedList=false} -->
# RASA Agent Control Flow

This document details the control flow of the **RASA (Regolith Adaptive Scientific Agent)** LangGraph state machine. It illustrates the cyclic reasoning loop and where the three safety walls are enforced.

---

## 1. Mermaid Control Flow Diagram

```mermaid
graph TD
    Input[/Scientific Question + Sample ID/]
    Start[Initialize AgentState]
    Memory[(Experimental Memory)]
    Hypothesis[Phase 1 - Hypothesis Gen via Gemini]
    ToolSelect[Phase 2 - Tool Selection via Gemini]
    SafetyWall1[Safety Wall 1 - JSON-only API]
    ToolExec[Phase 2 - Tool Execution]
    SafetyWall2[Safety Wall 2 - Frozen SensorData]
    Analyze[Phase 3 - Data Analysis via Gemini]
    RAGVerify[Phase 3 - RAG Verification via ChromaDB]
    SafetyWall3[Safety Wall 3 - RAG Gate]
    WriteMemory[Write ExperimentRecord to Memory]
    RouteRAG{Confidence above threshold?}
    Replan[Phase 4 - Adaptive Replan via Gemini]
    RouteReplan{Max iterations reached?}
    End[End - Emit Final Report]

    Input --> Start
    Start --> Hypothesis
    Memory -->|Read prior experiments| Hypothesis
    Hypothesis --> ToolSelect
    ToolSelect --> SafetyWall1
    SafetyWall1 --> ToolExec
    ToolExec --> SafetyWall2
    SafetyWall2 --> Analyze
    Analyze --> RAGVerify
    RAGVerify --> SafetyWall3
    SafetyWall3 --> WriteMemory
    WriteMemory -->|Commit frozen ExperimentRecord| Memory
    WriteMemory --> RouteRAG

    RouteRAG -->|Yes - Accept| End
    RouteRAG -->|No - Replan| Replan

    Replan -->|Read contradictions from Memory| RouteReplan
    RouteReplan -->|No - Refine| Hypothesis
    RouteReplan -->|Yes - Terminate| End

    classDef inputClass fill:#064E3B,stroke:#10B981,stroke-width:2px,color:#fff
    classDef startEnd fill:#1F2937,stroke:#10B981,stroke-width:2px,color:#fff
    classDef nodeClass fill:#1F2937,stroke:#3B82F6,stroke-width:2px,color:#fff
    classDef safetyClass fill:#7F1D1D,stroke:#EF4444,stroke-width:2px,color:#fff
    classDef decisionClass fill:#374151,stroke:#F59E0B,stroke-width:2px,color:#fff
    classDef memoryClass fill:#1E3A5F,stroke:#60A5FA,stroke-width:2px,color:#fff

    class Input inputClass
    class Start,End startEnd
    class Hypothesis,ToolSelect,ToolExec,Analyze,RAGVerify,Replan,WriteMemory nodeClass
    class SafetyWall1,SafetyWall2,SafetyWall3 safetyClass
    class RouteRAG,RouteReplan decisionClass
    class Memory memoryClass
```

---

## 2. Description of the Safety Walls

### 🛡️ Safety Wall 1: Parameterized JSON-only API (No Shell)
* **Location**: Between `tool_selector_node` and `tool_executor_node`.
* **Description**: The agent cannot execute raw shell commands, python scripts, or interact directly with instrument drivers. It can only emit a range-validated JSON schema to a predefined FastAPI endpoint.

### 🛡️ Safety Wall 2: Frozen SensorData Immutability
* **Location**: Enforced upon entry to `analysis_node`.
* **Description**: Once sensor results are written to `AgentState.sensor_results`, the keys and nested models are frozen using Pydantic `frozen=True` semantics. The LLM can read the data but can never alter or back-fit it to confirm a hypothesis.

### 🛡️ Safety Wall 3: RAG Verification Gate
* **Location**: Enforced at `rag_verifier_node`.
* **Description**: The agent's candidate findings are embedded and compared against the peer-reviewed lunar mineralogy literature in ChromaDB. If the confidence score is `< 0.6`, the finding is flagged as unverified, and the contradiction is injected into the replanning prompt to force a pivot.
