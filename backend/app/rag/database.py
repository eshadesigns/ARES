import chromadb
from app.core.config import settings

class ChromaManager:
    def __init__(self):
        # Persistent client to ensure data survives container restarts
        self.client = chromadb.PersistentClient(path=settings.CHROMADB_PERSIST_DIR)
        
    def query(self, query_text: str, n_results: int = 5):
        # Placeholder query results for testing before ingestion pipeline is run
        return {
            "documents": [
                "Apollo 17 mare basalt sample compendium: Ilmenite (FeTiO3) is abundant in high-Ti mare basalts.",
                "USGS Spectral Library: Ilmenite shows absorption features at specific infrared wavelengths."
            ],
            "metadatas": [
                {"source": "NASA Lunar Sample Compendium"},
                {"source": "USGS Spectral Library v7"}
            ],
            "distances": [0.12, 0.18]
        }

chroma_manager = ChromaManager()
