"""
Tests for the FastAPI application.
"""
import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app import app

# Create test client
client = TestClient(app)


class TestHealthEndpoints:
    """Test health check endpoints."""

    def test_root(self):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_health(self):
        """Test health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestChatEndpoint:
    """Test the /chat endpoint."""

    def test_chat_success(self):
        """Test successful chat request."""
        payload = {
            "message": "Hello",
            "thread_id": "test_api_chat"
        }

        response = client.post("/chat", json=payload)
        assert response.status_code == 200

        data = response.json()
        assert "response" in data
        assert "thread_id" in data
        assert "message_count" in data
        assert data["thread_id"] == "test_api_chat"
        assert isinstance(data["response"], str)
        assert len(data["response"]) > 0

    def test_chat_missing_fields(self):
        """Test chat request with missing fields."""
        # Missing thread_id
        response = client.post("/chat", json={"message": "Hello"})
        assert response.status_code == 422  # Validation error

        # Missing message
        response = client.post("/chat", json={"thread_id": "test"})
        assert response.status_code == 422

        # Empty payload
        response = client.post("/chat", json={})
        assert response.status_code == 422

    def test_chat_maintains_context(self):
        """Test that chat maintains conversation context."""
        thread_id = "test_api_context"

        # First message
        payload1 = {
            "message": "My favorite number is 42",
            "thread_id": thread_id
        }
        response1 = client.post("/chat", json=payload1)
        assert response1.status_code == 200

        # Second message
        payload2 = {
            "message": "What's my favorite number?",
            "thread_id": thread_id
        }
        response2 = client.post("/chat", json=payload2)
        assert response2.status_code == 200

        data2 = response2.json()
        # Check if "42" appears in response
        assert "42" in data2["response"]


class TestHistoryEndpoint:
    """Test the /history endpoint."""

    def test_get_history(self):
        """Test getting conversation history."""
        thread_id = "test_api_history"

        # Send a message first
        client.post("/chat", json={
            "message": "Test message",
            "thread_id": thread_id
        })

        # Get history
        response = client.get(f"/history/{thread_id}")
        assert response.status_code == 200

        data = response.json()
        assert "thread_id" in data
        assert "messages" in data
        assert "message_count" in data
        assert data["thread_id"] == thread_id
        assert isinstance(data["messages"], list)

    def test_get_empty_history(self):
        """Test getting history for non-existent thread."""
        thread_id = "nonexistent_thread"

        response = client.get(f"/history/{thread_id}")
        assert response.status_code == 200

        data = response.json()
        assert data["message_count"] == 0
        assert len(data["messages"]) == 0

    def test_history_message_format(self):
        """Test that history messages have correct format."""
        thread_id = "test_api_format"

        # Send messages
        client.post("/chat", json={
            "message": "Hello",
            "thread_id": thread_id
        })

        # Get history
        response = client.get(f"/history/{thread_id}")
        data = response.json()

        # Check message format
        for msg in data["messages"]:
            assert "role" in msg
            assert "content" in msg
            assert msg["role"] in ["user", "assistant", "system"]
            assert isinstance(msg["content"], str)


class TestClearHistoryEndpoint:
    """Test the /history DELETE endpoint."""

    def test_clear_history(self):
        """Test clearing conversation history."""
        thread_id = "test_api_clear"

        # Send a message
        client.post("/chat", json={
            "message": "Test",
            "thread_id": thread_id
        })

        # Clear history
        response = client.delete(f"/history/{thread_id}")
        assert response.status_code == 200

        data = response.json()
        assert "message" in data
        assert "thread_id" in data
        assert data["thread_id"] == thread_id


class TestErrorHandling:
    """Test error handling."""

    def test_invalid_json(self):
        """Test handling of invalid JSON."""
        response = client.post(
            "/chat",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

    def test_wrong_method(self):
        """Test wrong HTTP method."""
        response = client.get("/chat")  # Should be POST
        assert response.status_code == 405  # Method not allowed


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
