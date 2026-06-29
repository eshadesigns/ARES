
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
    HypRAGGate[Hypothesis RAG Gate - ChromaDB]
    RouteHypRAG{Hypothesis grounded?}
    ToolSelect[Phase 2 - Tool Selection via Gemini]
    SafetyWall1[Safety Wall 1 - JSON-only API]

    subgraph ToolExecution [Phase 2 - Instrument Execution]
        LIBS[LIBS - Laser Elemental Scan]
        XRD[XRD - Mineral Phase ID]
        EGA[EGA - Volatile Content]
        VLM[analyze_waveform - LLaVA-Phi3 VLM]
    end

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
    Hypothesis --> HypRAGGate
    HypRAGGate --> RouteHypRAG
    RouteHypRAG -->|Yes - Proceed| ToolSelect
    RouteHypRAG -->|No - Revise| Hypothesis
    ToolSelect --> SafetyWall1
    SafetyWall1 --> LIBS
    SafetyWall1 --> XRD
    SafetyWall1 --> EGA
    LIBS --> VLM
    LIBS --> SafetyWall2
    XRD --> SafetyWall2
    EGA --> SafetyWall2
    VLM --> SafetyWall2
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
    classDef ragGateClass fill:#4C1D95,stroke:#A78BFA,stroke-width:2px,color:#fff
    classDef toolClass fill:#1C3A2A,stroke:#34D399,stroke-width:2px,color:#fff
    classDef vlmClass fill:#2D2A1C,stroke:#FBBF24,stroke-width:2px,color:#fff

    class Input inputClass
    class Start,End startEnd
    class Hypothesis,ToolSelect,Analyze,RAGVerify,Replan,WriteMemory nodeClass
    class HypRAGGate ragGateClass
    class SafetyWall1,SafetyWall2,SafetyWall3 safetyClass
    class RouteRAG,RouteHypRAG,RouteReplan decisionClass
    class Memory memoryClass
    class LIBS,XRD,EGA toolClass
    class VLM vlmClass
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
