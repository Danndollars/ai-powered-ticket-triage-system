from app.models.ticket import Ticket
from app.preprocessing.deduplicator import check_duplicate
from app.retrieval.kb_search import search_kb
from app.ai.classifier import classify_ticket
from app.ai.generator import generate_ai_response
from app.workflows.router import process_ticket_workflow
from app.ai.rag_pipeline import run_rag_pipeline
from app.database.ticket_repository import save_ticket
import json

# Create a sample ticket
ticket = Ticket(
        customer_name="Dan",
        customer_email= "daniel@gmail.com",
        subject="controller issue",
        description="How to setup my controller?",
        channel="email",
        product_name="AI CRM PRO",
        purchase_date="2026-05-01",
        age=24,
        gender="male"
    )

## customer input
# Ticket creation
# Duplicate check
# AI classification has answer? yes - RAG generation No - Esclation queue
# Channel Reply       Human agent team
#
#

def run_pipeline(ticket):

    print("\n ---- New Ticket Created! ---- ")
    print(ticket.to_dict())

    # Check Ticket content for matching duplicates
    duplicate_checker = check_duplicate(ticket.ticket_content["description"])
    if duplicate_checker["is_duplicate"]:
        print("\n Potential duplicate ticket found..")
    else:
        print("\n No duplicate detected..")

    # AI Classification
    ai_classification = classify_ticket(ticket.ticket_content["description"])
    print("\n AI classification: ", ai_classification)

    # Update ticket workflow based on AI classification
    ticket.add_ai_analysis(
    intent=ai_classification["intent"],
    sentiment=ai_classification["sentiment"],
    confidence_score=ai_classification["confidence_score"]
    )

    # Update ticket workflow based on AI classification
    ticket.workflow["priority"] = ai_classification["priority"]
    ticket.assign_department(ai_classification["department"])

    processed_ticket = process_ticket_workflow(ticket)
    print("Workflow processed ticket: ", processed_ticket.workflow)
    
    # RUN RAG Pipeline
    rag_result = run_rag_pipeline(ticket)
    print("\n ---- RAG Pipeline Result ---- ")
    print(rag_result.ai["ai_response"])

    print("\n ---- Final Ticket State -----")
    print(ticket.to_dict())
    
    # Save ticket to database
    save_ticket(ticket)
    print("Ticket saved sucessfully..")


if __name__ == "__main__":
    run_pipeline(ticket)
    
    