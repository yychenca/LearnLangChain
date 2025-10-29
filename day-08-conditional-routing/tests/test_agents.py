"""
Tests for specialized agent implementations.
"""
import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from agents import (
    TechnicalSupportAgent,
    BillingSupportAgent,
    SalesSupportAgent,
    GeneralSupportAgent,
    ClarificationAgent,
    EscalationAgent,
    get_agent
)
from langchain.schema import HumanMessage, AIMessage


class TestTechnicalAgent:
    """Test technical support agent."""

    def test_technical_agent_response(self):
        """Test technical agent provides helpful response."""
        agent = TechnicalSupportAgent()

        messages = [HumanMessage(content="My app freezes when I upload large files")]

        result = agent.handle(messages)

        assert "response" in result
        assert len(result["response"]) > 0
        assert result["escalate"] == False

    def test_technical_agent_escalates_critical(self):
        """Test technical agent escalates critical issues."""
        agent = TechnicalSupportAgent()

        messages = [HumanMessage(content="Data loss! Multiple users affected!")]

        result = agent.handle(messages)

        assert result["escalate"] == True
        assert "escalation_reason" in result

    def test_technical_agent_asks_diagnostic_questions(self):
        """Test technical agent asks diagnostic questions."""
        agent = TechnicalSupportAgent()

        messages = [HumanMessage(content="I'm getting an error")]

        result = agent.handle(messages)

        # Should ask questions
        assert "?" in result["response"] or "question" in result["response"].lower()


class TestBillingAgent:
    """Test billing support agent."""

    def test_billing_agent_response(self):
        """Test billing agent provides helpful response."""
        agent = BillingSupportAgent()

        messages = [HumanMessage(content="When will my subscription renew?")]

        result = agent.handle(messages)

        assert "response" in result
        assert len(result["response"]) > 0
        assert result["escalate"] == False

    def test_billing_agent_escalates_disputes(self):
        """Test billing agent escalates disputes."""
        agent = BillingSupportAgent()

        messages = [HumanMessage(content="This charge is fraudulent, I want to dispute it")]

        result = agent.handle(messages)

        assert result["escalate"] == True

    def test_billing_agent_handles_refund_requests(self):
        """Test billing agent handles refund requests."""
        agent = BillingSupportAgent()

        messages = [HumanMessage(content="I'd like a refund for my last payment")]

        result = agent.handle(messages)

        assert "response" in result
        # Should mention refund process
        assert "refund" in result["response"].lower() or "refund_mentioned" in result.get("metadata", {})


class TestSalesAgent:
    """Test sales support agent."""

    def test_sales_agent_response(self):
        """Test sales agent provides helpful response."""
        agent = SalesSupportAgent()

        messages = [HumanMessage(content="What are your pricing plans?")]

        result = agent.handle(messages)

        assert "response" in result
        assert len(result["response"]) > 0

    def test_sales_agent_escalates_enterprise(self):
        """Test sales agent escalates enterprise inquiries."""
        agent = SalesSupportAgent()

        messages = [HumanMessage(content="We need an enterprise solution for 200 users")]

        result = agent.handle(messages)

        assert result["escalate"] == True
        assert "enterprise" in result["escalation_reason"]

    def test_sales_agent_offers_demo(self):
        """Test sales agent can offer demos."""
        agent = SalesSupportAgent()

        messages = [HumanMessage(content="Can you show me how your product works?")]

        result = agent.handle(messages)

        # Should mention demo or similar
        response_lower = result["response"].lower()
        assert any(keyword in response_lower for keyword in ["demo", "demonstration", "show", "present"])


class TestGeneralAgent:
    """Test general support agent."""

    def test_general_agent_response(self):
        """Test general agent provides helpful response."""
        agent = GeneralSupportAgent()

        messages = [HumanMessage(content="How do I reset my password?")]

        result = agent.handle(messages)

        assert "response" in result
        assert len(result["response"]) > 0
        assert result["escalate"] == False

    def test_general_agent_handles_faqs(self):
        """Test general agent handles FAQ-type questions."""
        agent = GeneralSupportAgent()

        messages = [HumanMessage(content="What are your business hours?")]

        result = agent.handle(messages)

        assert "response" in result
        # Should provide helpful information
        assert len(result["response"]) > 20


class TestClarificationAgent:
    """Test clarification agent."""

    def test_first_clarification(self):
        """Test first clarification attempt."""
        agent = ClarificationAgent()

        messages = [HumanMessage(content="I need help")]

        result = agent.handle(messages, attempts=0)

        assert result["needs_clarification"] == True
        assert "?" in result["response"]

    def test_second_clarification(self):
        """Test second clarification attempt."""
        agent = ClarificationAgent()

        messages = [HumanMessage(content="Still not sure")]

        result = agent.handle(messages, attempts=1)

        assert result["needs_clarification"] == True
        # Should offer options
        assert any(letter in result["response"] for letter in ["A)", "B)", "C)", "D)"])

    def test_third_clarification_gives_up(self):
        """Test third clarification gives up."""
        agent = ClarificationAgent()

        messages = [HumanMessage(content="I don't know")]

        result = agent.handle(messages, attempts=2)

        assert result["needs_clarification"] == False
        assert result.get("force_route") == "general"


class TestEscalationAgent:
    """Test escalation agent."""

    def test_escalation_creates_ticket(self):
        """Test escalation creates ticket reference."""
        agent = EscalationAgent()

        messages = [HumanMessage(content="Critical issue")]

        result = agent.handle(messages, "critical_technical_issue")

        assert result["escalated"] == True
        assert result["ticket_created"] == True
        assert "ESCAL-" in result["response"]

    def test_escalation_reason_in_message(self):
        """Test escalation reason is communicated."""
        agent = EscalationAgent()

        messages = [HumanMessage(content="Enterprise inquiry")]

        result = agent.handle(messages, "enterprise_inquiry")

        assert "enterprise" in result["response"].lower()


class TestAgentRegistry:
    """Test agent registry and retrieval."""

    def test_get_technical_agent(self):
        """Test getting technical agent."""
        agent = get_agent("technical")
        assert isinstance(agent, TechnicalSupportAgent)

    def test_get_billing_agent(self):
        """Test getting billing agent."""
        agent = get_agent("billing")
        assert isinstance(agent, BillingSupportAgent)

    def test_get_sales_agent(self):
        """Test getting sales agent."""
        agent = get_agent("sales")
        assert isinstance(agent, SalesSupportAgent)

    def test_get_general_agent(self):
        """Test getting general agent."""
        agent = get_agent("general")
        assert isinstance(agent, GeneralSupportAgent)

    def test_get_unknown_returns_general(self):
        """Test unknown category returns general agent."""
        agent = get_agent("unknown_category")
        assert isinstance(agent, GeneralSupportAgent)


class TestAgentConsistency:
    """Test agent behavior consistency."""

    def test_all_agents_return_response(self):
        """Test all agents return a response field."""
        agents = [
            TechnicalSupportAgent(),
            BillingSupportAgent(),
            SalesSupportAgent(),
            GeneralSupportAgent()
        ]

        messages = [HumanMessage(content="Test message")]

        for agent in agents:
            result = agent.handle(messages)
            assert "response" in result
            assert isinstance(result["response"], str)
            assert len(result["response"]) > 0

    def test_all_agents_have_escalate_field(self):
        """Test all agents return escalate field."""
        agents = [
            TechnicalSupportAgent(),
            BillingSupportAgent(),
            SalesSupportAgent(),
            GeneralSupportAgent()
        ]

        messages = [HumanMessage(content="Normal request")]

        for agent in agents:
            result = agent.handle(messages)
            assert "escalate" in result
            assert isinstance(result["escalate"], bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
