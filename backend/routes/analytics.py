"""Analytics routes."""
from fastapi import APIRouter, Depends
from database.connection import get_supabase
from services.auth_service import get_current_user
from agents.analytics_agent import AnalyticsAgent

router = APIRouter(prefix="/analytics", tags=["Analytics"])
analytics_agent = AnalyticsAgent()


@router.get("", summary="Get recruitment analytics and AI insights")
async def get_analytics(
    current_user: dict = Depends(get_current_user),
):
    db = get_supabase()

    # Aggregate stats
    candidates = db.table("candidates").select("id, status, skills, created_at").execute()
    jobs = db.table("jobs").select("id, department, status").execute()
    interviews = db.table("interviews").select("id, status, recommendation").execute()
    scores = db.table("candidate_scores").select("score").execute()
    emails = db.table("emails").select("id, email_type, status").execute()

    total_candidates = len(candidates.data)
    total_jobs = len(jobs.data)
    interviews_scheduled = len([i for i in interviews.data if i["status"] in ["pending", "in_progress"]])
    selected = len([c for c in candidates.data if c["status"] == "hired"])
    rejected = len([c for c in candidates.data if c["status"] == "rejected"])

    all_scores = [s["score"] for s in scores.data if s["score"] is not None]
    avg_score = round(sum(all_scores) / len(all_scores), 2) if all_scores else 0

    # Top skills
    all_skills = []
    for c in candidates.data:
        skills = c.get("skills") or []
        if isinstance(skills, list):
            all_skills.extend(skills)
    from collections import Counter
    skill_counts = Counter(all_skills).most_common(10)
    top_skills = [s[0] for s in skill_counts]

    # Departments
    departments = list(set(j["department"] for j in jobs.data if j.get("department")))

    # Score distribution
    score_distribution = {"0-25": 0, "26-50": 0, "51-75": 0, "76-100": 0}
    for s in all_scores:
        if s <= 25:
            score_distribution["0-25"] += 1
        elif s <= 50:
            score_distribution["26-50"] += 1
        elif s <= 75:
            score_distribution["51-75"] += 1
        else:
            score_distribution["76-100"] += 1

    # Interview outcomes
    hire_count = len([i for i in interviews.data if i.get("recommendation") == "hire"])
    reject_count = len([i for i in interviews.data if i.get("recommendation") == "reject"])
    completed_interviews = len([i for i in interviews.data if i["status"] == "completed"])
    interview_success_rate = round((hire_count / completed_interviews * 100), 1) if completed_interviews > 0 else 0

    stats = {
        "total_candidates": total_candidates,
        "total_jobs": total_jobs,
        "interviews_scheduled": interviews_scheduled,
        "selected_candidates": selected,
        "rejected_candidates": rejected,
        "avg_match_score": avg_score,
        "top_skills": top_skills,
        "departments": departments,
    }

    # Generate AI insights
    ai_insights = analytics_agent.generate_insights(stats)

    # Email stats
    email_stats = {
        "total_sent": len([e for e in emails.data if e["status"] == "sent"]),
        "by_type": {},
    }
    for e in emails.data:
        t = e.get("email_type", "unknown")
        email_stats["by_type"][t] = email_stats["by_type"].get(t, 0) + 1

    return {
        "summary": {
            "total_candidates": total_candidates,
            "total_jobs": total_jobs,
            "interviews_scheduled": interviews_scheduled,
            "selected_candidates": selected,
            "rejected_candidates": rejected,
            "avg_match_score": avg_score,
            "interview_success_rate": interview_success_rate,
        },
        "skill_distribution": dict(skill_counts),
        "score_distribution": score_distribution,
        "job_departments": {j["department"]: 0 for j in jobs.data},
        "email_stats": email_stats,
        "ai_insights": ai_insights,
        "top_skills": top_skills,
    }
