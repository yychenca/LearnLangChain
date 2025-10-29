"""
FastAPI application for the chatbot.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from models import (
    ChatRequest,
    ChatResponse,
    HistoryResponse,
    ClearHistoryResponse,
    HealthResponse,
    ChatMessage
)
from graph import chat, get_history, clear_history

# Create FastAPI app
app = FastAPI(
    title="LangGraph Chatbot API",
    description="A stateful chatbot built with LangGraph",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_model=HealthResponse)
async def root():
    """
    Root endpoint - health check.
    """
    return HealthResponse(
        status="healthy",
        message="LangGraph Chatbot API is running"
    )


@app.get("/health", response_model=HealthResponse)
async def health():
    """
    Health check endpoint.
    """
    return HealthResponse(
        status="healthy",
        message="All systems operational"
    )


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Send a message to the chatbot.

    Args:
        request: ChatRequest with message and thread_id

    Returns:
        ChatResponse with assistant's reply

    Raises:
        HTTPException: If chat processing fails
    """
    try:
        result = chat(request.message, request.thread_id)

        return ChatResponse(
            response=result["response"],
            thread_id=request.thread_id,
            message_count=result["message_count"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing chat: {str(e)}"
        )


@app.get("/history/{thread_id}", response_model=HistoryResponse)
async def get_history_endpoint(thread_id: str):
    """
    Get conversation history for a thread.

    Args:
        thread_id: Conversation thread identifier

    Returns:
        HistoryResponse with all messages

    Raises:
        HTTPException: If retrieval fails
    """
    try:
        history = get_history(thread_id)

        messages = [
            ChatMessage(role=msg["role"], content=msg["content"])
            for msg in history
        ]

        return HistoryResponse(
            thread_id=thread_id,
            messages=messages,
            message_count=len(messages)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving history: {str(e)}"
        )


@app.delete("/history/{thread_id}", response_model=ClearHistoryResponse)
async def clear_history_endpoint(thread_id: str):
    """
    Clear conversation history for a thread.

    Args:
        thread_id: Conversation thread identifier

    Returns:
        ClearHistoryResponse confirming deletion

    Raises:
        HTTPException: If deletion fails
    """
    try:
        success = clear_history(thread_id)

        if success:
            return ClearHistoryResponse(
                message="History cleared successfully",
                thread_id=thread_id
            )
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to clear history"
            )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error clearing history: {str(e)}"
        )


if __name__ == "__main__":
    print("Starting LangGraph Chatbot API...")
    print("API Documentation: http://localhost:8000/docs")
    print("Health Check: http://localhost:8000/health")

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
