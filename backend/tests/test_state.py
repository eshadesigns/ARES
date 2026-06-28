import pytest
from pydantic import ValidationError
from app.core.state import SensorData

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
