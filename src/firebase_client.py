import asyncio
from typing import List, Dict, Any
import firebase_admin
from firebase_admin import credentials, firestore
from src.config import FIREBASE_CREDENTIALS_PATH, get_logger

logger = get_logger(__name__)

class FirebaseClient:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(FirebaseClient, cls).__new__(cls)
            cls._instance.initialized = False
        return cls._instance
    
    def __init__(self):
        if self.initialized:
            return
            
        try:
            # check if app is already initialized to avoid errors
            if not firebase_admin._apps:
                cred = credentials.Certificate(FIREBASE_CREDENTIALS_PATH)
                firebase_admin.initialize_app(cred)
            self.db = firestore.client()
            self.initialized = True
            logger.info("Firebase Client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Firebase Client: {e}")
            self.db = None
            
    async def write_batch(self, collection: str, data: List[Dict[str, Any]], id_field: str = None):
        """
        Writes a list of documents to a Firestore collection in batches.
        Uses asyncio to run blocking calls in an executor if needed, 
        or assumes firestore async client (Generic Google Cloud has async, 
        but firebase-admin is often sync wrapper. We'll wrap in executor for safety).
        """
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._write_batch_sync, collection, data, id_field)

    def _write_batch_sync(self, collection: str, data: List[Dict[str, Any]], id_field: str = None):
        if not self.db:
            logger.warning("Database not initialized, skipping write")
            return

        batch = self.db.batch()
        count = 0
        limit = 500 # Firestore batch limit
        
        col_ref = self.db.collection(collection)
        
        for item in data:
            if id_field and id_field in item:
                doc_ref = col_ref.document(str(item[id_field]))
            else:
                doc_ref = col_ref.document()
                
            batch.set(doc_ref, item, merge=True)
            count += 1
            
            if count >= limit:
                batch.commit()
                batch = self.db.batch()
                count = 0
                logger.info(f"Committed batch of {limit} records")
                
        if count > 0:
            batch.commit()
            logger.info(f"Committed final batch of {count} records")
