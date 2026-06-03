"""Candidate management routes."""
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from typing import Optional
from database.connection import get_supabase
from services.auth_service import get_current_user
from services.resume_service import extract_resume_text
from agents.resume_agent import ResumeScreeningAgent

router = APIRouter(prefix="/candidate", tags=["Candidates"])
resume_agent = ResumeScreeningAgent()


@router.post("/upload", summary="Upload resume and create/update candidate profile")
async def upload_resume(
    file: UploadFile = File(...),
    candidate_name: Optional[str] = Form(None),
    candidate_email: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user),
):
    """Upload a resume (PDF/DOCX), parse it with AI, and store candidate data."""
    db = get_supabase()

    # Read file bytes
    file_bytes = await file.read()
    if len(file_bytes) > 10 * 1024 * 1024:  # 10MB limit
        raise HTTPException(status_code=413, detail="File too large. Max 10MB.")

    # Extract text
    try:
        raw_text = extract_resume_text(file_bytes, file.filename)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # AI parse
    parsed = resume_agent.parse(raw_text)

    # Use form data as override if provided
    name = candidate_name or parsed.get("name", "Unknown")
    email = candidate_email or parsed.get("email")

    if not email:
        raise HTTPException(status_code=400, detail="Could not extract email from resume. Please provide candidate_email.")

    # Upsert candidate
    candidate_data = {
        "name": name,
        "email": email,
        "phone": parsed.get("phone"),
        "skills": parsed.get("skills", []),
        "education": parsed.get("education", []),
        "experience": parsed.get("experience", []),
        "certifications": parsed.get("certifications", []),
    }

    existing = db.table("candidates").select("id").eq("email", email).execute()
    if existing.data:
        candidate_id = existing.data[0]["id"]
        db.table("candidates").update(candidate_data).eq("id", candidate_id).execute()
    else:
        result = db.table("candidates").insert(candidate_data).execute()
        candidate_id = result.data[0]["id"]

    # Store resume record
    resume_record = {
        "candidate_id": candidate_id,
        "file_name": file.filename,
        "file_type": file.content_type or "application/octet-stream",
        "parsed_data": parsed,
        "raw_text": raw_text[:5000],  # Store first 5000 chars
    }
    resume_result = db.table("resumes").insert(resume_record).execute()
    resume_id = resume_result.data[0]["id"]

    return {
        "candidate_id": candidate_id,
        "resume_id": resume_id,
        "parsed_data": parsed,
        "message": "Resume uploaded and parsed successfully",
    }


@router.get("/list", summary="List all candidates")
async def list_candidates(
    status: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()
    query = db.table("candidates").select("*").order("created_at", desc=True)
    if status:
        query = query.eq("status", status)
    result = query.execute()
    return {"candidates": result.data, "total": len(result.data)}


@router.get("/{candidate_id}", summary="Get candidate details")
async def get_candidate(
    candidate_id: str,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()
    result = db.table("candidates").select("*").eq("id", candidate_id).single().execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return result.data


@router.patch("/{candidate_id}/status", summary="Update candidate status")
async def update_status(
    candidate_id: str,
    status: str,
    current_user: dict = Depends(get_current_user),
):
    valid_statuses = ["active", "inactive", "hired", "rejected"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Status must be one of {valid_statuses}")
    db = get_supabase()
    db.table("candidates").update({"status": status}).eq("id", candidate_id).execute()
    return {"message": f"Candidate status updated to {status}"}
