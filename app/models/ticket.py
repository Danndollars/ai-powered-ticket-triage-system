from datetime import datetime
import uuid

class Ticket:
    def __init__(self, customer_name,  customer_email,
                 subject, description, channel, product_name=None,
                 purchase_date=None, age=None, gender=None): 
        
        # CORE IDENTIFIERS    
        self.ticket_id = f"T-{uuid.uuid4().hex[:8]}"

        # CUSTOMER METADATA
        self.customer = {
            "name": customer_name,
            "email": customer_email,
            "age": age,
            "gender": gender
        }

        # PRODUCT INFORMATION
        self.product_info = {
            "product_name": product_name,
            "purchase_date": purchase_date
        }

        # TICKET CONTENT
        self.ticket_content = {
            "subject": subject,
            "description": description,
            "channel": channel,
            "ticket_type": None
        }

        # WORKFLOW STATE
        self.workflow = {
            "status":"open",
            "priority": "medium",
            "assigned_department": None,
            "assigned_agent": None,
            "escalated": False,
            "human_required": False
        }

        # AI METADATA
        self.ai = {
            "intent": None,
            "sentiment": None,
            "confidence_score": None,
            "kb_article_used": [],
            "ai_response": None
        }

        # TIMING METRICS
        self.metrics = {
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "first_response_time_minutes": None,
            "resolution_time": None
        }

        # RESOLUTION DATA
        self.resolution = {
            "solution_provided": None,
            "customer_satsfaction_rating": None,
            "resolved_at": None
        }

        # CONVERSATION HISTORY
        self.conversation_history = []
    

        ### UPDATE METHODS ####
        ######################

    def update_status(self, status):
        self.workflow["status"] = status
        self.metrics["updated_at"] = datetime.now().isoformat()

    def assign_department(self, department):
        self.workflow["assigned_department"] = department

    def assign_agent(self, agent_name):
        self.workflow["assigned_agent"] = agent_name

    def escalate_ticket(self):
        self.workflow["escalated"] = True
        self.workflow["human_required"] = True

    def add_ai_analysis(self, intent, sentiment, confidence_score):
        self.ai["intent"] = intent
        self.ai["sentiment"] = sentiment
        self.ai["confidence_score"] = confidence_score

    def add_kb_articles(self, articles):
        self.ai["kb_articles_used"] = articles

    def add_ai_response(self, response):
        self.ai["ai_response"] = response
    
    def resolve_ticket(self, solution, satisfaction_rating=None):
        self.workflow["status"] = "resolved"
        self.resolution["solution_provided"] = solution
        self.resolution["customer_satisfaction_rating"] = satisfaction_rating
        self.resolution["resolved_at"] = datetime.now().isoformat()

    def add_message(self, sender, message):
        self.conversation_history.append({
            "sender": sender,
            "message": message,
            "timestamp": datetime.now().isoformat()
            })
        
    def to_dict(self):
        return self.__dict__


