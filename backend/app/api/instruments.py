from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

router = APIRouter()

class InstrumentRequest(BaseModel):
    tool: str
    params: Dict[str, Any]
    target_element: Optional[str] = None

@router.post("/libs")
def run_libs(request: InstrumentRequest):
    # Mock LIBS response: Fe-Ti rich sample
    return {
        "status": "success",
        "instrument": "LIBS",
        "raw_data": {
            "peaks": [
                {"wavelength_nm": 274.2, "intensity": 4500, "element": "Fe"},
                {"wavelength_nm": 453.6, "intensity": 3200, "element": "Ti"},
                {"wavelength_nm": 323.4, "intensity": 800, "element": "Ti"}
            ]
        }
    }

@router.post("/xrd")
def run_xrd(request: InstrumentRequest):
    # Mock XRD response: Ilmenite & Anorthite phases
    return {
        "status": "success",
        "instrument": "XRD",
        "raw_data": {
            "phases": [
                {"mineral": "Ilmenite", "formula": "FeTiO3", "match_probability": 0.85},
                {"mineral": "Anorthite", "formula": "CaAl2Si2O8", "match_probability": 0.12}
            ]
        }
    }

@router.post("/ega")
def run_ega(request: InstrumentRequest):
    # Mock EGA response: Low volatiles indicative of mature lunar surface exposure
    return {
        "status": "success",
        "instrument": "EGA",
        "raw_data": {
            "volatiles": [
                {"temp_c": 150, "gas": "H2O", "release_rate": 0.05},
                {"temp_c": 400, "gas": "CO2", "release_rate": 0.01}
            ]
        }
    }
