"""
Pydantic models for Deep Research Agent API.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class ResearchRequest(BaseModel):
    """Model for research request."""
    question: str = Field(..., description="The research question", min_length=10)
    research_id: str = Field(..., description="Unique research identifier")
    depth: str = Field("medium", description="Research depth: shallow, medium, deep")
    max_iterations: int = Field(3, description="Maximum research iterations", ge=1, le=5)
    source_types: Optional[List[str]] = Field(None, description="Preferred source types")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)

    class Config:
        schema_extra = {
            "example": {
                "question": "What are the latest developments in renewable energy storage?",
                "research_id": "research_12345",
                "depth": "deep",
                "max_iterations": 3,
                "source_types": ["academic", "news", "industry"]
            }
        }


class SubQuestion(BaseModel):
    """Model for sub-question."""
    id: str
    question: str
    priority: int  # 1=highest
    status: str = "pending"  # pending, researching, completed


class Source(BaseModel):
    """Model for research source."""
    url: str
    title: str
    snippet: str
    source_type: str  # academic, news, blog, etc.
    credibility_score: float  # 0-1
    date: Optional[str] = None
    accessed_at: datetime = Field(default_factory=datetime.now)


class Finding(BaseModel):
    """Model for research finding."""
    sub_question_id: str
    finding: str
    sources: List[Source]
    confidence: float  # 0-1
    validated: bool = False


class ValidationResult(BaseModel):
    """Model for fact validation."""
    claim: str
    verified: bool
    confidence: float
    conflicting_sources: List[str] = []
    supporting_sources: List[str] = []


class ResearchStep(BaseModel):
    """Model for individual research step."""
    agent_name: str
    action: str
    input_data: str
    output_data: str
    timestamp: float
    duration: float
    metadata: Dict[str, Any] = {}


class ResearchReport(BaseModel):
    """Model for final research report."""
    research_id: str
    question: str
    executive_summary: str
    findings: List[Finding]
    citations: List[Source]
    confidence_score: float
    completeness: float  # % of sub-questions answered
    research_steps: List[ResearchStep]
    knowledge_gaps: List[str]
    recommendations: List[str]
    generated_at: datetime = Field(default_factory=datetime.now)


class ResearchResponse(BaseModel):
    """Model for research response."""
    research_id: str
    status: str  # planning, researching, validating, synthesizing, complete
    progress: float  # 0-1
    current_step: str
    report: Optional[ResearchReport] = None
    steps_completed: int
    total_steps: int

    class Config:
        schema_extra = {
            "example": {
                "research_id": "research_12345",
                "status": "researching",
                "progress": 0.45,
                "current_step": "Web search for sub-question 2",
                "steps_completed": 9,
                "total_steps": 20
            }
        }


class ResearchStatus(BaseModel):
    """Model for research status check."""
    research_id: str
    status: str
    progress: float
    current_agent: str
    eta_seconds: Optional[int] = None
    sub_questions: List[SubQuestion]


class HealthResponse(BaseModel):
    """Model for health check."""
    status: str
    message: str
    timestamp: datetime = Field(default_factory=datetime.now)
    components: Dict[str, str] = {}
