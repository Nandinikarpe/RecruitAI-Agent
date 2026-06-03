"""Interview generation and evaluation routes."""
from fastapi import APIRouter, Depends, HTTPException
from database.connection import get_supabase
from services.auth_service import get_current_user
from agents.interview_agent import InterviewAgent
from schemas.interview import InterviewGenerateRequest, InterviewEvaluateRequest

router = APIRouter(prefix="/interview", tags=["Interviews"])
interview_agent = InterviewAgent()


@router.post("/generate", summary="Generate interview questions for a candidate")
async def generate_interview(
    body: InterviewGenerateRequest,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()

    # Fetch job and candidate
    job_res = db.table("jobs").select("*").eq("id", body.job_id).single().execute()
    if not job_res.data:
        raise HTTPException(status_code=404, detail="Job not found")

    candidate_res = db.table("candidates").select("*").eq("id", body.candidate_id).single().execute()
    if not candidate_res.data:
        raise HTTPException(status_code=404, detail="Candidate not found")

    job = job_res.data
    candidate = candidate_res.data

    # Generate questions
    questions = interview_agent.generate_questions(
        job=job,
        candidate=candidate,
        round_type=body.round_type,
        difficulty=body.difficulty,
        num_questions=body.num_questions,
    )

    # Store interview record
    interview_record = {
        "candidate_id": body.candidate_id,
        "job_id": body.job_id,
        "round_type": body.round_type,
        "questions": questions,
        "answers": [],
        "scores": {},
        "strengths": [],
        "weaknesses": [],
        "status": "pending",
    }
    result = db.table("interviews").insert(interview_record).execute()

    return {
        "interview_id": result.data[0]["id"],
        "candidate_name": candidate["name"],
        "job_title": job["title"],
        "round_type": body.round_type,
        "difficulty": body.difficulty,
        "questions": questions,
        "message": "Interview questions generated successfully",
    }


@router.post("/evaluate", summary="Evaluate candidate interview answers")
async def evaluate_interview(
    body: InterviewEvaluateRequest,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()

    # Fetch interview
    interview_res = db.table("interviews").select("*").eq("id", body.interview_id).single().execute()
    if not interview_res.data:
        raise HTTPException(status_code=404, detail="Interview not found")
    interview = interview_res.data

    # Fetch job
    job_res = db.table("jobs").select("*").eq("id", interview["job_id"]).single().execute()
    job = job_res.data or {}

    # Evaluate
    evaluation = interview_agent.evaluate_answers(
        job=job,
        round_type=interview["round_type"],
        questions=interview["questions"],
        answers=body.answers,
    )

    # Update interview record
    update_data = {
        "answers": body.answers,
        "scores": evaluation.get("question_scores", {}),
        "overall_score": evaluation.get("overall_score", 0),
        "recommendation": evaluation.get("recommendation"),
        "strengths": evaluation.get("strengths", []),
        "weaknesses": evaluation.get("weaknesses", []),
        "status": "completed",
    }
    db.table("interviews").update(update_data).eq("id", body.interview_id).execute()

    return {
        "interview_id": body.interview_id,
        "evaluation": evaluation,
        "message": "Interview evaluated successfully",
    }


@router.get("/list", summary="List all interviews")
async def list_interviews(
    candidate_id: str = None,
    job_id: str = None,
    status: str = None,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()
    query = db.table("interviews").select("*, candidates(name, email), jobs(title)").order("created_at", desc=True)
    if candidate_id:
        query = query.eq("candidate_id", candidate_id)
    if job_id:
        query = query.eq("job_id", job_id)
    if status:
        query = query.eq("status", status)
    result = query.execute()
    return {"interviews": result.data, "total": len(result.data)}


@router.get("/{interview_id}", summary="Get interview details")
async def get_interview(
    interview_id: str,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()
    result = db.table("interviews").select("*").eq("id", interview_id).single().execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Interview not found")
    return result.data
