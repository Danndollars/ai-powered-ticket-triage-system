from fastapi import FastAPI, Depends, HTTPException
from app.models.ticket import Ticket

from app.schemas.ticket_schema import TicketRequest
from app.schemas.response_schema import TicketResponse, TicketQueuedResponse

from app.core.handlers import (ai_service_exception_handler, retrieval_error_exception_handler, classification_error_exception_handler)
from app.core.exceptions import AIServiceError, RetrievalError, ClassificationError

from app.core.logging_config import logger

from app.database.connection import get_db

from app.database.crud import save_ticket_to_db, get_ticket_by_ticket_id

from sqlalchemy.ext.asyncio import AsyncSession

from app.tasks.ticket_tasks import process_ticket
from prometheus_fastapi_instrumentator import Instrumentator


app = FastAPI(title="AI-Powered Ticket Triage System")
app.add_exception_handler(AIServiceError, ai_service_exception_handler)
app.add_exception_handler(RetrievalError, retrieval_error_exception_handler)
app.add_exception_handler(ClassificationError, classification_error_exception_handler)

Instrumentator().instrument(app).expose(app, endpoint="/metrics")

@app.get("/")
def root():
    return {    
                "message": "Welcome to the AI-Powered Ticket Triage System API!"
            }



@app.get("/health")
def health_check():
    return {
                "status": "OK", 
                "message": "API is healthy and running smoothly."
            }



@app.post("/tickets", response_model=TicketQueuedResponse, status_code=202)
async def create_ticket(data: TicketRequest,db: AsyncSession = Depends(get_db)):

    # CREATE A TICKET OBJECT
    ticket = Ticket(
                        customer_name=data.customer_name,
                        customer_email=data.customer_email,
                        subject=data.subject,
                        description=data.description,
                        channel=data.channel,
                        product_name=data.product_name,
                        purchase_date=data.purchase_date,
                        age=data.age,
                        gender=data.gender
                    )

    logger.info(f"\n Received new ticket: {ticket.to_dict()}\n")

    # BUILD DB PAYLOAD
    ticket_to_db = {
                        "ticket_id": ticket.ticket_id,
                        "customer_name": data.customer_name,
                        "email": data.customer_email,
                        "age": data.age,
                        "gender": data.gender,
                        "product_purchased": data.product_name,
                        "date_of_purchase": data.purchase_date,
                        "subject": data.subject,
                        "description": data.description,
                        "channel": data.channel,
                        "status": "queued"
                    }

    # SAVE TICKET TO DATABASE
    await save_ticket_to_db(db, ticket_to_db)

    # QUEUE CELERY WORKER
    process_ticket.delay(ticket.ticket_id)

    # LOG
    logger.info(f"Ticket queued successfully: {ticket.ticket_id}")

    # RETURN QUEUED RESPONSE
    return {
                "message": "Ticket received successfully.",
                "ticket_id": ticket.ticket_id,
                "status": "queued"
     }


    
@app.get("/tickets/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: str, db: AsyncSession = Depends(get_db)):

    ticket = await get_ticket_by_ticket_id(db=db, ticket_id=ticket_id)

    if ticket is None:
        raise HTTPException(status_code=404, detail=f"Ticket id: {ticket_id} not found")
    
    return {
                "ticket_id": ticket.ticket_id,
                "status": ticket.status,
                "priority": ticket.priority,
                "assigned_department": ticket.department,
                "ai_response": ticket.ai_response
            }
   
