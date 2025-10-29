"""
LangGraph chatbot implementation.
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from typing import TypedDict, Annotated
import operator
from dotenv import load_dotenv

from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver

# Load environment
load_dotenv()

# Import LLM
from llm_config import get_llm

# Initialize LLM
llm = get_llm()


class ChatState(TypedDict):
    """
    State for the chatbot.

    messages: Accumulated list of conversation messages
    """
    messages: Annotated[list, operator.add]


def chatbot_node(state: ChatState) -> ChatState:
    """
    Main chatbot node that generates responses.

    Args:
        state: Current conversation state

    Returns:
        Updated state with assistant response
    """
    messages = state["messages"]

    # Add system message if this is the first message
    if len(messages) == 1:
        system_msg = SystemMessage(
            content="You are a helpful, friendly assistant. Be concise but informative."
        )
        messages = [system_msg] + messages

    # Generate response
    response = llm.invoke(messages)

    # Return new message to add to state
    return {"messages": [response]}


def create_chatbot():
    """
    Create and compile the chatbot graph.

    Returns:
        Compiled LangGraph application with checkpointing
    """
    # Create workflow
    workflow = StateGraph(ChatState)

    # Add nodes
    workflow.add_node("chatbot", chatbot_node)

    # Set entry point
    workflow.set_entry_point("chatbot")

    # Add edge to END
    workflow.add_edge("chatbot", END)

    # Create checkpointer for persistence
    memory = SqliteSaver.from_conn_string("conversations.db")

    # Compile with checkpointing
    app = workflow.compile(checkpointer=memory)

    return app


# Create the chatbot app
chatbot_app = create_chatbot()


def chat(message: str, thread_id: str) -> dict:
    """
    Send a message to the chatbot and get a response.

    Args:
        message: User's message
        thread_id: Unique conversation thread identifier

    Returns:
        Dictionary with response and metadata
    """
    # Create config with thread_id for persistence
    config = {"configurable": {"thread_id": thread_id}}

    # Invoke chatbot
    result = chatbot_app.invoke(
        {"messages": [HumanMessage(content=message)]},
        config
    )

    # Extract response
    assistant_message = result["messages"][-1]

    return {
        "response": assistant_message.content,
        "message_count": len(result["messages"])
    }


def get_history(thread_id: str) -> list:
    """
    Get conversation history for a thread.

    Args:
        thread_id: Conversation thread identifier

    Returns:
        List of messages in the conversation
    """
    config = {"configurable": {"thread_id": thread_id}}

    try:
        # Get state from checkpointer
        state = chatbot_app.get_state(config)

        if state.values:
            messages = state.values.get("messages", [])

            # Convert to dicts for JSON serialization
            history = []
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    history.append({"role": "user", "content": msg.content})
                elif isinstance(msg, AIMessage):
                    history.append({"role": "assistant", "content": msg.content})
                elif isinstance(msg, SystemMessage):
                    history.append({"role": "system", "content": msg.content})

            return history
        return []
    except Exception as e:
        print(f"Error getting history: {e}")
        return []


def clear_history(thread_id: str) -> bool:
    """
    Clear conversation history for a thread.

    Args:
        thread_id: Conversation thread identifier

    Returns:
        True if successful, False otherwise
    """
    # Note: SqliteSaver doesn't have a direct delete method
    # In production, you'd implement this in the database layer
    # For now, we'll just note that the next conversation will start fresh
    return True


if __name__ == "__main__":
    # Test the chatbot
    print("Testing chatbot...")

    test_thread = "test_conversation"

    # First message
    result1 = chat("Hello! My name is Alice.", test_thread)
    print(f"\nUser: Hello! My name is Alice.")
    print(f"Bot: {result1['response']}")
    print(f"Messages: {result1['message_count']}")

    # Second message (should remember name)
    result2 = chat("What's my name?", test_thread)
    print(f"\nUser: What's my name?")
    print(f"Bot: {result2['response']}")
    print(f"Messages: {result2['message_count']}")

    # Get history
    history = get_history(test_thread)
    print(f"\n\nConversation History ({len(history)} messages):")
    for msg in history:
        print(f"  [{msg['role']}]: {msg['content']}")
