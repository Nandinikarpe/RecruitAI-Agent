"""Job Pydantic schemas."""
from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime


class JobCreate(BaseModel):
    title: str
    department: str
    skills_required: List[str] = []
    experience_required: Optional[str] = None
    location: Optional[str] = None
    salary_range: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = "open"


class JobResponse(BaseModel):
    id: str
    title: str
    department: str
    skills_required: List[Any] = []
    experience_required: Optional[str]
    location: Optional[str]
    salary_range: Optional[str]
    description: Optional[str]
    status: str
    created_at: Optional[datetime]
