import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
import json
from datetime import datetime
import os

# Set a dummy bearer token for testing
os.environ["API_BEARER_TOKEN"] = "test_token"

from sample_postgres_agent import app

# Use a test client for the FastAPI app
client = TestClient(app)

# This is a sample conversation history that mimics what the database would return.
# The 'message' field is a JSON string, which is the core of the bug.
SAMPLE_HISTORY = [
    {
        "id": "1",
        "created_at": datetime.now().isoformat(),
        "session_id": "test_session",
        "message": json.dumps({"type": "human", "content": "Hello"})
    }
]

# A sample request body
SAMPLE_REQUEST = {
    "query": "What is the weather like?",
    "user_id": "test_user",
    "request_id": "test_request",
    "session_id": "test_session"
}

# Test case to verify the fix
@pytest.mark.asyncio
@patch('sample_postgres_agent.db_pool', new_callable=AsyncMock)
async def test_sample_postgres_agent_with_json_message(mock_db_pool):
    """
    Tests that the endpoint correctly processes conversation history
    when the 'message' field is a JSON string. This test will fail
    if the JSON string is not properly parsed.
    """
    # Arrange: Mock the database functions to avoid actual DB calls
    with patch('sample_postgres_agent.fetch_conversation_history', new_callable=AsyncMock) as mock_fetch, \
         patch('sample_postgres_agent.store_message', new_callable=AsyncMock) as mock_store:

        mock_fetch.return_value = SAMPLE_HISTORY

        # Act: Make a POST request to the endpoint
        headers = {"Authorization": "Bearer test_token"}
        response = client.post("/api/sample-postgres-agent", json=SAMPLE_REQUEST, headers=headers)

        # Assert: Check that the request was successful
        assert response.status_code == 200
        assert response.json() == {"success": True}

        # Assert that the conversation history was fetched for the correct session
        mock_fetch.assert_called_once_with("test_session")

        # Assert that both the user's message and the agent's response were stored
        assert mock_store.call_count == 2