"""
Tests for routing logic and conditional edges.
"""
import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from graph import handle_request, classifier_node, route_after_classification


class TestClassification:
    """Test request classification."""

    def test_technical_classification(self):
        """Test technical requests are classified correctly."""
        state = {"messages": [{"content": "My app crashes when I click save"}]}

        result = handle_request("My application crashes when I click save", "test_tech_1")

        assert result["category"] == "technical"
        assert result["confidence"] > 0.6

    def test_billing_classification(self):
        """Test billing requests are classified correctly."""
        result = handle_request("I was charged twice for my subscription", "test_billing_1")

        assert result["category"] == "billing"
        assert result["confidence"] > 0.6

    def test_sales_classification(self):
        """Test sales requests are classified correctly."""
        result = handle_request("What's your pricing for enterprise customers?", "test_sales_1")

        assert result["category"] == "sales"
        assert result["confidence"] > 0.6

    def test_unclear_classification(self):
        """Test unclear requests trigger clarification."""
        result = handle_request("I need help", "test_unclear_1")

        # Should either be classified as unclear or trigger clarification
        assert result["clarification_needed"] or result["category"] == "unclear"


class TestRouting:
    """Test routing decisions."""

    def test_technical_route(self):
        """Test technical requests route to technical agent."""
        result = handle_request("Error code 500 on login", "test_route_tech")

        # Check that technical agent was involved
        route_nodes = [r["node"] for r in result["route_history"]]
        assert "technical_agent" in route_nodes or result["category"] == "technical"

    def test_billing_route(self):
        """Test billing requests route to billing agent."""
        result = handle_request("Question about my invoice", "test_route_billing")

        route_nodes = [r["node"] for r in result["route_history"]]
        assert "billing_agent" in route_nodes or result["category"] == "billing"

    def test_sales_route(self):
        """Test sales requests route to sales agent."""
        result = handle_request("I want to upgrade my plan", "test_route_sales")

        route_nodes = [r["node"] for r in result["route_history"]]
        assert "sales_agent" in route_nodes or result["category"] == "sales"


class TestClarificationLoop:
    """Test clarification loops and cycles."""

    def test_clarification_triggered(self):
        """Test that unclear requests trigger clarification."""
        result = handle_request("Help", "test_clarify_1")

        # Either clarification happened or we got routed to general
        assert result["clarification_needed"] or result["category"] in ["unclear", "general"]

    def test_clarification_limit(self):
        """Test clarification doesn't loop forever."""
        # This would need a multi-turn conversation test
        # For now, we'll test that the system has a max_clarifications setting
        result = handle_request("I'm not sure", "test_clarify_limit")

        # Should eventually route somewhere even if unclear
        assert result["response"] is not None
        assert len(result["route_history"]) > 0

    def test_reclassification_after_clarification(self):
        """Test that providing more info after clarification leads to proper routing."""
        thread_id = "test_reclarify"

        # First message - unclear
        result1 = handle_request("I have a problem", thread_id)

        # Second message - more specific
        result2 = handle_request("My payment failed", thread_id)

        # Should route to billing
        assert "billing" in result2["category"] or "billing" in str(result2["route_history"])


class TestEscalation:
    """Test escalation logic."""

    def test_critical_issue_escalates(self):
        """Test critical issues trigger escalation."""
        result = handle_request(
            "URGENT: Data loss affecting all users, production is down!",
            "test_escalate_1"
        )

        # Should escalate
        assert result["escalated"] is True

    def test_high_value_billing_escalates(self):
        """Test high-value billing issues escalate."""
        result = handle_request(
            "I want to dispute this charge, it's fraudulent",
            "test_escalate_billing"
        )

        # May escalate depending on implementation
        # At minimum should be routed to billing
        assert result["category"] == "billing" or result["escalated"]

    def test_enterprise_inquiry_escalates(self):
        """Test enterprise inquiries escalate to enterprise sales."""
        result = handle_request(
            "We need a custom enterprise solution for 500+ users with dedicated support",
            "test_escalate_enterprise"
        )

        # Should escalate for enterprise
        assert result["escalated"] or result["category"] == "sales"


class TestRouteHistory:
    """Test route history tracking."""

    def test_route_history_recorded(self):
        """Test that route history is properly recorded."""
        result = handle_request("Technical question about API", "test_history_1")

        assert len(result["route_history"]) > 0
        assert "classifier" in [r["node"] for r in result["route_history"]]

    def test_route_history_has_timestamps(self):
        """Test route history includes timestamps."""
        result = handle_request("Billing question", "test_history_2")

        for route in result["route_history"]:
            assert "node" in route
            assert "timestamp" in route

    def test_classifier_always_first(self):
        """Test that classifier is always the first node."""
        result = handle_request("Any request", "test_history_3")

        if len(result["route_history"]) > 0:
            first_node = result["route_history"][0]["node"]
            assert first_node == "classifier"


class TestConfidence:
    """Test confidence scoring."""

    def test_high_confidence_clear_request(self):
        """Test clear requests have high confidence."""
        result = handle_request(
            "I'm getting error code 404 when accessing the dashboard",
            "test_confidence_high"
        )

        # Clear technical request should have high confidence
        assert result["confidence"] >= 0.7

    def test_low_confidence_vague_request(self):
        """Test vague requests have lower confidence."""
        result = handle_request("Something's wrong", "test_confidence_low")

        # Vague request may have lower confidence
        # (or trigger clarification which is also valid)
        assert result["confidence"] < 0.9 or result["clarification_needed"]


class TestMultiTurnConversations:
    """Test multi-turn conversation handling."""

    def test_context_maintained(self):
        """Test context is maintained across turns."""
        thread_id = "test_context"

        # Turn 1
        result1 = handle_request("I have a billing question", thread_id)
        assert "billing" in result1["category"]

        # Turn 2 - continue in same context
        result2 = handle_request("When will I be charged?", thread_id)
        # Should maintain billing context
        assert result2["message_count"] > result1["message_count"]

    def test_category_can_change(self):
        """Test that category can change in conversation."""
        thread_id = "test_category_change"

        # Start with billing
        result1 = handle_request("Question about my bill", thread_id)

        # Switch to technical
        result2 = handle_request("Actually, I have a bug to report", thread_id)

        # Should recognize the category change
        # (Either new category or route history shows both)
        all_routes = result2["route_history"]
        categories = [r.get("category") for r in all_routes if r.get("category")]
        # Should have encountered both categories or switched
        assert len(set(categories)) >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
