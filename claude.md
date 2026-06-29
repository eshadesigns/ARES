# ARES / RASA: Project Context for AI Assistants

This file contains the core architectural context and design constraints for the ARES (Autonomous Regolith Evaluation System) / RASA (Regolith Adaptive Scientific Agent) project. 

**Read this file carefully before making architectural or logic changes.**

## Project Overview
ARES is a LangGraph-based autonomous scientific agent designed to perform cyclic reasoning over simulated lunar regolith samples. It generates falsifiable hypotheses, selects instruments (LIBS, XRD, EGA, VLM), executes them, analyzes the returned data, and verifies its findings against a ChromaDB RAG system.

## Core Architecture
- **Backend:** FastAPI + LangGraph + Google Gemini 1.5 Pro (via `langchain-google-genai`).
- **State Management:** `AgentState` is defined in `backend/app/core/state.py` using Pydantic. It is the single source of truth passed through the graph.
- **Frontend:** Next.js 14 + Tailwind CSS (Streaming Server-Sent Events from FastAPI).
- **Control Flow:** Documented extensively in `control_flow.md` with Mermaid diagrams.

## The 3 Safety Walls (CRITICAL)
Do not bypass or remove these safety walls. They are fundamental to the agent's scientific rigor.
1. **Safety Wall 1 (API Boundary):** The agent NEVER executes raw shell commands or arbitrary code to use instruments. It must emit a strict, parameterized JSON payload to a simulated instrument API endpoint.
2. **Safety Wall 2 (Epistemic Immutability):** Once data is retrieved from an instrument, it is written to `AgentState.sensor_results` as a `SensorData` Pydantic model with `frozen=True`. Complex fields use nested tuples instead of lists/dicts. This prevents the LLM from hallucinating or altering raw data to artificially confirm its hypothesis.
3. **Safety Wall 3 (RAG Gate):** The agent's final analytical conclusions are verified against peer-reviewed literature in ChromaDB. If the finding is unsupported (`confidence_score < 0.6`), the run is aborted and the agent is forced to replan with the contradiction injected into its prompt.
   - *Note: We recently added a second, earlier RAG gate at the hypothesis generation phase (`hypothesis_rag_score`) to prevent wasting instrument time on ungrounded hypotheses.*

## Experimental Memory
Documented in `memory.md` (which is git-ignored). Past experiments are stored in `AgentState.experimental_memory` as an immutable dictionary of `ExperimentRecord` objects. These are read at the start of each iteration to inform the next hypothesis.

## Current Implementation Status
**Done:**
- LangGraph scaffolding and routing logic.
- Immutable state definitions (`state.py`) verified via pytest.
- Gemini 1.5 Pro integration for the hypothesis generation node.
- Double RAG routing logic (`edges.py`).

**To-Do (Unimplemented):**
- Real instrument simulation / API endpoints (currently mocked in `tool_exec.py`).
- Real ChromaDB integration for both RAG gates (currently mocked in `rag_verify.py` and `hypothesis_rag.py`).
- LLaVA-Phi3 VLM integration via Ollama for spectral image analysis (`analyze_waveform`).
- Remaining Gemini logic for `tool_select.py`, `analyze.py`, and `replan.py`.
- Next.js Dashboard UI.
