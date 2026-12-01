import os
import httpx
from dotenv import load_dotenv
from app.core.exceptions import AIServiceError
from app.core.logging_config import logger


load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

async def generate_ai_response(user_query:str, kb_results:str) -> str:

    models_to_try = [
                        "openrouter/free", 
                        "google/gemini-2.5-flash:free",
                        "meta-llama/llama-3.3-70b-instruct:free"
                    ]
    
    prompt = f"""
                    # Role
                        You are a Customer Support Triage Assistant. Your goal is to provide accurate answers ONLY using the information found in the "knowledge_base" section.
                        If the answer is not found in the "knowledge_base", respond with "I could not confidently find the answer in the knowledge base." 
                        Do not use outside knowledge or speculate. Keep responses concise, professional, and helpful.
    
                    ### Context
                        <knowledge_base>: {kb_results} </knowledge_base>, 
                        <user_query>: {user_query} </user_query>
    
                """
    
    headers =  {
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                    "Content-Type": "application/json"
                }

    error_log = None

    for model in models_to_try:
        try:
            logger.info(f"Trying model: {model} for AI generation..")

            payload =  {
                            "model": model,
                            "messages" : [{"role": "user","content": prompt}],
                            "temperature": 0.3
                        }

            async with httpx.AsyncClient(timeout=15.0) as client:
                response =  await client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)

            if response.status_code == 200:
                result = response.json()

                if "choices" not in result or not result["choices"]:
                    logger.warning(f"Model {model} returned an empty response choices array.")
                    continue
                
                content = result["choices"][0]["message"]["content"].strip()
                if not content:
                    logger.warning(f"Model {model} returned completely blank text string content.")
                    continue

                logger.info(f"Successfully generated grounded answer via model {model}.")
                return content
            
            else:
                logger.warning(f"Model {model} failed with HTTP status code {response.status_code}: {response.text}")
                continue

        except Exception as e:
            logger.error(f"Network error on RAG generation loop for model {model}: {str(e)}")
            error_log = e
            continue

    logger.error(f"All RAG generation models failed or encountered timeouts. Activating safe human fallback valve. Last error: {error_log}")
    return "I am sorry, our automated system is currently experiencing high load. A support specialist is reviewing your request."
            
