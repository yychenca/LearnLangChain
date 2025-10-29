"""
FastAPI application for Customer Support Routing System.
Exposes REST API endpoints for routing customer support requests.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uvicorn
from collections import defaultdict
import time

from models import (
 SupportRequest,
 RouteResponse,
 HistoryResponse,
 StatsResponse,
 ClearResponse,
 HealthResponse
)
from graph import handle_request, get_history, clear_history


# ============================================================================
# APP INITIALIZATION
# ============================================================================

app = FastAPI(
 title="Customer Support Routing API",
 description="Intelligent customer support routing system using LangGraph",
 version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
 CORSMiddleware,
 allow_origins=["*"], # In production, specify exact origins
 allow_credentials=True,
 allow_methods=["*"],
 allow_headers=["*"],
)


# ============================================================================
# STATISTICS TRACKING
# ============================================================================

# In-memory statistics (in production, use database)
stats_data = {
 "total_requests": 0,
 "category_counts": defaultdict(int),
 "route_counts": defaultdict(int),
 "escalation_count": 0,
 "clarification_count": 0,
 "total_confidence": 0.0,
 "total_messages": 0,
 "start_time": time.time()
}


def update_stats(result: dict):
 """Update statistics with request result."""
 stats_data["total_requests"] += 1
 stats_data["category_counts"][result["category"]] += 1

 # Track route taken (last node in route_history)
 if result["route_history"]:
 last_route = result["route_history"][-1]["node"]
 stats_data["route_counts"][last_route] += 1

 if result["escalated"]:
 stats_data["escalation_count"] += 1

 if result["clarification_needed"]:
 stats_data["clarification_count"] += 1

 stats_data["total_confidence"] += result["confidence"]
 stats_data["total_messages"] += result["message_count"]


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/", response_model=HealthResponse)
async def root():
 """Root endpoint - health check."""
 return {
 "status": "healthy",
 "message": "Customer Support Routing API is operational",
 "timestamp": datetime.now(),
 "components": {
 "routing_engine": "operational",
 "llm_service": "operational",
 "database": "operational"
 }
 }


@app.get("/health", response_model=HealthResponse)
async def health_check():
 """Detailed health check endpoint."""
 uptime = time.time() - stats_data["start_time"]

 return {
 "status": "healthy",
 "message": f"All systems operational. Uptime: {uptime:.0f}s",
 "timestamp": datetime.now(),
 "components": {
 "routing_engine": "operational",
 "llm_service": "operational",
 "database": "operational",
 "total_requests_processed": stats_data["total_requests"]
 }
 }


@app.post("/route", response_model=RouteResponse)
async def route_request(request: SupportRequest):
 """
 Route a customer support request to the appropriate agent.

 This endpoint:
 1. Classifies the request
 2. Routes to specialized agent (technical, billing, sales, general)
 3. Handles clarification loops if needed
 4. Escalates when necessary

 Returns the agent's response along with routing metadata.
 """
 try:
 # Handle the request
 result = handle_request(
 message=request.message,
 thread_id=request.thread_id,
 metadata={
 "customer_id": request.customer_id,
 "priority": request.priority,
 **request.metadata
 }
 )

 # Update statistics
 update_stats(result)

 # Determine which route was taken
 route_taken = "unknown"
 if result["route_history"]:
 # Find the agent node (exclude classifier and clarification)
 agent_nodes = [
 r["node"] for r in result["route_history"]
 if r["node"] in ["technical_agent", "billing_agent", "sales_agent", "general_agent", "escalation"]
 ]
 if agent_nodes:
 route_taken = agent_nodes[-1]

 return RouteResponse(
 response=result["response"],
 thread_id=request.thread_id,
 category=result["category"],
 route_taken=route_taken,
 confidence=result["confidence"],
 escalated=result["escalated"],
 clarification_needed=result["clarification_needed"],
 message_count=result["message_count"]
 )

 except Exception as e:
 raise HTTPException(
 status_code=500,
 detail=f"Error processing request: {str(e)}"
 )


@app.get("/history/{thread_id}", response_model=HistoryResponse)
async def get_conversation_history(thread_id: str):
 """
 Get conversation history for a specific thread.

 Returns:
 - All messages in the conversation
 - Routing history (which agents handled which requests)
 - Categories encountered
 - Message count
 """
 try:
 history = get_history(thread_id)

 return HistoryResponse(
 thread_id=thread_id,
 messages=history["messages"],
 message_count=history["message_count"],
 route_history=history["route_history"],
 categories=history["categories"]
 )

 except Exception as e:
 raise HTTPException(
 status_code=500,
 detail=f"Error retrieving history: {str(e)}"
 )


@app.delete("/history/{thread_id}", response_model=ClearResponse)
async def clear_conversation_history(thread_id: str):
 """
 Clear conversation history for a specific thread.

 This resets the conversation, removing all messages and routing history.
 """
 try:
 success = clear_history(thread_id)

 if success:
 return ClearResponse(
 message="Conversation history cleared successfully",
 thread_id=thread_id,
 cleared_at=datetime.now()
 )
 else:
 raise HTTPException(
 status_code=500,
 detail="Failed to clear conversation history"
 )

 except Exception as e:
 raise HTTPException(
 status_code=500,
 detail=f"Error clearing history: {str(e)}"
 )


@app.get("/stats", response_model=StatsResponse)
async def get_statistics():
 """
 Get routing statistics.

 Returns metrics about:
 - Total requests processed
 - Breakdown by category
 - Average confidence
 - Escalation rate
 - Clarification rate
 - Route distribution
 """
 try:
 total = stats_data["total_requests"]

 if total == 0:
 # No requests yet, return zeros
 return StatsResponse(
 total_requests=0,
 category_breakdown={},
 average_confidence=0.0,
 escalation_rate=0.0,
 clarification_rate=0.0,
 avg_message_count=0.0,
 route_distribution={}
 )

 avg_confidence = stats_data["total_confidence"] / total if total > 0 else 0.0
 escalation_rate = stats_data["escalation_count"] / total if total > 0 else 0.0
 clarification_rate = stats_data["clarification_count"] / total if total > 0 else 0.0
 avg_message_count = stats_data["total_messages"] / total if total > 0 else 0.0

 return StatsResponse(
 total_requests=total,
 category_breakdown=dict(stats_data["category_counts"]),
 average_confidence=round(avg_confidence, 2),
 escalation_rate=round(escalation_rate, 2),
 clarification_rate=round(clarification_rate, 2),
 avg_message_count=round(avg_message_count, 1),
 route_distribution=dict(stats_data["route_counts"])
 )

 except Exception as e:
 raise HTTPException(
 status_code=500,
 detail=f"Error retrieving statistics: {str(e)}"
 )


@app.post("/reset-stats")
async def reset_statistics():
 """Reset all statistics (for testing/demo purposes)."""
 stats_data["total_requests"] = 0
 stats_data["category_counts"] = defaultdict(int)
 stats_data["route_counts"] = defaultdict(int)
 stats_data["escalation_count"] = 0
 stats_data["clarification_count"] = 0
 stats_data["total_confidence"] = 0.0
 stats_data["total_messages"] = 0
 stats_data["start_time"] = time.time()

 return {"message": "Statistics reset successfully"}


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
 print("""

 Customer Support Routing API
 Day 8: Conditional Routing & Cycles


 Starting server...

 API Documentation: http://localhost:8000/docs
 Health Check: http://localhost:8000/health
 Statistics: http://localhost:8000/stats

 Ready to route customer support requests!
 """)

 uvicorn.run(
 app,
 host="0.0.0.0",
 port=8000,
 log_level="info"
 )
