from app.tasks.celery_app import celery
from app.database.connection import AsyncSessionLocal, engine
import asyncio

from app.database.crud import (update_ticket_status, get_ticket_by_ticket_id, 
                               update_ticket_after_AI_classification, 
                               update_ticket_after_processing)

from app.ai.classifier import classify_ticket
from app.workflows.router import process_ticket_workflow
from app.ai.rag_pipeline import run_rag_pipeline

from app.core.logging_config import logger


@celery.task
def process_ticket(ticket_id: str) -> None:


    
     # Background task responsible for:
        # 1. Loading ticket from DB
        # 2. Running AI pipeline
        # 3. Updating database
    
    async def main():
        try:
            await process_ticket_async(ticket_id)
        except Exception as e:
            logger.error(f"Catastrophic task thread worker drop: {e}")
        finally:
            logger.info("Recycling application database connection..")
            await engine.dispose()
    asyncio.run(main())

    
async def process_ticket_async(ticket_id: str) -> None:
    db = AsyncSessionLocal()

    try:
        #1. Load Ticket
        ticket = await get_ticket_by_ticket_id(db, ticket_id)
        if ticket is None:
            logger.error(f"Ticket id {ticket_id} not found.")
            return
        
        #2. Set ticket status to processing
        await update_ticket_status(db=db, ticket_id=ticket_id, status="processing")
        await db.commit()  # Commit the status update to the DB       

        #3. AI Classification of Ticket Description
        ai_classification_result = await classify_ticket(ticket.description)

        #4. Save Classification results
        await update_ticket_after_AI_classification(db=db, ticket_id=ticket_id, ai_classification_results=ai_classification_result, status="processing")
        await db.commit()
         
        #5. Process ticket workflow rules
        ticket = process_ticket_workflow(ticket)
        await db.commit()
        await db.refresh(ticket)

        #6. Run Rag Pipeline
        ticket = await run_rag_pipeline(ticket)
        if "experiencing high load" in ticket.ai_response or "not confidently find" in ticket.ai_response:
            current_status = "waiting_for_human"
        else:
            current_status = "resolved"

        #7. Update AI response in DB
        await update_ticket_after_processing(db = db, ticket_id = ticket.ticket_id, rag_result = ticket.ai_response, status = current_status)
        await db.commit()
        logger.info(f"Finished processing ticket {ticket_id}")

    except Exception as e:
        logger.exception(f"Global pipeline crash caught for ticket {ticket_id}: {e}")
        await db.rollback()

        try:
            await update_ticket_status(db=db, ticket_id=ticket_id, status="waiting_for_human")
            await db.commit()
        except:
            await db.rollback()

    finally:
          await db.close()
    
    

    
