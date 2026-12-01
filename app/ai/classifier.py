import os
import json
import httpx

from dotenv import load_dotenv
from app.core.exceptions import ClassificationError
from app.core.logging_config import logger

load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")

async def classify_ticket(ticket_description: str) -> dict:

    models_to_try = ["openrouter/free", "google/gemini-2.5-flash:free"]

    headers =  {
                    "Authorization": f"Bearer {API_KEY}",
                    "Content-Type": "application/json"  
                }

    prompt = f""" 
                    You are an AI support operations classifier. Analyze the customer support ticket below. Return strict Json only.
    
                        Possible Intents:
                        - technical_issue
                        - billing_issue
                        - refund_requests
                        - product_inquiry
                        - feature_request
                        - account_issue
                        - complaint
                        - other
    
                        Possible sentiments:
                        - calm
                        - frustrated
                        - angry
                        - confused
    
                        Possible priorities:
                        - low
                        - medium
                        - high
                        - urgent
    
                        Possible departments:
                        - technical_support
                        - finance
                        - sales
                        - customer_support
                        - engineering
    
                        Ticket: '''{ticket_description}''' 
            
                        Return format: {{
                                            "intent": "...",
                                            "sentiment": "...",
                                            "priority": "...",
                                            "department": "...",
                                            "confidence_score": 0.0
                                        }}
                    """
    error_log = None

    for model in models_to_try:
        try:
            logger.info(f"Attempting ticket classification using model: {model}")
        
            payload =  {    
                            "model": "openrouter/free",
                            "messages": [{"role": "user","content": prompt}],
                            "temperature": 0.0,
                            "response_format": {"type": "json_object"}    
                        }

            async with httpx.AsyncClient() as client:
                response = await client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)

            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"].strip()

                logger.info(f"LLM classification result: {content}. Trying to parse or fallback.")

                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    logger.warning(f"{model} model returned incorrect format: {content}.")
                    continue

        except Exception as e:
            logger.error(f"Network or execution failure on model {model}: {e}")
            error_log = e
            continue

    logger.error(f"All classification models failed or returned corrupt text. Initializing safe baseline defaults. Last error: {error_log}")

    # Fallback if AI classification pipeline failed
    return {
        "intent": "not_determined",
        "sentiment": "unknown",
        "priority": "medium",
        "department": "customer_support",
        "confidence_score": 0.0
    }

        

#classification_result = classify_ticket("I am very upset that my new phone stopped working after just 2 days of use. I want a refund immediately!") 
#print(classification_result)
