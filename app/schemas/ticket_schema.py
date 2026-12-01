from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class TicketRequest(BaseModel):

    customer_name: str = Field(..., min_length=2, max_length=100)
    
    customer_email: EmailStr

    subject: str = Field(..., min_length=3, max_length=200)
    
    description: str = Field(..., min_length=10)
    
    channel:str

    product_name: str

    purchase_date: str

    age: Optional[int] = Field(None, ge=0, le=120)
    
    gender: Optional[str] = None
    