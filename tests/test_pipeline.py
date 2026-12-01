import pytest
from unittest import AsyncMock, MagicMock, patch
from app.ai.classifier import classify_ticket
import json

pytestmark = pytest.mark.asyncio

def mock_success_response():
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"choices": [{"message":{"content": "To fix your router do this..."}}]}
    return mock_response

@patch("httpx.AsyncClient.post", new_callable=AsyncMock)
async def test_ai_classifier_pipeline(mock_post):
    mock_post.side_effect = mock_success_response()
    result = await classify_ticket("My router is not working")

    assert result["intent"] == "complaint"
    assert result["department"] == "customer_support"
    assert result["confidence_score"] == 0.0

    assert mock_post.await_count == 2





