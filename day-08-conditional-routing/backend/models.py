"""
Pydantic models for the Customer Support Routing API.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class SupportRequest(BaseModel):
    """Model for incoming support requests."""
    message: str = Field(..., description="The customer's message", min_length=1)
    thread_id: str = Field(..., description="Unique conversation identifier")
    customer_id: Optional[str] = Field(None, description="Customer identifier")
    priority: Optional[str] = Field("normal", description="Priority: low, normal, high, urgent")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")

    class Config:
        schema_extra = {
            "example": {
                "message": "My application keeps crashing when I try to save files",
                "thread_id": "customer_12345",
                "customer_id": "cust_789",
                "priority": "normal",
                "metadata": {"app_version": "2.1.0", "os": "Windows 11"}
            }
        }


class RouteResponse(BaseModel):
    """Model for routing response."""
    response: str = Field(..., description="The agent's response")
    thread_id: str = Field(..., description="Conversation identifier")
    category: str = Field(..., description="Classified category")
    route_taken: str = Field(..., description="The agent/node that handled the request")
    confidence: float = Field(..., description="Classification confidence (0-1)")
    escalated: bool = Field(False, description="Whether request was escalated")
    clarification_needed: bool = Field(False, description="Whether clarification was needed")
    message_count: int = Field(..., description="Total messages in conversation")

    class Config:
        schema_extra = {
            "example": {
                "response": "I understand you're experiencing crashes. Let me help troubleshoot this...",
                "thread_id": "customer_12345",
                "category": "technical",
                "route_taken": "technical_agent",
                "confidence": 0.95,
                "escalated": False,
                "clarification_needed": False,
                "message_count": 4
            }
        }


class HistoryResponse(BaseModel):
    """Model for conversation history response."""
    thread_id: str = Field(..., description="Conversation identifier")
    messages: List[Dict[str, str]] = Field(..., description="List of messages")
    message_count: int = Field(..., description="Total number of messages")
    route_history: List[Dict[str, Any]] = Field(default_factory=list, description="Routing history")
    categories: List[str] = Field(default_factory=list, description="Categories encountered")

    class Config:
        schema_extra = {
            "example": {
                "thread_id": "customer_12345",
                "messages": [
                    {"role": "user", "content": "My app crashes"},
                    {"role": "assistant", "content": "Let me help you..."}
                ],
                "message_count": 2,
                "route_history": [
                    {"node": "classifier", "timestamp": 1234567890},
                    {"node": "technical_agent", "timestamp": 1234567895}
                ],
                "categories": ["technical"]
            }
        }


class StatsResponse(BaseModel):
    """Model for routing statistics."""
    total_requests: int = Field(..., description="Total requests processed")
    category_breakdown: Dict[str, int] = Field(..., description="Requests per category")
    average_confidence: float = Field(..., description="Average classification confidence")
    escalation_rate: float = Field(..., description="Percentage of escalated requests")
    clarification_rate: float = Field(..., description="Percentage requiring clarification")
    avg_message_count: float = Field(..., description="Average messages per conversation")
    route_distribution: Dict[str, int] = Field(..., description="Requests per route")

    class Config:
        schema_extra = {
            "example": {
                "total_requests": 150,
                "category_breakdown": {
                    "technical": 60,
                    "billing": 45,
                    "sales": 30,
                    "general": 15
                },
                "average_confidence": 0.87,
                "escalation_rate": 0.12,
                "clarification_rate": 0.08,
                "avg_message_count": 4.2,
                "route_distribution": {
                    "technical_agent": 58,
                    "billing_agent": 44,
                    "sales_agent": 30,
                    "general_agent": 15,
                    "escalation": 3
                }
            }
        }


class ClearResponse(BaseModel):
    """Model for conversation clear response."""
    message: str = Field(..., description="Confirmation message")
    thread_id: str = Field(..., description="Cleared conversation ID")
    cleared_at: datetime = Field(default_factory=datetime.now, description="Timestamp of clearing")

    class Config:
        schema_extra = {
            "example": {
                "message": "Conversation history cleared successfully",
                "thread_id": "customer_12345",
                "cleared_at": "2024-10-27T12:00:00"
            }
        }


class HealthResponse(BaseModel):
    """Model for health check response."""
    status: str = Field(..., description="System status")
    message: str = Field(..., description="Status message")
    timestamp: datetime = Field(default_factory=datetime.now, description="Check timestamp")
    components: Dict[str, str] = Field(default_factory=dict, description="Component statuses")

    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "message": "All systems operational",
                "timestamp": "2024-10-27T12:00:00",
                "components": {
                    "database": "operational",
                    "llm_service": "operational",
                    "routing_engine": "operational"
                }
            }
        }


class CategoryUpdate(BaseModel):
    """Model for updating request category."""
    new_category: str = Field(..., description="New category to assign")
    reason: Optional[str] = Field(None, description="Reason for category change")


class EscalationRequest(BaseModel):
    """Model for manual escalation."""
    thread_id: str = Field(..., description="Conversation to escalate")
    reason: str = Field(..., description="Escalation reason")
    priority: str = Field("high", description="Escalation priority")
    notes: Optional[str] = Field(None, description="Additional notes")
