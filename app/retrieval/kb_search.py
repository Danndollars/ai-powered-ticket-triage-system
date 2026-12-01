import os
import faiss
import numpy as np
import json

from qdrant_client import QdrantClient
from qdrant_client.http.models import Filter, FieldCondition, MatchValue
from sentence_transformers import SentenceTransformer
from app.core.exceptions import RetrievalError
from app.core.logging_config import logger

# init embedding model
_model = None
_index = None

# Lazily load the embedding model from disk
def get_bi_encoder():                       
    global _model

    if _model is None:
        os.environ["HF_HUB_OFFLINE"] = "1"  # Disable Hugging Face Hub access
        os.environ["TRANSFORMERS_OFFLINE"] = "1"  # Disable Transformers library access

        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        model_path = os.path.join(project_root, "local_model")

        _model = SentenceTransformer(model_path)
    return _model

# Lazily load the FAISS index from disk
def get_faiss_index():                      
    global _index
    if _index is None:
        _index = faiss.read_index("/workspace/data/faiss_index.faiss")
    return _index

def load_kb():                                                         
    file_path = "/workspace/data/kb.json"
    try:
        with open(file_path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
            raise RetrievalError("Knowledge base JSON file not found at /workspace/data/kb.json")

# Search KB for relevant articles based on incoming query
def search_kb(incoming_query:str, department_filter:str = None, top_k:int=3):                 
    try:
        # Load Knowledge base
        knowledge_base = load_kb()

        QDRANT_HOST = os.getenv("QDRANT_HOST", "qdrant")
        client = QdrantClient(host=QDRANT_HOST, port=6333, timeout=20.0)
        collection_name = "ticket_knowledge_base_collection"

        model = get_bi_encoder()
        #index = get_faiss_index() 

        # embed incoming query, then convert to NP arrray
        #query_embedding = np.array(query_embedding).astype("float32")

        query_embedding = model.encode(incoming_query).tolist()

        query_filter = None
        if department_filter:
            query_filter = Filter(must=[FieldCondition(key="department", match=MatchValue(value=department_filter))])

        search_results = client.query_points(collection_name=collection_name, query=query_embedding, query_filter=query_filter, limit=top_k).points
        
        if not search_results and query_filter is not None:
            logger.warning(f"Filtered search returned 0 results for department '{department_filter}'. Dropping filter fallback to global query.")
            search_results = client.query_points(
                collection_name=collection_name,
                query=query_embedding,
                limit=top_k
            ).points 
            
        #distances, indices = index.search(query_embedding, top_k) 

        results = []

        for point in search_results:
            payload = point.payload

            results.append(({
                                "id": payload.get("id"),
                                "title": payload.get("title", ""),
                                "content": payload.get("content", ""),
                                "score": float(point.score)
            }))


        """ 
            for i, idx, in enumerate(indices[0]):
             results.append({
                            "id": knowledge_base[idx]["id"],
                            "title": knowledge_base[idx]["title"],
                            "content": knowledge_base[idx]["content"],
                            "score": float(1 - distances[0][i])})  # Convert distance to similarity score
        """
                    
        return results
    
    except Exception as e:
        logger.error(f"Qdrant Vector base search query failure: {str(e)}")
        raise RetrievalError(f"Knowledge base retrieval failed: {str(e)}")
    