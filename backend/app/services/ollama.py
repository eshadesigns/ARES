import httpx
from app.core.config import settings

class OllamaClient:
    def __init__(self):
        self.host = settings.OLLAMA_HOST
        
    async def analyze_waveform(self, image_path: str, context: str) -> dict:
        # Placeholder client response for LLaVA-Phi3 3B
        return {
            "identified_peaks": ["Fe", "Ti"],
            "confidence": 0.82,
            "vlm_reasoning": "VLM identifies strong Fe II emission line at 274nm and Ti doublet at 453nm."
        }

ollama_client = OllamaClient()
