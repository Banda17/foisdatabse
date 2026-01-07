import asyncio
from typing import List
from src.data_fetcher import DataFetcher
from src.firebase_client import FirebaseClient
from src.config import get_logger

logger = get_logger(__name__)

class PipelineOrchestrator:
    def __init__(self, fetcher: DataFetcher, firebase_client: FirebaseClient):
        self.fetcher = fetcher
        self.firebase_client = firebase_client
        
    async def run(self):
        logger.info("Starting pipeline execution")
        
        # 1. Fetch Data
        logger.info("Fetching data...")
        raw_data = await self.fetcher.fetch_data()
        logger.info(f"Fetched {len(raw_data)} records")
        
        # 2. Transform/Process (Optional hook)
        processed_data = self.process_data(raw_data)
        
        # 3. Upload to Firebase
        if processed_data:
            logger.info("Uploading to Firebase...")
            # Example collection 'staged_data'
            await self.firebase_client.write_batch("staged_data", processed_data, id_field="url")
            logger.info("Upload complete")
        else:
            logger.warning("No data to upload")
            
    def process_data(self, data: List[dict]) -> List[dict]:
        """Simple pass-through or transformation logic."""
        # Add timestamp or clean data here
        valid_data = [d for d in data if d.get("status") == "success"]
        return valid_data
