from sqlalchemy import (Column, String, Integer, Float, Text, DateTime, Boolean)
from datetime import datetime
from app.database.connection import Base

class Ticket(Base):

    __tablename__ = "support_tickets"
    id = Column(Integer, primary_key=True, index=True)

    ticket_id = Column(String, unique=True, nullable=False)
    customer_name = Column(String)
    email = Column(String)
    age = Column(Integer, nullable=True)
    gender = Column(String, nullable=True)

    product_purchased = Column(String)
    date_of_purchase = Column(String)
    channel = Column(String)
    
    intent = Column(String, nullable=True)

    subject = Column(String)
    description = Column(Text)

    status = Column(String, default="open")

    priority = Column(String)
    department = Column(String)
    sentiment = Column(String)
    ai_response = Column(Text, nullable=True)

    confidence_score = Column(Float)
    resolution = Column(Text, nullable=True)

    first_response_time = Column(Float, nullable=True)
    satisfaction_rating = Column(Integer, nullable =True)
    created_at = Column(DateTime, default=datetime.utcnow)

    human_required = Column(Boolean, default=False)
    escalated = Column(Boolean, default=False)
