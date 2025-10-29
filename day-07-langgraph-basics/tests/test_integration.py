"""
Integration tests for the full system.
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


class TestFullConversationFlow:
    """Test complete conversation flows."""

    def test_complete_conversation_cycle(self):
        """Test a complete conversation from start to finish."""
        thread_id = "test_integration_full"

        # Step 1: Start conversation
        response1 = client.post("/chat", json={
            "message": "Hi, I'm testing the system",
            "thread_id": thread_id
        })
        assert response1.status_code == 200
        data1 = response1.json()
        assert data1["message_count"] >= 2

        # Step 2: Continue conversation
        response2 = client.post("/chat", json={
            "message": "Can you help me?",
            "thread_id": thread_id
        })
        assert response2.status_code == 200
        data2 = response2.json()
        assert data2["message_count"] > data1["message_count"]

        # Step 3: Get history
        history_response = client.get(f"/history/{thread_id}")
        assert history_response.status_code == 200
        history = history_response.json()
        assert len(history["messages"]) >= 4  # At least 2 exchanges

        # Step 4: Clear history
        clear_response = client.delete(f"/history/{thread_id}")
        assert clear_response.status_code == 200

    def test_multiple_parallel_conversations(self):
        """Test multiple independent conversations."""
        threads = [
            "test_integration_parallel_1",
            "test_integration_parallel_2",
            "test_integration_parallel_3"
        ]

        # Start conversations in different threads
        for thread_id in threads:
            response = client.post("/chat", json={
                "message": f"Hello from {thread_id}",
                "thread_id": thread_id
            })
            assert response.status_code == 200

        # Verify each has independent history
        for thread_id in threads:
            history_response = client.get(f"/history/{thread_id}")
            history = history_response.json()
            assert thread_id in str(history["messages"])


class TestPersistence:
    """Test conversation persistence."""

    def test_conversation_persists_across_requests(self):
        """Test that conversation state persists."""
        thread_id = "test_integration_persist"

        # First request
        client.post("/chat", json={
            "message": "Remember: my code is 12345",
            "thread_id": thread_id
        })

        # Second request (should remember)
        response = client.post("/chat", json={
            "message": "What's my code?",
            "thread_id": thread_id
        })

        data = response.json()
        assert "12345" in data["response"]

    def test_history_accumulates(self):
        """Test that history grows with conversation."""
        thread_id = "test_integration_accumulate"

        messages = ["First", "Second", "Third"]

        for i, msg in enumerate(messages, 1):
            client.post("/chat", json={
                "message": msg,
                "thread_id": thread_id
            })

            # Check history grows
            history_response = client.get(f"/history/{thread_id}")
            history = history_response.json()
            assert history["message_count"] >= i * 2  # Each exchange has 2 messages


class TestContextAwareness:
    """Test chatbot's context awareness."""

    def test_remembers_information(self):
        """Test chatbot remembers information from earlier in conversation."""
        thread_id = "test_integration_remember"

        # Provide information
        client.post("/chat", json={
            "message": "My favorite programming language is Python",
            "thread_id": thread_id
        })

        # Ask about it
        response = client.post("/chat", json={
            "message": "What's my favorite programming language?",
            "thread_id": thread_id
        })

        data = response.json()
        assert "python" in data["response"].lower()

    def test_multi_turn_context(self):
        """Test multi-turn conversation maintains context."""
        thread_id = "test_integration_multi_turn"

        # Turn 1
        client.post("/chat", json={
            "message": "I'm planning a trip",
            "thread_id": thread_id
        })

        # Turn 2
        client.post("/chat", json={
            "message": "It's to Japan",
            "thread_id": thread_id
        })

        # Turn 3 - ask about trip
        response = client.post("/chat", json={
            "message": "Where am I planning to go?",
            "thread_id": thread_id
        })

        data = response.json()
        assert "japan" in data["response"].lower()


class TestErrorRecovery:
    """Test system recovers from errors."""

    def test_continues_after_error(self):
        """Test conversation continues after an error."""
        thread_id = "test_integration_error_recovery"

        # Normal message
        response1 = client.post("/chat", json={
            "message": "Hello",
            "thread_id": thread_id
        })
        assert response1.status_code == 200

        # Try to cause an error (very long message)
        very_long_message = "test " * 10000
        response2 = client.post("/chat", json={
            "message": very_long_message,
            "thread_id": thread_id
        })
        # Should still get a response (even if truncated)
        assert response2.status_code in [200, 500]

        # Continue conversation
        response3 = client.post("/chat", json={
            "message": "Can you still talk?",
            "thread_id": thread_id
        })
        assert response3.status_code == 200


class TestPerformance:
    """Basic performance tests."""

    def test_response_time(self):
        """Test that responses are reasonably fast."""
        import time

        thread_id = "test_integration_performance"

        start = time.time()
        response = client.post("/chat", json={
            "message": "Quick test",
            "thread_id": thread_id
        })
        end = time.time()

        assert response.status_code == 200
        # Should respond within reasonable time (adjust as needed)
        assert (end - start) < 30  # 30 seconds max

    def test_concurrent_requests(self):
        """Test handling multiple requests."""
        import concurrent.futures

        def send_request(i):
            return client.post("/chat", json={
                "message": f"Message {i}",
                "thread_id": f"test_integration_concurrent_{i}"
            })

        # Send 5 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(send_request, i) for i in range(5)]
            results = [f.result() for f in futures]

        # All should succeed
        assert all(r.status_code == 200 for r in results)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
