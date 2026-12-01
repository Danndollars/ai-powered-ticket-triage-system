from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.exceptions import (AIServiceError, RetrievalError, ClassificationError)

async def ai_service_exception_handler(request: Request, exc: AIServiceError):
    return JSONResponse(status_code=500, content={"error":"AI_SERVICE_ERROR", "detail": exc.detail})  

async def retrieval_error_exception_handler(request: Request, exc: RetrievalError):
    return JSONResponse(status_code=500, content={"error":"RETRIEVAL_ERROR", "detail": exc.detail})

async def classification_error_exception_handler(request: Request, exc: ClassificationError):
    return JSONResponse(status_code=500, content={"error":"CLASSIFICATION_ERROR", "detail": exc.detail})
