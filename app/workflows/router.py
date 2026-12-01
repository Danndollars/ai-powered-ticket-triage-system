
def process_ticket_workflow(ticket):

    intent = ticket.intent
    sentiment = ticket.sentiment
    confidence = ticket.confidence_score

    if sentiment == "angry":
        ticket.priority = "urgent"
    
    elif sentiment == "frustrated":
        ticket.priority = "high"

    if confidence < 0.70:
        ticket.human_required = True
        ticket.escalated = True

    routing_map = {
        "billing_issue": "finance",
        "refund_request": "finance",
        "technical_issue": "technical_support",
        "feature_request": "engineering",
        "product_inquiry": "sales",
        "account_issue": "customer_sucess",
        "complaint": "customer_sucess"
    }

    department = routing_map.get(intent, "customer_sucess")

    ticket.department = department

    return ticket