"""
CareerOS Backend — Pydantic Request/Response Models
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Any


# ── Request Models ──────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str = Field(..., description="User's message")
    session_id: Optional[str] = Field(None, description="Session identifier")
    profile: Optional[dict] = Field(default_factory=dict, description="Accumulated user profile")
    conversation_history: Optional[List[dict]] = Field(default_factory=list)


class RefineRequest(BaseModel):
    refinement_message: str = Field(..., description="User's refinement/pushback message")
    current_profile: dict = Field(default_factory=dict, description="Current user profile")
    current_recommendations: Optional[List[dict]] = Field(default_factory=list)
    conversation_history: Optional[List[dict]] = Field(default_factory=list)


# ── Response Models ─────────────────────────────────────────

class TraceStep(BaseModel):
    step: str
    agent: str
    status: str  # "pending" | "active" | "complete" | "warning"
    message: str


class CourseRecommendation(BaseModel):
    name: str
    provider: str
    type: str  # "course" | "certification"
    cost_category: str  # "free" | "paid"
    approximate_cost: str
    url: str
    relevance_reason: str = ""


class CareerRecommendation(BaseModel):
    career_id: str
    career_name: str
    compatibility_score: int  # 0–100
    description: str
    why_matches: str
    matched_skills: List[str]
    skill_gaps: List[str]
    entry_level_roles: List[str]
    recommended_courses: List[CourseRecommendation]
    coding_intensity: str
    time_estimate: str = ""


class ChatResponse(BaseModel):
    message: str
    trace: List[TraceStep] = []
    needs_follow_up: bool = False
    follow_up_question: Optional[str] = None
    recommendations: List[CareerRecommendation] = []
    updated_profile: dict = {}
    stage: str = "intake"  # "intake" | "analyzing" | "recommendations"
    provider: str = "gemini"
    error: Optional[str] = None
