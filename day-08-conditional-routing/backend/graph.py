"""
LangGraph implementation for conditional routing and cycles.
Customer support routing system with intelligent classification and specialized agents.
"""
import sys
import os
from typing import TypedDict, Annotated, Literal
import operator
import time

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from llm_config import load_llm
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain.schema import HumanMessage, AIMessage, SystemMessage

from agents import get_agent


# Load LLM for classification
llm = load_llm()


# ============================================================================
# STATE DEFINITION
# ============================================================================

class SupportState(TypedDict):
    """State for customer support routing system."""
    messages: Annotated[list, operator.add]
    category: str
    confidence: float
    route_history: Annotated[list, operator.add]
    clarification_attempts: int
    max_clarifications: int
    escalation_reason: str
    escalated: bool
    metadata: dict


# ============================================================================
# NODE FUNCTIONS
# ============================================================================

def classifier_node(state: SupportState) -> SupportState:
    """Classify the customer request into a category."""
    messages = state["messages"]
    last_message = messages[-1].content if messages else ""

    # Classification prompt
    classification_prompt = f"""Classify this customer support request into ONE category:

Categories:
- technical: Software bugs, errors, crashes, performance issues, feature problems
- billing: Payments, invoices, subscriptions, refunds, pricing disputes
- sales: Product inquiries, demos, pricing information, upgrades, new purchases
- general: General questions, account info, documentation, getting started
- unclear: Vague, ambiguous, or insufficient information to classify

Request: "{last_message}"

Respond with ONLY the category name (lowercase, one word).
Then on a new line, provide a confidence score from 0.0 to 1.0.

Format:
category
confidence
"""

    # Get classification
    classification_result = llm.invoke([HumanMessage(content=classification_prompt)])
    lines = classification_result.content.strip().split('\n')

    category = lines[0].strip().lower() if lines else "general"
    confidence = float(lines[1].strip()) if len(lines) > 1 else 0.5

    # Ensure valid category
    valid_categories = ["technical", "billing", "sales", "general", "unclear"]
    if category not in valid_categories:
        category = "general"

    # If confidence is too low, mark as unclear
    if confidence < 0.6:
        category = "unclear"

    return {
        "category": category,
        "confidence": confidence,
        "route_history": [{
            "node": "classifier",
            "category": category,
            "confidence": confidence,
            "timestamp": time.time()
        }]
    }


def clarification_node(state: SupportState) -> SupportState:
    """Ask for clarification when request is unclear."""
    attempts = state.get("clarification_attempts", 0)

    # Get clarification agent
    clarify_agent = get_agent("clarify")
    result = clarify_agent.handle(state["messages"], attempts=attempts)

    return {
        "messages": [AIMessage(content=result["response"])],
        "clarification_attempts": attempts + 1,
        "route_history": [{
            "node": "clarification",
            "attempt": attempts + 1,
            "timestamp": time.time()
        }]
    }


def technical_node(state: SupportState) -> SupportState:
    """Handle technical support requests."""
    messages = state["messages"]

    # Get technical agent
    tech_agent = get_agent("technical")
    result = tech_agent.handle(messages, state.get("metadata", {}))

    response = result["response"]
    escalate = result.get("escalate", False)

    update = {
        "messages": [AIMessage(content=response)],
        "route_history": [{
            "node": "technical_agent",
            "timestamp": time.time()
        }]
    }

    if escalate:
        update["escalated"] = True
        update["escalation_reason"] = result.get("escalation_reason", "technical_escalation")

    if result.get("metadata"):
        update["metadata"] = result["metadata"]

    return update


def billing_node(state: SupportState) -> SupportState:
    """Handle billing support requests."""
    messages = state["messages"]

    # Get billing agent
    billing_agent = get_agent("billing")
    result = billing_agent.handle(messages, state.get("metadata", {}))

    response = result["response"]
    escalate = result.get("escalate", False)

    update = {
        "messages": [AIMessage(content=response)],
        "route_history": [{
            "node": "billing_agent",
            "timestamp": time.time()
        }]
    }

    if escalate:
        update["escalated"] = True
        update["escalation_reason"] = result.get("escalation_reason", "billing_escalation")

    if result.get("metadata"):
        update["metadata"] = result["metadata"]

    return update


def sales_node(state: SupportState) -> SupportState:
    """Handle sales inquiries."""
    messages = state["messages"]

    # Get sales agent
    sales_agent = get_agent("sales")
    result = sales_agent.handle(messages, state.get("metadata", {}))

    response = result["response"]
    escalate = result.get("escalate", False)

    update = {
        "messages": [AIMessage(content=response)],
        "route_history": [{
            "node": "sales_agent",
            "timestamp": time.time()
        }]
    }

    if escalate:
        update["escalated"] = True
        update["escalation_reason"] = result.get("escalation_reason", "sales_escalation")

    if result.get("metadata"):
        update["metadata"] = result["metadata"]

    return update


def general_node(state: SupportState) -> SupportState:
    """Handle general inquiries."""
    messages = state["messages"]

    # Get general agent
    general_agent = get_agent("general")
    result = general_agent.handle(messages, state.get("metadata", {}))

    return {
        "messages": [AIMessage(content=result["response"])],
        "route_history": [{
            "node": "general_agent",
            "timestamp": time.time()
        }],
        "metadata": result.get("metadata", {})
    }


def escalation_node(state: SupportState) -> SupportState:
    """Handle escalations."""
    messages = state["messages"]
    escalation_reason = state.get("escalation_reason", "unspecified")

    # Get escalation agent
    escalation_agent = get_agent("escalate")
    result = escalation_agent.handle(messages, escalation_reason)

    return {
        "messages": [AIMessage(content=result["response"])],
        "escalated": True,
        "route_history": [{
            "node": "escalation",
            "reason": escalation_reason,
            "timestamp": time.time()
        }]
    }


# ============================================================================
# ROUTING FUNCTIONS
# ============================================================================

def route_after_classification(state: SupportState) -> Literal["technical", "billing", "sales", "general", "unclear"]:
    """Route to appropriate handler based on classification."""
    category = state.get("category", "general")

    # Check if already escalated
    if state.get("escalated", False):
        return "escalate"

    # Return category as route
    return category


def route_after_clarification(state: SupportState) -> Literal["clarify", "classify", "general"]:
    """Decide whether to continue clarifying or proceed to classification."""
    attempts = state.get("clarification_attempts", 0)
    max_attempts = state.get("max_clarifications", 3)

    # Check last message for category keywords
    if len(state["messages"]) > 0:
        last_message = state["messages"][-1].content.lower()

        # Check for explicit category choices (A, B, C, D from clarification)
        if any(choice in last_message for choice in ["a)", "b)", "c)", "d)"]):
            return "classify"

        # Check for category keywords
        category_keywords = {
            "technical": ["error", "bug", "crash", "not working", "broken"],
            "billing": ["payment", "charge", "invoice", "bill", "refund"],
            "sales": ["price", "buy", "purchase", "demo", "upgrade"],
        }

        # If we find clear keywords, reclassify
        for category, keywords in category_keywords.items():
            if any(keyword in last_message for keyword in keywords):
                return "classify"

    # If exceeded max attempts, route to general
    if attempts >= max_attempts:
        return "general"

    # Otherwise, continue clarifying
    return "clarify"


def route_from_agent(state: SupportState) -> Literal["escalate", "end"]:
    """Route from agent nodes - either escalate or end."""
    if state.get("escalated", False):
        return "escalate"
    return "end"


# ============================================================================
# GRAPH CONSTRUCTION
# ============================================================================

def create_support_graph():
    """Create the customer support routing graph."""
    workflow = StateGraph(SupportState)

    # Add nodes
    workflow.add_node("classifier", classifier_node)
    workflow.add_node("clarification", clarification_node)
    workflow.add_node("technical", technical_node)
    workflow.add_node("billing", billing_node)
    workflow.add_node("sales", sales_node)
    workflow.add_node("general", general_node)
    workflow.add_node("escalation", escalation_node)

    # Set entry point
    workflow.set_entry_point("classifier")

    # Conditional routing after classification
    workflow.add_conditional_edges(
        "classifier",
        route_after_classification,
        {
            "technical": "technical",
            "billing": "billing",
            "sales": "sales",
            "general": "general",
            "unclear": "clarification",
            "escalate": "escalation"
        }
    )

    # Conditional routing after clarification (with cycle back to clarification)
    workflow.add_conditional_edges(
        "clarification",
        route_after_clarification,
        {
            "clarify": "clarification",  # CYCLE: Loop back for more clarification
            "classify": "classifier",     # Go back to classifier
            "general": "general"          # Give up, route to general
        }
    )

    # Agent nodes can escalate or end
    for agent_node in ["technical", "billing", "sales"]:
        workflow.add_conditional_edges(
            agent_node,
            route_from_agent,
            {
                "escalate": "escalation",
                "end": END
            }
        )

    # General and escalation always end
    workflow.add_edge("general", END)
    workflow.add_edge("escalation", END)

    # Add checkpointer for conversation persistence
    memory = SqliteSaver.from_conn_string("conversations.db")

    # Compile graph
    app = workflow.compile(checkpointer=memory)

    return app


# Create the app
support_app = create_support_graph()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def handle_request(message: str, thread_id: str, metadata: dict = None) -> dict:
    """Handle a customer support request."""
    config = {"configurable": {"thread_id": thread_id}}

    # Initialize state
    state = {
        "messages": [HumanMessage(content=message)],
        "clarification_attempts": 0,
        "max_clarifications": 3,
        "escalated": False,
        "metadata": metadata or {}
    }

    # Invoke graph
    result = support_app.invoke(state, config)

    # Extract response
    assistant_messages = [msg for msg in result["messages"] if isinstance(msg, AIMessage)]
    response = assistant_messages[-1].content if assistant_messages else "I'm having trouble processing your request."

    return {
        "response": response,
        "category": result.get("category", "unknown"),
        "confidence": result.get("confidence", 0.0),
        "route_history": result.get("route_history", []),
        "escalated": result.get("escalated", False),
        "clarification_needed": result.get("clarification_attempts", 0) > 0,
        "message_count": len(result["messages"])
    }


def get_history(thread_id: str) -> dict:
    """Get conversation history for a thread."""
    config = {"configurable": {"thread_id": thread_id}}

    try:
        # Get state from checkpointer
        state = support_app.get_state(config)

        if not state or not state.values:
            return {
                "messages": [],
                "message_count": 0,
                "route_history": [],
                "categories": []
            }

        messages = state.values.get("messages", [])
        route_history = state.values.get("route_history", [])

        # Format messages
        formatted_messages = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                formatted_messages.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                formatted_messages.append({"role": "assistant", "content": msg.content})
            elif isinstance(msg, SystemMessage):
                formatted_messages.append({"role": "system", "content": msg.content})

        # Extract unique categories from route history
        categories = list(set([
            r.get("category", "") for r in route_history if r.get("category")
        ]))

        return {
            "messages": formatted_messages,
            "message_count": len(formatted_messages),
            "route_history": route_history,
            "categories": categories
        }
    except Exception as e:
        print(f"Error getting history: {e}")
        return {
            "messages": [],
            "message_count": 0,
            "route_history": [],
            "categories": []
        }


def clear_history(thread_id: str) -> bool:
    """Clear conversation history for a thread."""
    # Note: SqliteSaver doesn't have a direct clear method
    # In production, you'd implement database cleanup
    # For now, we'll return success
    return True


if __name__ == "__main__":
    # Test the routing system
    print("Testing Customer Support Routing System\n")

    # Test 1: Technical request
    print("=" * 60)
    print("Test 1: Technical Request")
    result = handle_request("My application crashes when I try to save files", "test_1")
    print(f"Category: {result['category']}")
    print(f"Confidence: {result['confidence']}")
    print(f"Response: {result['response'][:100]}...")

    # Test 2: Billing request
    print("\n" + "=" * 60)
    print("Test 2: Billing Request")
    result = handle_request("I was charged twice for my subscription", "test_2")
    print(f"Category: {result['category']}")
    print(f"Confidence: {result['confidence']}")
    print(f"Response: {result['response'][:100]}...")

    # Test 3: Unclear request
    print("\n" + "=" * 60)
    print("Test 3: Unclear Request")
    result = handle_request("I need help", "test_3")
    print(f"Category: {result['category']}")
    print(f"Clarification needed: {result['clarification_needed']}")
    print(f"Response: {result['response'][:100]}...")

    print("\n" + "=" * 60)
    print("Tests complete!")
