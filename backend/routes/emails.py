"""Email automation routes."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from database.connection import get_supabase
from services.auth_service import get_current_user
from services.email_service import send_and_track
from agents.email_agent import EmailAutomationAgent

router = APIRouter(prefix="/emails", tags=["Emails"])
email_agent = EmailAutomationAgent()


class SendEmailRequest(BaseModel):
    candidate_id: str
    email_type: str  # interview_invitation | offer_letter | rejection | follow_up
    job_id: Optional[str] = None
    extra_data: Optional[dict] = {}


@router.post("/send", summary="Generate and send a recruitment email")
async def send_recruitment_email(
    body: SendEmailRequest,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()

    # Fetch candidate
    candidate_res = db.table("candidates").select("*").eq("id", body.candidate_id).single().execute()
    if not candidate_res.data:
        raise HTTPException(status_code=404, detail="Candidate not found")
    candidate = candidate_res.data

    # Fetch job if provided
    job = {}
    if body.job_id:
        job_res = db.table("jobs").select("*").eq("id", body.job_id).single().execute()
        job = job_res.data or {}

    # Build kwargs for email agent
    kwargs = {
        "candidate_name": candidate["name"],
        "job_title": job.get("title", "the position"),
        "department": job.get("department", ""),
        **(body.extra_data or {}),
    }

    # Generate email content
    email_content = email_agent.generate_email(body.email_type, **kwargs)

    # Send and track
    result = send_and_track(
        candidate_id=body.candidate_id,
        to_email=candidate["email"],
        subject=email_content["subject"],
        body=email_content["body"],
        email_type=body.email_type,
    )

    return {
        "message": f"Email {result['status']}",
        "email_id": result["email_id"],
        "status": result["status"],
        "subject": email_content["subject"],
    }


@router.get("/list", summary="List all sent emails")
async def list_emails(
    candidate_id: Optional[str] = None,
    email_type: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()
    query = db.table("emails").select("*, candidates(name, email)").order("created_at", desc=True)
    if candidate_id:
        query = query.eq("candidate_id", candidate_id)
    if email_type:
        query = query.eq("email_type", email_type)
    result = query.execute()
    return {"emails": result.data, "total": len(result.data)}
