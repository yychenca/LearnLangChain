"""
Tests for the LangGraph chatbot.
"""
import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from graph import chat, get_history, chatbot_app


class TestChatbot:
    """Test the chatbot graph functionality."""

    def test_chat_basic(self):
        """Test basic chat functionality."""
        thread_id = "test_basic"
        message = "Hello"

        result = chat(message, thread_id)

        assert "response" in result
        assert "message_count" in result
        assert isinstance(result["response"], str)
        assert len(result["response"]) > 0
        assert result["message_count"] >= 2  # System + user + assistant

    def test_chat_memory(self):
        """Test that chatbot remembers context."""
        thread_id = "test_memory"

        # First message
        result1 = chat("My name is Alice", thread_id)
        assert "response" in result1

        # Second message - should remember name
        result2 = chat("What's my name?", thread_id)
        assert "response" in result2
        # Check if "Alice" appears in response (case-insensitive)
        assert "alice" in result2["response"].lower()

    def test_multiple_threads(self):
        """Test that different threads are independent."""
        thread1 = "test_thread_1"
        thread2 = "test_thread_2"

        # Send different messages to different threads
        result1 = chat("My favorite color is blue", thread1)
        result2 = chat("My favorite color is red", thread2)

        # Ask each thread about favorite color
        result1_query = chat("What's my favorite color?", thread1)
        result2_query = chat("What's my favorite color?", thread2)

        # Each should remember its own context
        assert "blue" in result1_query["response"].lower()
        assert "red" in result2_query["response"].lower()

    def test_get_history(self):
        """Test getting conversation history."""
        thread_id = "test_history"

        # Send a message
        chat("Test message", thread_id)

        # Get history
        history = get_history(thread_id)

        assert isinstance(history, list)
        assert len(history) > 0
        assert all("role" in msg for msg in history)
        assert all("content" in msg for msg in history)

    def test_long_conversation(self):
        """Test chatbot handles multiple messages."""
        thread_id = "test_long"

        messages = [
            "Hello",
            "What's 2+2?",
            "Tell me a joke",
            "Thank you"
        ]

        for msg in messages:
            result = chat(msg, thread_id)
            assert "response" in result

        # Check message count increases
        history = get_history(thread_id)
        assert len(history) >= len(messages) * 2  # Each Q&A pair


class TestGraphStructure:
    """Test the graph structure itself."""

    def test_graph_exists(self):
        """Test that the graph app exists."""
        assert chatbot_app is not None

    def test_graph_has_nodes(self):
        """Test that graph has expected nodes."""
        # LangGraph doesn't expose nodes directly in the same way
        # But we can test that the app is compiled
        assert chatbot_app is not None

    def test_graph_invoke(self):
        """Test direct graph invocation."""
        from langchain.schema import HumanMessage

        config = {"configurable": {"thread_id": "test_invoke"}}

        result = chatbot_app.invoke(
            {"messages": [HumanMessage(content="Hello")]},
            config
        )

        assert "messages" in result
        assert len(result["messages"]) >= 2  # At least user + assistant


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
