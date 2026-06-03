"""Candidate ranking routes."""
from fastapi import APIRouter, Depends, HTTPException
from database.connection import get_supabase
from services.auth_service import get_current_user
from agents.ranking_agent import CandidateRankingAgent
from schemas.ranking import RankRequest

router = APIRouter(tags=["Ranking"])
ranking_agent = CandidateRankingAgent()


@router.post("/rank", summary="Rank candidates for a job using AI")
async def rank_candidates(
    body: RankRequest,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()

    # Fetch job
    job_res = db.table("jobs").select("*").eq("id", body.job_id).single().execute()
    if not job_res.data:
        raise HTTPException(status_code=404, detail="Job not found")
    job = job_res.data

    # Fetch candidates
    if body.candidate_ids:
        candidates_res = db.table("candidates").select("*").in_("id", body.candidate_ids).execute()
    else:
        candidates_res = db.table("candidates").select("*").eq("status", "active").execute()

    candidates = candidates_res.data
    if not candidates:
        raise HTTPException(status_code=404, detail="No candidates found")

    rankings = []
    for candidate in candidates:
        score_data = ranking_agent.rank(candidate, job)

        # Upsert score record
        score_record = {
            "candidate_id": candidate["id"],
            "job_id": body.job_id,
            "score": score_data.get("overall_score", 0),
            "skills_match": score_data.get("skills_match", 0),
            "experience_match": score_data.get("experience_match", 0),
            "education_match": score_data.get("education_match", 0),
            "certifications_match": score_data.get("certifications_match", 0),
            "explanation": score_data.get("explanation", ""),
        }
        db.table("candidate_scores").upsert(score_record, on_conflict="candidate_id,job_id").execute()

        rankings.append({
            "candidate_id": candidate["id"],
            "candidate_name": candidate["name"],
            "candidate_email": candidate["email"],
            **score_data,
        })

    # Sort by overall score descending
    rankings.sort(key=lambda x: x.get("overall_score", 0), reverse=True)
    for i, r in enumerate(rankings):
        r["rank"] = i + 1

    return {
        "job_id": body.job_id,
        "job_title": job["title"],
        "rankings": rankings,
        "total_candidates": len(rankings),
    }


@router.get("/rank/{job_id}", summary="Get existing rankings for a job")
async def get_rankings(
    job_id: str,
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()
    result = db.table("candidate_scores")\
        .select("*, candidates(name, email, skills)")\
        .eq("job_id", job_id)\
        .order("score", desc=True)\
        .execute()
    return {"rankings": result.data, "total": len(result.data)}
