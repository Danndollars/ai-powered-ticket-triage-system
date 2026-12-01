import os 
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from app.core.logging_config import logger

def setup_qdrant_collection():
    QDRANT_HOST = os.getenv("QDRANT_HOST", "qdrant")
    client = QdrantClient(host=QDRANT_HOST, port=6333, timeout=60.0)

    collection_name = "ticket_knowledge_base_collection"

    try:

        collections = client.get_collections().collections
        exits = any(c.name == collection_name for c in collections)

        if exits:
            logger.info(f"Collection {collection_name} already exists in Qdrant.")

        logger.info(f"Creating collection {collection_name} in Qdrant.")

        # Define Vector Params
        client.create_collection(   collection_name=collection_name,
                                    vectors_config=VectorParams(size=384, distance=Distance.COSINE))
    except Exception as e:
        logger.error(f"Failed to initialize qdrant collection tracking: {e}")
        raise

if __name__ == "__main__":
    setup_qdrant_collection()