"""
Data models for the chatbot API.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Literal


class ChatMessage(BaseModel):
    """A single chat message."""
    role: Literal["user", "assistant", "system"]
    content: str


class ChatRequest(BaseModel):
    """Request to send a message to the chatbot."""
    message: str = Field(..., description="The user's message")
    thread_id: str = Field(..., description="Unique identifier for the conversation thread")


class ChatResponse(BaseModel):
    """Response from the chatbot."""
    response: str = Field(..., description="The assistant's response")
    thread_id: str = Field(..., description="The conversation thread ID")
    message_count: int = Field(..., description="Total messages in conversation")


class HistoryResponse(BaseModel):
    """Conversation history response."""
    thread_id: str
    messages: List[ChatMessage]
    message_count: int


class ClearHistoryResponse(BaseModel):
    """Response after clearing history."""
    message: str
    thread_id: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    message: str
