
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models import Ticket
from sqlalchemy import select


async def save_ticket_to_db(db: AsyncSession, ticket_to_db: dict):
    new_ticket = Ticket(**ticket_to_db)
    db.add(new_ticket)
    await db.commit()
    await db.refresh(new_ticket)
    return new_ticket

async def get_ticket_by_ticket_id(db:AsyncSession, ticket_id:str):
    result = await db.execute(select(Ticket).where(Ticket.ticket_id == ticket_id))
    return result.scalar_one_or_none()

async def update_ticket_status(db:AsyncSession,ticket_id: str,status: str):
    # Updates Only Ticket Status
    result = await db.execute(select(Ticket).where(Ticket.ticket_id == ticket_id))
    ticket = result.scalar_one_or_none()
    if ticket is None:
        return None

    ticket.status = status

    await db.commit()
    await db.refresh(ticket)

    return ticket    

async def update_ticket_after_AI_classification(db: AsyncSession, ticket_id: str, ai_classification_results: dict, status:str):
    result = await db.execute(select(Ticket).where(Ticket.ticket_id == ticket_id))
    ticket = result.scalar_one_or_none()
    if ticket is None:
        return None

    ticket.intent = ai_classification_results["intent"]
    ticket.priority = ai_classification_results["priority"]
    ticket.department = ai_classification_results["department"]
    ticket.sentiment = ai_classification_results["sentiment"]
    ticket.confidence_score = ai_classification_results["confidence_score"]
    ticket.status = status

    await db.commit()
    await db.refresh(ticket)

    return ticket

async def update_ticket_after_processing(db: AsyncSession, ticket_id: str, rag_result:str, status:str):
    result = await db.execute(select(Ticket).where(Ticket.ticket_id == ticket_id))
    ticket = result.scalar_one_or_none()
    if ticket is None:
        return None

    ticket.ai_response = rag_result
    ticket.status = status

    await db.commit()
    await db.refresh(ticket)

    return ticket

