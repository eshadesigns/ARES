from app.core.state import AgentState, SensorData

def tool_executor_node(state: AgentState) -> dict:
    """
    Phase 2: Tool Execution
    Dispatches parameterized JSON commands to mock instrument APIs.
    The results are saved as a frozen Pydantic model.
    """
    if not state.tool_calls:
        return {}
    
    last_call = state.tool_calls[-1]
    tool = last_call.tool
    
    # Mock data output corresponding to the tool
    mock_data = {
        "LIBS": {"peaks": [{"wavelength_nm": 274.2, "intensity": 4500, "element": "Fe"}]},
        "XRD": {"phases": [{"mineral": "Ilmenite", "match_probability": 0.85}]},
        "EGA": {"volatiles": [{"temp_c": 150, "gas": "H2O"}]}
    }
    
    sensor_data = SensorData(
        instrument=tool,
        raw_data=mock_data.get(tool, {}),
        processed_peaks=None
    )
    
    # Safety Wall 2: Write to state. Pydantic will enforce immutability going forward.
    updated_results = dict(state.sensor_results)
    updated_results[tool] = sensor_data
    
    return {
        "sensor_results": updated_results
    }
