from pydantic import BaseModel
from typing import Optional

class TicketQueuedResponse(BaseModel):
    message: str
    ticket_id: str
    status: str

class TicketResponse(BaseModel):
    ticket_id: str
    status: str
    priority: Optional[str] = None
    assigned_department: Optional[str] = None
    ai_response: Optional[str] = None


