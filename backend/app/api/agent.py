from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.core.state import AgentState
from app.agent.graph import app_graph
import json
import asyncio

router = APIRouter()

class RunAgentRequest(BaseModel):
    sample_id: str
    scientific_question: str

@router.post("/run")
async def run_agent(request: RunAgentRequest):
    initial_state = AgentState(
        sample_id=request.sample_id,
        scientific_question=request.scientific_question
    )
    final_state = await app_graph.ainvoke(initial_state.model_dump())
    return final_state

@router.get("/stream")
async def stream_agent_execution(sample_id: str, scientific_question: str = ""):
    async def event_generator():
        initial_state = AgentState(
            sample_id=sample_id,
            scientific_question=scientific_question
        )
        async for event in app_graph.astream(initial_state.model_dump()):
            yield f"data: {json.dumps(event)}\n\n"
            await asyncio.sleep(0.5)
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
