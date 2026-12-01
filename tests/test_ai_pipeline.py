import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.ai.classifier import classify_ticket
from app.retrieval.kb_search import search_kb
import numpy as np
#import json

#pytestmark = pytest.mark.asyncio
@pytest.mark.asyncio
@patch("httpx.AsyncClient.post", new_callable=AsyncMock)
async def test_classifier_robust_json_fallback(mock_post):
    def make_broken_response():
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
                                                "choices": [{
                                                                "message": {"content": "User Safety: safe. This message violates nothing"}
                                                            }]
                                           }
        return mock_response
    
    mock_post.side_effect = [make_broken_response(), make_broken_response()]

    result = await classify_ticket("Some descriptive Text")

    assert result["intent"] == "not_determined"
    assert result["department"] == "customer_support"
    assert result["confidence_score"] == 0.0

    assert mock_post.await_count == 2

class MockPoint:
    score = 0.95
    payload = {"id": "kb_1", "title": "Test Title", "content": "Test Content"}

class MockResponseFiltered:
    points = []

class MockResponseGlobal:
    points = [MockPoint()]

@patch("app.retrieval.kb_search.load_kb")
@patch("app.retrieval.kb_search.get_bi_encoder")
@patch("qdrant_client.QdrantClient.query_points")
def test_qdrant_search_filter_fallback(mock_qp, mock_enc, mock_kb):
    mock_kb.return_value = []
    mock_enc.return_value = MagicMock(encode=lambda q: np.array([0.1, 0.2, 0.3]))


    filtered = MockResponseFiltered()
    global_ = MockResponseGlobal()
    mock_qp.side_effect = [filtered, global_]

    results = search_kb("refund?", department_filter="non_matching_dept")

    # fallback recovered
    assert len(results) == 1
    assert results[0]["id"] == "kb_1"
    assert results[0]["score"] == 0.95
    # both responses used
    assert mock_qp.call_count == 2

    first, second = mock_qp.call_args_list
    assert first.kwargs.get("query_filter") is not None    # filtered call
    assert second.kwargs.get("query_filter") is None       # filter dropped
