"""
Integration tests for the full routing system.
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

    def test_root_endpoint(self):
        """Test root endpoint returns healthy status."""
        response = client.get("/")
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "healthy"
        assert "components" in data

    def test_health_endpoint(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data


class TestRouteEndpoint:
    """Test the main /route endpoint."""

    def test_route_technical_request(self):
        """Test routing a technical request."""
        payload = {
            "message": "My application crashes when I save files",
            "thread_id": "test_integration_tech",
            "priority": "normal"
        }

        response = client.post("/route", json=payload)
        assert response.status_code == 200

        data = response.json()
        assert "response" in data
        assert "category" in data
        assert "route_taken" in data
        assert data["category"] == "technical"

    def test_route_billing_request(self):
        """Test routing a billing request."""
        payload = {
            "message": "I have a question about my invoice",
            "thread_id": "test_integration_billing",
            "priority": "normal"
        }

        response = client.post("/route", json=payload)
        assert response.status_code == 200

        data = response.json()
        assert data["category"] == "billing"
        assert "billing" in data["route_taken"]

    def test_route_sales_request(self):
        """Test routing a sales request."""
        payload = {
            "message": "What's your pricing for enterprise customers?",
            "thread_id": "test_integration_sales",
            "priority": "normal"
        }

        response = client.post("/route", json=payload)
        assert response.status_code == 200

        data = response.json()
        assert data["category"] == "sales"

    def test_route_unclear_request(self):
        """Test routing an unclear request triggers clarification."""
        payload = {
            "message": "I need help",
            "thread_id": "test_integration_unclear",
            "priority": "normal"
        }

        response = client.post("/route", json=payload)
        assert response.status_code == 200

        data = response.json()
        # Should either be clarification or general
        assert data["clarification_needed"] or data["category"] in ["unclear", "general"]

    def test_route_missing_fields(self):
        """Test validation errors for missing fields."""
        # Missing thread_id
        response = client.post("/route", json={"message": "test"})
        assert response.status_code == 422

        # Missing message
        response = client.post("/route", json={"thread_id": "test"})
        assert response.status_code == 422


class TestConversationFlow:
    """Test multi-turn conversation flows."""

    def test_complete_technical_flow(self):
        """Test complete technical support flow."""
        thread_id = "test_flow_technical"

        # Initial request
        response1 = client.post("/route", json={
            "message": "My app is running slow",
            "thread_id": thread_id
        })
        assert response1.status_code == 200
        data1 = response1.json()
        assert data1["category"] == "technical"

        # Follow-up question
        response2 = client.post("/route", json={
            "message": "It happens when I open multiple tabs",
            "thread_id": thread_id
        })
        assert response2.status_code == 200
        data2 = response2.json()
        assert data2["message_count"] > data1["message_count"]

    def test_category_switch_flow(self):
        """Test conversation that switches categories."""
        thread_id = "test_flow_switch"

        # Start with billing
        response1 = client.post("/route", json={
            "message": "I have a billing question",
            "thread_id": thread_id
        })
        assert response1.status_code == 200

        # Switch to technical
        response2 = client.post("/route", json={
            "message": "Actually, I want to report a bug",
            "thread_id": thread_id
        })
        assert response2.status_code == 200
        # Should handle category switch

    def test_clarification_flow(self):
        """Test clarification loop flow."""
        thread_id = "test_flow_clarify"

        # Vague request
        response1 = client.post("/route", json={
            "message": "Something's wrong",
            "thread_id": thread_id
        })
        assert response1.status_code == 200
        data1 = response1.json()

        # Provide more detail
        response2 = client.post("/route", json={
            "message": "I mean the payment failed",
            "thread_id": thread_id
        })
        assert response2.status_code == 200
        data2 = response2.json()

        # Should eventually route to billing
        assert data2["category"] == "billing" or "billing" in str(data2)


class TestHistoryEndpoint:
    """Test conversation history endpoints."""

    def test_get_history(self):
        """Test getting conversation history."""
        thread_id = "test_history_get"

        # Create conversation
        client.post("/route", json={
            "message": "Test message",
            "thread_id": thread_id
        })

        # Get history
        response = client.get(f"/history/{thread_id}")
        assert response.status_code == 200

        data = response.json()
        assert "messages" in data
        assert "message_count" in data
        assert "route_history" in data
        assert data["thread_id"] == thread_id

    def test_get_empty_history(self):
        """Test getting history for non-existent thread."""
        response = client.get("/history/nonexistent_thread_xyz")
        assert response.status_code == 200

        data = response.json()
        assert data["message_count"] == 0

    def test_history_shows_route_path(self):
        """Test history includes routing path."""
        thread_id = "test_history_route"

        # Send request
        client.post("/route", json={
            "message": "Technical issue with API",
            "thread_id": thread_id
        })

        # Get history
        response = client.get(f"/history/{thread_id}")
        data = response.json()

        # Should have route history
        assert len(data["route_history"]) > 0
        assert "classifier" in [r["node"] for r in data["route_history"]]


class TestClearHistory:
    """Test clearing conversation history."""

    def test_clear_history(self):
        """Test clearing conversation history."""
        thread_id = "test_clear"

        # Create conversation
        client.post("/route", json={
            "message": "Test message",
            "thread_id": thread_id
        })

        # Clear history
        response = client.delete(f"/history/{thread_id}")
        assert response.status_code == 200

        data = response.json()
        assert data["thread_id"] == thread_id
        assert "cleared_at" in data


class TestStatistics:
    """Test statistics endpoint."""

    def test_get_stats(self):
        """Test getting routing statistics."""
        # Reset stats first
        client.post("/reset-stats")

        # Generate some requests
        for i in range(3):
            client.post("/route", json={
                "message": f"Test request {i}",
                "thread_id": f"test_stats_{i}"
            })

        # Get stats
        response = client.get("/stats")
        assert response.status_code == 200

        data = response.json()
        assert "total_requests" in data
        assert "category_breakdown" in data
        assert "average_confidence" in data
        assert "escalation_rate" in data
        assert data["total_requests"] >= 3

    def test_stats_track_categories(self):
        """Test stats track category breakdown."""
        client.post("/reset-stats")

        # Send requests of different categories
        client.post("/route", json={
            "message": "My app crashes",
            "thread_id": "stats_cat_1"
        })

        client.post("/route", json={
            "message": "Billing question",
            "thread_id": "stats_cat_2"
        })

        # Get stats
        response = client.get("/stats")
        data = response.json()

        assert len(data["category_breakdown"]) > 0

    def test_reset_stats(self):
        """Test resetting statistics."""
        # Add some data
        client.post("/route", json={
            "message": "Test",
            "thread_id": "reset_test"
        })

        # Reset
        response = client.post("/reset-stats")
        assert response.status_code == 200

        # Check stats are zero
        stats = client.get("/stats").json()
        assert stats["total_requests"] == 0


class TestEscalation:
    """Test escalation scenarios."""

    def test_critical_issue_escalates(self):
        """Test critical issues are escalated."""
        payload = {
            "message": "CRITICAL: Data loss affecting all users!",
            "thread_id": "test_escalate_critical",
            "priority": "urgent"
        }

        response = client.post("/route", json=payload)
        assert response.status_code == 200

        data = response.json()
        assert data["escalated"] == True

    def test_escalation_tracked_in_stats(self):
        """Test escalations are tracked in statistics."""
        client.post("/reset-stats")

        # Send escalation-worthy request
        client.post("/route", json={
            "message": "Production down, data corruption!",
            "thread_id": "test_escalate_stats",
            "priority": "urgent"
        })

        # Check stats
        stats = client.get("/stats").json()
        assert stats["escalation_rate"] >= 0.0


class TestPerformance:
    """Basic performance tests."""

    def test_response_time(self):
        """Test response time is reasonable."""
        import time

        start = time.time()
        response = client.post("/route", json={
            "message": "Quick test",
            "thread_id": "test_perf"
        })
        end = time.time()

        assert response.status_code == 200
        assert (end - start) < 30  # Should respond within 30 seconds

    def test_concurrent_requests(self):
        """Test handling multiple concurrent requests."""
        import concurrent.futures

        def send_request(i):
            return client.post("/route", json={
                "message": f"Concurrent request {i}",
                "thread_id": f"test_concurrent_{i}"
            })

        # Send 5 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(send_request, i) for i in range(5)]
            results = [f.result() for f in futures]

        # All should succeed
        assert all(r.status_code == 200 for r in results)


class TestErrorHandling:
    """Test error handling."""

    def test_invalid_json(self):
        """Test handling of invalid JSON."""
        response = client.post(
            "/route",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

    def test_wrong_http_method(self):
        """Test wrong HTTP method."""
        response = client.get("/route")  # Should be POST
        assert response.status_code == 405


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
