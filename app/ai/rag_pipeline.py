from app.ai.generator import generate_ai_response
from app.retrieval.kb_search import search_kb
from app.core.logging_config import logger
from app.core.exceptions import AIServiceError
from app.core.exceptions import RetrievalError

# Retrieve relavant docs for incoming query
async def run_rag_pipeline(ticket):

    try:
        incoming_query = ticket.description
        logger.info(f"Initializing RAG pipeline for ticket tracking ID: {ticket.ticket_id}")

        # 1. Vector Search execution with optional dynamic fallbacks
        try:
            retrieved_docs = search_kb(incoming_query, department_filter=ticket.department)
        except Exception as search_err:
            logger.error(f"Internal search retrieval blocker encountered: {search_err}")
            retrieved_docs = []

        # 2. Context Formation
        context = ""
        for doc in retrieved_docs:
            context += f""" Article ID: {doc["id"]},
                            Title: {doc["title"]},
                            Content: {doc["content"]}
                            
                            """ 
    
        # 3. Grounded response execution with fallback loop mechanisms
        try:
            ai_response = await generate_ai_response(user_query=incoming_query, kb_results=context)
        except Exception as gen_err:
            logger.error(f"AI generation service loop failed completely: {gen_err}")
            raise AIServiceError(f"Rag generation step failed: {str(gen_err)}")
        
        # Step 4: Store ticket Metadata
        ticket.ai_response = ai_response

        if retrieved_docs:
            article_ids = ", ".join([str(doc["id"]) for doc in retrieved_docs])
            ticket.resolution = f"Articles used: {article_ids}"
        else:
            ticket.resolution = "No knowledge base matching criteria"

        return ticket
        
    except AIServiceError as e:
        ticket.status = "waiting_for_human"
        logger.error(f"RAG execution terminated cleanly on AI error: {e}")
        raise

    except Exception as e:
        ticket.status = "waiting_for_human"
        logger.exception(f"Unhandled catastrophic exception inside RAG thread loop: {e}")
        raise
        
        



