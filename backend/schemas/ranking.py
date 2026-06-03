"""Ranking Pydantic schemas."""
from pydantic import BaseModel
from typing import Optional, List


class RankRequest(BaseModel):
    job_id: str
    candidate_ids: Optional[List[str]] = None  # None = rank all candidates


class RankResult(BaseModel):
    candidate_id: str
    candidate_name: str
    score: float
    skills_match: float
    experience_match: float
    education_match: float
    certifications_match: float
    explanation: str
    rank: int


class RankResponse(BaseModel):
    job_id: str
    job_title: str
    rankings: List[RankResult]
    total_candidates: int
