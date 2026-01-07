import asyncio
from typing import List, Dict, Any, Protocol
from abc import ABC, abstractmethod
import aiohttp
from src.config import get_logger

logger = get_logger(__name__)

class DataFetcher(Protocol):
    """Protocol defining the interface for data fetching."""
    async def fetch_data(self) -> List[Dict[str, Any]]:
        ...

class GenericWebFetcher(DataFetcher):
    """Concrete implementation for fetching data from web sources/APIs."""
    
    def __init__(self, urls: List[str]):
        self.urls = urls
        
    async def fetch_url(self, session: aiohttp.ClientSession, url: str) -> Dict[str, Any]:
        """Fetch a single URL asynchronously."""
        try:
            async with session.get(url) as response:
                response.raise_for_status()
                # Assuming JSON for now, can be generic text/html
                data = await response.json() 
                return {"url": url, "data": data, "status": "success"}
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return {"url": url, "error": str(e), "status": "failed"}

    async def fetch_data(self) -> List[Dict[str, Any]]:
        """Fetch all configured URLs in parallel."""
        async with aiohttp.ClientSession() as session:
            tasks = [self.fetch_url(session, url) for url in self.urls]
            results = await asyncio.gather(*tasks)
            return results
