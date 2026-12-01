import os
import json
from qdrant_client import QdrantClient
from qdrant_client.http.models import PointStruct
from app.retrieval.kb_search import load_kb, get_bi_encoder
from app.core.logging_config import logger

def injest_knowledge_base():
    QDRANT_HOST = os.getenv("QDRANT_HOST", "qdrant")
    client = QdrantClient(host=QDRANT_HOST, port=6333, timeout=60.0)
    collection_name = "ticket_knowledge_base_collection"

    try:
        logger.info("Loading Knowledge Base...")
        articles = load_kb()

        logger.info("Loading local embedding model")
        model = get_bi_encoder()

        points = []
        logger.info(f"Generating vectors for {len(articles)} articles...")

        for idx, article in enumerate(articles):
            article_id = article.get("id")
            title = article.get("title", "")
            content = article.get("content", "")
            department = ""

            title_lower = title.lower()
            if any(word in title_lower for word in ["reset", "wifi", "connectivity", "offline", "hub"]):
                department = "technical_support"
            elif any(word in title_lower for word in ["billing", "invoice", "charge", "payment", "account"]):
                department = "finance"
            elif any(word in title_lower for word in ["policy", "return", "refund", "warranty", "store"]):
                department = "sales"
            else:
                department = "customers_support"

            text_to_embed = f"Title: {title} \n Content: {content}"

            vector = model.encode(text_to_embed).tolist()

            points.append(PointStruct(  id=idx, 
                                        vector=vector, 
                                        payload={   "id": article_id, 
                                                    "title": title, 
                                                    "content": content, 
                                                    "department": department
                                                }
                                        ))

        logger.info(f"Uploading Points to Qdrant collection {collection_name}")

        client.upsert(collection_name=collection_name, wait=True,  points=points)

        logger.info(f"Successfully ingested {len(points)} articles into Qdrant collection '{collection_name}'.")

    except Exception as e:
        logger.error(f"Failed to ingest knowledge base into Qdrant: {e}")
        raise

if __name__ == "__main__":
    injest_knowledge_base()
