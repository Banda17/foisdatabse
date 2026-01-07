import asyncio
import os
import sys

# Add project root to path for imports to work nicely
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import get_logger
from src.data_fetcher import GenericWebFetcher
from src.firebase_client import FirebaseClient
from src.orchestrator import PipelineOrchestrator

logger = get_logger(__name__)

async def main():
    logger.info("Initializing FOIS Data Worker")
    
    # Configuration - In real world, load this from config/env
    target_urls = [
        "https://jsonplaceholder.typicode.com/todos/1", 
        "https://jsonplaceholder.typicode.com/todos/2"
    ]
    
    # Dependency Injection
    fetcher = GenericWebFetcher(urls=target_urls)
    firebase_client = FirebaseClient()
    
    orchestrator = PipelineOrchestrator(fetcher, firebase_client)
    
    # Run Pipeline
    try:
        await orchestrator.run()
    except Exception as e:
        logger.critical(f"Pipeline crashed: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
