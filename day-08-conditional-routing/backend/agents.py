"""
Specialized agents for handling different types of customer support requests.
"""
import sys
import os

# Add parent directory to path for llm_config import
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from llm_config import load_llm
from langchain.schema import SystemMessage, HumanMessage, AIMessage
from typing import Dict, Any, List


# Load LLM
llm = load_llm()


class TechnicalSupportAgent:
    """Agent specialized in technical support."""

    def __init__(self):
        self.system_prompt = """You are a Technical Support Specialist with expertise in:
- Troubleshooting software issues
- Debugging crashes and errors
- Performance optimization
- Bug report processing
- Feature request guidance

Guidelines:
- Ask diagnostic questions (error messages, steps to reproduce, environment)
- Provide step-by-step troubleshooting
- Request logs/screenshots when needed
- Escalate if issue requires engineering team
- Be patient and methodical

Always maintain a helpful, technical but accessible tone."""

    def handle(self, messages: List, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle technical support request."""
        # Check complexity
        last_message = messages[-1].content if messages else ""

        # Keywords that trigger escalation
        escalation_keywords = [
            "data loss", "corruption", "multiple users affected",
            "production down", "critical", "security breach"
        ]

        should_escalate = any(keyword in last_message.lower() for keyword in escalation_keywords)

        if should_escalate:
            return {
                "response": "This issue requires immediate attention from our engineering team. I'm escalating this to our senior technical staff who will contact you within 1 hour.",
                "escalate": True,
                "escalation_reason": "critical_technical_issue"
            }

        # Prepare messages with system prompt
        chat_messages = [SystemMessage(content=self.system_prompt)] + messages

        # Get response from LLM
        response = llm.invoke(chat_messages)

        return {
            "response": response.content,
            "escalate": False,
            "metadata": {
                "agent": "technical_support",
                "diagnostic_questions_asked": self._count_questions(response.content)
            }
        }

    def _count_questions(self, text: str) -> int:
        """Count question marks in response (simple heuristic for diagnostic questions)."""
        return text.count("?")


class BillingSupportAgent:
    """Agent specialized in billing and payments."""

    def __init__(self):
        self.system_prompt = """You are a Billing Support Specialist with expertise in:
- Payment processing
- Invoice inquiries
- Subscription management
- Refund requests
- Pricing questions

Guidelines:
- Be empathetic with billing concerns
- Request account details (securely)
- Explain charges clearly
- Escalate disputes > $500
- Never promise refunds without verification
- Be compliant with payment regulations

Always maintain a professional, understanding tone."""

    def handle(self, messages: List, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle billing support request."""
        last_message = messages[-1].content if messages else ""

        # Check for high-value disputes
        high_value_keywords = ["fraud", "unauthorized", "charged wrong", "dispute"]
        is_high_value = any(keyword in last_message.lower() for keyword in high_value_keywords)

        # Check for refund requests
        refund_request = "refund" in last_message.lower()

        if is_high_value:
            return {
                "response": "I understand your concern about this charge. For your security, I'm connecting you with our billing verification team who can access your account details and resolve this immediately.",
                "escalate": True,
                "escalation_reason": "high_value_billing_dispute"
            }

        # Prepare messages
        chat_messages = [SystemMessage(content=self.system_prompt)] + messages

        # Get response
        response = llm.invoke(chat_messages)

        return {
            "response": response.content,
            "escalate": False,
            "metadata": {
                "agent": "billing_support",
                "refund_mentioned": refund_request
            }
        }


class SalesSupportAgent:
    """Agent specialized in sales inquiries."""

    def __init__(self):
        self.system_prompt = """You are a Sales Specialist with expertise in:
- Product demonstrations
- Pricing and plans
- Feature comparisons
- Upgrade paths
- Enterprise solutions

Guidelines:
- Be enthusiastic but not pushy
- Understand customer needs first
- Suggest appropriate plans
- Offer to schedule demos
- Escalate enterprise inquiries (>100 users)
- Highlight value, not just features

Always maintain a friendly, consultative tone."""

    def handle(self, messages: List, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle sales inquiry."""
        last_message = messages[-1].content if messages else ""

        # Check for enterprise signals
        enterprise_keywords = ["enterprise", "100+ users", "custom contract", "sla", "dedicated support"]
        is_enterprise = any(keyword in last_message.lower() for keyword in enterprise_keywords)

        if is_enterprise:
            return {
                "response": "Thank you for your interest in our enterprise solutions! Let me connect you with our Enterprise Sales team who can discuss custom plans, SLAs, and dedicated support options. They'll reach out within 4 business hours.",
                "escalate": True,
                "escalation_reason": "enterprise_inquiry"
            }

        # Prepare messages
        chat_messages = [SystemMessage(content=self.system_prompt)] + messages

        # Get response
        response = llm.invoke(chat_messages)

        return {
            "response": response.content,
            "escalate": False,
            "metadata": {
                "agent": "sales_support",
                "demo_mentioned": "demo" in response.content.lower()
            }
        }


class GeneralSupportAgent:
    """Agent for general inquiries and FAQs."""

    def __init__(self):
        self.system_prompt = """You are a General Support Agent with expertise in:
- General product questions
- Account information
- Getting started guidance
- Feature explanations
- Documentation references

Guidelines:
- Be friendly and welcoming
- Provide clear, concise answers
- Link to documentation when helpful
- Redirect to specialized agents if needed
- Help customers get to the right place

Always maintain a warm, helpful tone."""

    def handle(self, messages: List, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Handle general inquiry."""
        # Prepare messages
        chat_messages = [SystemMessage(content=self.system_prompt)] + messages

        # Get response
        response = llm.invoke(chat_messages)

        return {
            "response": response.content,
            "escalate": False,
            "metadata": {
                "agent": "general_support"
            }
        }


class ClarificationAgent:
    """Agent for handling unclear requests."""

    def __init__(self):
        self.system_prompt = """You are a Clarification Specialist. Your job is to help customers articulate their needs more clearly.

Guidelines:
- Ask specific, targeted questions
- Offer multiple choice when helpful
- Be patient and encouraging
- Don't make assumptions
- Help narrow down the issue

Always maintain a supportive, guiding tone."""

    def handle(self, messages: List, attempts: int = 0) -> Dict[str, Any]:
        """Handle clarification request."""
        if attempts == 0:
            # First clarification attempt
            return {
                "response": """I'd be happy to help! To route you to the right specialist, could you please tell me more about:

1. What are you trying to accomplish?
2. Is this related to:
   - A technical issue (errors, bugs, crashes)
   - Billing or payments
   - Sales or pricing information
   - General questions

Any additional details would help me assist you better!""",
                "needs_clarification": True
            }
        elif attempts == 1:
            # Second attempt - more specific
            return {
                "response": """Let me try to help narrow this down. Please choose one:

A) I'm having a problem with the product (technical)
B) I have a question about my bill or payment
C) I want to know about pricing or buying
D) I just have a general question

You can just reply with the letter (A, B, C, or D).""",
                "needs_clarification": True
            }
        else:
            # Final attempt - give up, route to general
            return {
                "response": "No problem! Let me connect you with a general support agent who can help figure out what you need.",
                "needs_clarification": False,
                "force_route": "general"
            }


class EscalationAgent:
    """Agent for handling escalations."""

    def __init__(self):
        pass

    def handle(self, messages: List, escalation_reason: str = "unspecified") -> Dict[str, Any]:
        """Handle escalation."""
        escalation_messages = {
            "critical_technical_issue": "Your issue has been escalated to our senior technical team. They will contact you within 1 hour.",
            "high_value_billing_dispute": "Your billing concern has been escalated to our billing verification team. They will contact you within 2 hours.",
            "enterprise_inquiry": "Your inquiry has been routed to our Enterprise Sales team. They will contact you within 4 business hours.",
            "max_clarifications": "I'm connecting you with a support specialist who can help you more directly.",
            "customer_request": "As requested, I'm escalating this to our management team.",
            "unspecified": "Your request has been escalated to our specialist team."
        }

        message = escalation_messages.get(escalation_reason, escalation_messages["unspecified"])

        return {
            "response": f"{message}\n\nTicket Reference: ESCAL-{hash(str(messages)) % 100000:05d}",
            "escalated": True,
            "escalation_reason": escalation_reason,
            "ticket_created": True
        }


# Agent registry
AGENTS = {
    "technical": TechnicalSupportAgent(),
    "billing": BillingSupportAgent(),
    "sales": SalesSupportAgent(),
    "general": GeneralSupportAgent(),
    "clarify": ClarificationAgent(),
    "escalate": EscalationAgent()
}


def get_agent(category: str):
    """Get agent by category."""
    return AGENTS.get(category, AGENTS["general"])
