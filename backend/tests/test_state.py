import pytest
from pydantic import ValidationError
from app.core.state import SensorData, ExperimentRecord

def test_sensor_data_immutability():
    # Create SensorData instance
    data = SensorData(
        instrument="LIBS",
        raw_data={"peaks": [274.2, 453.6]},
        processed_peaks=None
    )
    
    # Verify that trying to modify fields raises ValidationError or ValidationError/TypeError (since model is frozen)
    with pytest.raises((ValidationError, TypeError)):
        data.instrument = "XRD"
        
    with pytest.raises((ValidationError, TypeError)):
        data.raw_data = {"different_peaks": []}

def test_experiment_record_immutability():
    # Create ExperimentRecord instance using immutable Tuples
    record = ExperimentRecord(
        experiment_id="EXP-01-LIBS",
        iteration=1,
        instrument="LIBS",
        parameters=(("wavelength_range", (200, 900)),),
        raw_results_summary="High Fe peak",
        scientific_interpretation="Iron-rich pyroxene",
        rag_verification_status="unverified",
        confidence_score=0.45,
        citations=("NASA Compendium",)
    )
    
    # Verify that trying to modify fields raises ValidationError or TypeError
    with pytest.raises((ValidationError, TypeError)):
        record.confidence_score = 0.9
        
    with pytest.raises((ValidationError, TypeError)):
        record.citations = ("USGS Library",)

