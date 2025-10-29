"""
FastAPI application for Deep Research Agent System.
Exposes REST API endpoints for conducting comprehensive research.
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import uvicorn
from collections import defaultdict
import time
import asyncio
from typing import Dict, Any

from models import (
 ResearchRequest,
 ResearchResponse,
 ResearchStatus,
 ResearchReport,
 HealthResponse
)
from graph import conduct_research, get_research_status


# ============================================================================
# APP INITIALIZATION
# ============================================================================

app = FastAPI(
 title="Deep Research Agent API",
 description="Conduct comprehensive, multi-step research with AI agents",
 version="1.0.0"
)

# Enable CORS
app.add_middleware(
 CORSMiddleware,
 allow_origins=["*"],
 allow_credentials=True,
 allow_methods=["*"],
 allow_headers=["*"],
)


# ============================================================================
# RESEARCH TRACKING
# ============================================================================

# Store research results and status
research_store: Dict[str, Dict[str, Any]] = {}

# Statistics
stats_data = {
 "total_research_tasks": 0,
 "successful_research": 0,
 "total_sources_found": 0,
 "total_findings": 0,
 "avg_confidence": [],
 "avg_duration": [],
 "depth_breakdown": defaultdict(int),
 "start_time": time.time()
}


def update_stats(result: Dict[str, Any]):
 """Update statistics with research result."""
 stats_data["total_research_tasks"] += 1

 if result.get("success"):
 stats_data["successful_research"] += 1

 stats_data["total_sources_found"] += len(result.get("sources", []))
 stats_data["total_findings"] += len(result.get("findings", []))

 if result.get("confidence_score"):
 stats_data["avg_confidence"].append(result["confidence_score"])

 if result.get("total_duration"):
 stats_data["avg_duration"].append(result["total_duration"])


# ============================================================================
# BACKGROUND TASK PROCESSING
# ============================================================================

async def run_research_background(
 question: str,
 research_id: str,
 depth: str,
 max_iterations: int
):
 """Run research in background."""
 try:
 # Mark as in progress
 research_store[research_id] = {
 "status": "in_progress",
 "progress": 0.0,
 "current_step": "Initializing research...",
 "start_time": time.time()
 }

 # Conduct research (synchronous - runs in background)
 result = conduct_research(
 question=question,
 research_id=research_id,
 depth=depth,
 max_iterations=max_iterations
 )

 # Store result
 research_store[research_id] = {
 "status": "complete",
 "progress": 1.0,
 "current_step": "Research complete",
 "result": result,
 "end_time": time.time()
 }

 # Update statistics
 update_stats(result)

 except Exception as e:
 research_store[research_id] = {
 "status": "error",
 "progress": 0.0,
 "current_step": f"Error: {str(e)}",
 "error": str(e),
 "end_time": time.time()
 }


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/", response_model=HealthResponse)
async def root():
 """Root endpoint - health check."""
 return {
 "status": "healthy",
 "message": "Deep Research Agent API is operational",
 "timestamp": datetime.now(),
 "components": {
 "research_engine": "operational",
 "agents": "operational",
 "llm_service": "operational",
 "graph_workflow": "operational"
 }
 }


@app.get("/health", response_model=HealthResponse)
async def health_check():
 """Detailed health check."""
 uptime = time.time() - stats_data["start_time"]

 return {
 "status": "healthy",
 "message": f"All systems operational. Uptime: {uptime:.0f}s",
 "timestamp": datetime.now(),
 "components": {
 "research_engine": "operational",
 "planner_agent": "ready",
 "web_search_agent": "ready",
 "validator_agent": "ready",
 "synthesizer_agent": "ready",
 "citation_manager": "ready",
 "research_completed": stats_data["successful_research"]
 }
 }


@app.post("/research")
async def start_research(request: ResearchRequest, background_tasks: BackgroundTasks):
 """
 Start a new research task.

 This endpoint:
 1. Decomposes question into sub-questions (Planner Agent)
 2. Conducts web research for each sub-question (Research Agent)
 3. Validates findings across sources (Validator Agent)
 4. Identifies knowledge gaps (Gap Analyzer)
 5. Conducts follow-up research if needed (Iterative Deepening)
 6. Synthesizes comprehensive report (Synthesizer Agent)
 7. Generates citations (Citation Manager)

 The research runs in the background. Use /status/{research_id} to check progress.
 """
 try:
 research_id = request.research_id

 # Check if research already exists
 if research_id in research_store:
 raise HTTPException(
 status_code=400,
 detail=f"Research with ID {research_id} already exists"
 )

 # Add research task to background
 background_tasks.add_task(
 run_research_background,
 question=request.question,
 research_id=research_id,
 depth=request.depth,
 max_iterations=request.max_iterations
 )

 return {
 "research_id": research_id,
 "status": "queued",
 "message": "Research task started. Use /status/{research_id} to check progress.",
 "question": request.question,
 "depth": request.depth,
 "max_iterations": request.max_iterations
 }

 except HTTPException:
 raise
 except Exception as e:
 raise HTTPException(
 status_code=500,
 detail=f"Error starting research: {str(e)}"
 )


@app.get("/status/{research_id}")
async def get_status(research_id: str):
 """
 Get research status and progress.

 Returns:
 - Current status (queued, in_progress, complete, error)
 - Progress (0-1)
 - Current step
 - Sub-questions (if available)
 - Partial results (if available)
 """
 try:
 if research_id not in research_store:
 # Try to get from graph state
 status = get_research_status(research_id)
 return status

 stored = research_store[research_id]

 response = {
 "research_id": research_id,
 "status": stored["status"],
 "progress": stored.get("progress", 0.0),
 "current_step": stored.get("current_step", "Unknown")
 }

 # Add result if complete
 if stored["status"] == "complete" and "result" in stored:
 response["result"] = stored["result"]

 # Add error if failed
 if stored["status"] == "error" and "error" in stored:
 response["error"] = stored["error"]

 # Add duration
 if "end_time" in stored and "start_time" in stored:
 response["duration"] = stored["end_time"] - stored["start_time"]

 return response

 except Exception as e:
 raise HTTPException(
 status_code=500,
 detail=f"Error retrieving status: {str(e)}"
 )


@app.get("/report/{research_id}")
async def get_report(research_id: str):
 """
 Get final research report.

 Returns comprehensive report with:
 - Executive summary
 - Detailed findings
 - Citations
 - Confidence scores
 - Knowledge gaps
 - Recommendations
 """
 try:
 if research_id not in research_store:
 raise HTTPException(
 status_code=404,
 detail=f"Research {research_id} not found"
 )

 stored = research_store[research_id]

 if stored["status"] != "complete":
 raise HTTPException(
 status_code=400,
 detail=f"Research {research_id} is not complete. Status: {stored['status']}"
 )

 result = stored.get("result", {})

 return {
 "research_id": research_id,
 "question": result.get("question", ""),
 "executive_summary": result.get("executive_summary", ""),
 "final_report": result.get("final_report", ""),
 "citations": result.get("citations", []),
 "confidence_score": result.get("confidence_score", 0.0),
 "knowledge_gaps": result.get("knowledge_gaps", []),
 "sources_count": len(result.get("sources", [])),
 "findings_count": len(result.get("findings", [])),
 "iterations": result.get("iterations", 0),
 "duration": result.get("total_duration", 0.0)
 }

 except HTTPException:
 raise
 except Exception as e:
 raise HTTPException(
 status_code=500,
 detail=f"Error retrieving report: {str(e)}"
 )


@app.get("/sources/{research_id}")
async def get_sources(research_id: str):
 """
 Get all sources found during research.

 Returns:
 - List of sources with URLs, titles, snippets
 - Credibility scores
 - Source types
 - Access dates
 """
 try:
 if research_id not in research_store:
 raise HTTPException(
 status_code=404,
 detail=f"Research {research_id} not found"
 )

 stored = research_store[research_id]

 if stored["status"] != "complete":
 raise HTTPException(
 status_code=400,
 detail=f"Research {research_id} is not complete"
 )

 result = stored.get("result", {})
 sources = result.get("sources", [])

 # Sort by credibility score
 sources.sort(key=lambda x: x.get("credibility_score", 0), reverse=True)

 return {
 "research_id": research_id,
 "total_sources": len(sources),
 "sources": sources,
 "credibility_stats": {
 "average": sum(s.get("credibility_score", 0) for s in sources) / len(sources) if sources else 0,
 "high_credibility": len([s for s in sources if s.get("credibility_score", 0) >= 0.7]),
 "medium_credibility": len([s for s in sources if 0.4 <= s.get("credibility_score", 0) < 0.7]),
 "low_credibility": len([s for s in sources if s.get("credibility_score", 0) < 0.4]),
 }
 }

 except HTTPException:
 raise
 except Exception as e:
 raise HTTPException(
 status_code=500,
 detail=f"Error retrieving sources: {str(e)}"
 )


@app.post("/refine/{research_id}")
async def refine_research(research_id: str, background_tasks: BackgroundTasks):
 """
 Request deeper research on an existing topic.

 Takes completed research and:
 1. Analyzes knowledge gaps
 2. Generates follow-up questions
 3. Conducts additional research
 4. Updates report with new findings
 """
 try:
 if research_id not in research_store:
 raise HTTPException(
 status_code=404,
 detail=f"Research {research_id} not found"
 )

 stored = research_store[research_id]

 if stored["status"] != "complete":
 raise HTTPException(
 status_code=400,
 detail=f"Can only refine completed research. Current status: {stored['status']}"
 )

 result = stored["result"]
 question = result.get("question", "")

 # Create new research ID for refined version
 refined_id = f"{research_id}_refined"

 # Start refined research with deeper settings
 background_tasks.add_task(
 run_research_background,
 question=question,
 research_id=refined_id,
 depth="deep", # Always use deep for refinement
 max_iterations=5 # More iterations for refinement
 )

 return {
 "original_research_id": research_id,
 "refined_research_id": refined_id,
 "status": "queued",
 "message": f"Refined research started. Use /status/{refined_id} to check progress."
 }

 except HTTPException:
 raise
 except Exception as e:
 raise HTTPException(
 status_code=500,
 detail=f"Error refining research: {str(e)}"
 )


@app.get("/stats")
async def get_statistics():
 """
 Get system statistics.

 Returns metrics about:
 - Total research tasks
 - Success rate
 - Average sources per research
 - Average confidence scores
 - Depth breakdown
 - Average research duration
 """
 try:
 total = stats_data["total_research_tasks"]

 if total == 0:
 return {
 "total_research_tasks": 0,
 "successful_research": 0,
 "success_rate": 0.0,
 "avg_sources": 0.0,
 "avg_findings": 0.0,
 "avg_confidence": 0.0,
 "avg_duration": 0.0,
 "depth_breakdown": {}
 }

 success_rate = stats_data["successful_research"] / total
 avg_sources = stats_data["total_sources_found"] / total
 avg_findings = stats_data["total_findings"] / total

 avg_conf = sum(stats_data["avg_confidence"]) / len(stats_data["avg_confidence"]) if stats_data["avg_confidence"] else 0
 avg_dur = sum(stats_data["avg_duration"]) / len(stats_data["avg_duration"]) if stats_data["avg_duration"] else 0

 return {
 "total_research_tasks": total,
 "successful_research": stats_data["successful_research"],
 "success_rate": round(success_rate, 2),
 "avg_sources": round(avg_sources, 1),
 "avg_findings": round(avg_findings, 1),
 "avg_confidence": round(avg_conf, 2),
 "avg_duration": round(avg_dur, 1),
 "depth_breakdown": dict(stats_data["depth_breakdown"])
 }

 except Exception as e:
 raise HTTPException(
 status_code=500,
 detail=f"Error retrieving statistics: {str(e)}"
 )


@app.delete("/research/{research_id}")
async def delete_research(research_id: str):
 """Delete a research task and its results."""
 if research_id not in research_store:
 raise HTTPException(
 status_code=404,
 detail=f"Research {research_id} not found"
 )

 del research_store[research_id]

 return {
 "message": f"Research {research_id} deleted successfully"
 }


@app.post("/reset-stats")
async def reset_statistics():
 """Reset all statistics (for testing/demo purposes)."""
 stats_data["total_research_tasks"] = 0
 stats_data["successful_research"] = 0
 stats_data["total_sources_found"] = 0
 stats_data["total_findings"] = 0
 stats_data["avg_confidence"] = []
 stats_data["avg_duration"] = []
 stats_data["depth_breakdown"] = defaultdict(int)
 stats_data["start_time"] = time.time()

 return {"message": "Statistics reset successfully"}


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
 print("""

 Deep Research Agent API
 Day 9: Multi-Agent Systems - Deep Research


 Starting server...

 API Documentation: http://localhost:8000/docs
 Health Check: http://localhost:8000/health
 Statistics: http://localhost:8000/stats

 Endpoints:
 - POST /research - Start new research
 - GET /status/{id} - Check research progress
 - GET /report/{id} - Get final report
 - GET /sources/{id} - Get all sources
 - POST /refine/{id} - Request deeper research

 Ready for deep research!
 """)

 uvicorn.run(
 app,
 host="0.0.0.0",
 port=8000,
 log_level="info"
 )
