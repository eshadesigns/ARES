from app.core.state import AgentState, ToolCallRecord

def tool_selector_node(state: AgentState) -> dict:
    """
    Phase 2: Tool Selection
    LLM picks the optimal instrument(s) from the action space.
    """
    # Mock behavior: Select LIBS on first iteration, XRD on subsequent
    tool = "LIBS" if state.iteration <= 1 else "XRD"
    params = {"wavelength_range": [200, 900]} if tool == "LIBS" else {"scan_range": [10, 80]}
    
    record = ToolCallRecord(
        tool=tool,
        params=params,
        target="Fe" if tool == "LIBS" else None
    )
    
    return {
        "tool_calls": state.tool_calls + [record]
    }
