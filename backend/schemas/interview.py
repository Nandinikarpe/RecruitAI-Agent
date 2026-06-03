"""Interview Pydantic schemas."""
from pydantic import BaseModel
from typing import Optional, List, Any, Dict
from datetime import datetime


class InterviewGenerateRequest(BaseModel):
    candidate_id: str
    job_id: str
    round_type: str  # hr | technical | behavioral
    difficulty: Optional[str] = "medium"  # easy | medium | hard
    num_questions: Optional[int] = 5


class InterviewEvaluateRequest(BaseModel):
    interview_id: str
    answers: List[Dict[str, Any]]  # [{question_index: int, answer: str}]


class InterviewResponse(BaseModel):
    id: str
    candidate_id: str
    job_id: str
    round_type: str
    questions: List[Any]
    answers: List[Any]
    scores: Dict[str, Any]
    overall_score: Optional[float]
    recommendation: Optional[str]
    strengths: List[Any]
    weaknesses: List[Any]
    status: str
    created_at: Optional[datetime]
