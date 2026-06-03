"""Candidate Pydantic schemas."""
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Any
from datetime import datetime


class CandidateCreate(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None


class CandidateResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: Optional[str]
    skills: List[Any] = []
    education: List[Any] = []
    experience: List[Any] = []
    certifications: List[Any] = []
    resume_url: Optional[str]
    status: str
    created_at: Optional[datetime]


class ResumeUploadResponse(BaseModel):
    candidate_id: str
    resume_id: str
    parsed_data: dict
    message: str
