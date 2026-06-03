"""Job management routes."""
from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
from database.connection import get_supabase
from services.auth_service import get_current_user
from schemas.job import JobCreate, JobResponse

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post("/create", summary="Create a new job posting")
async def create_job(
    body: JobCreate,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()
    job_data = body.model_dump()
    job_data["created_by"] = current_user.get("sub")
    result = db.table("jobs").insert(job_data).execute()
    return {"message": "Job created successfully", "job": result.data[0]}


@router.get("/list", summary="List all job postings")
async def list_jobs(
    status: Optional[str] = None,
    department: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()
    query = db.table("jobs").select("*").order("created_at", desc=True)
    if status:
        query = query.eq("status", status)
    if department:
        query = query.eq("department", department)
    result = query.execute()
    return {"jobs": result.data, "total": len(result.data)}


@router.get("/{job_id}", summary="Get job details")
async def get_job(
    job_id: str,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()
    result = db.table("jobs").select("*").eq("id", job_id).single().execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Job not found")
    return result.data


@router.put("/{job_id}", summary="Update a job posting")
async def update_job(
    job_id: str,
    body: JobCreate,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()
    db.table("jobs").update(body.model_dump()).eq("id", job_id).execute()
    return {"message": "Job updated successfully"}


@router.delete("/{job_id}", summary="Delete a job posting")
async def delete_job(
    job_id: str,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()
    db.table("jobs").delete().eq("id", job_id).execute()
    return {"message": "Job deleted successfully"}
