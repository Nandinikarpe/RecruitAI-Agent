"""Candidate Ranking Agent - scores and ranks candidates against a job."""
import json
from .base_agent import BaseAgent


class CandidateRankingAgent(BaseAgent):
    """Compares candidate profiles against job requirements and generates scores."""

    PROMPT_TEMPLATE = """
You are an expert recruitment analyst. Evaluate how well this candidate matches the job requirements.

JOB REQUIREMENTS:
Title: {job_title}
Department: {department}
Required Skills: {skills_required}
Experience Required: {experience_required}
Description: {job_description}

CANDIDATE PROFILE:
Name: {candidate_name}
Skills: {candidate_skills}
Education: {candidate_education}
Experience: {candidate_experience}
Certifications: {candidate_certifications}
Total Experience: {total_experience} years

Score each dimension from 0-100 and return ONLY valid JSON:
{{
  "overall_score": 85,
  "skills_match": 90,
  "experience_match": 80,
  "education_match": 85,
  "certifications_match": 70,
  "explanation": "Detailed explanation of the match (2-3 sentences)",
  "matched_skills": ["skill1", "skill2"],
  "missing_skills": ["skill3"],
  "strengths": ["strength1", "strength2"],
  "concerns": ["concern1"]
}}

Be objective and precise. Overall score should reflect weighted average (skills 40%, experience 30%, education 20%, certifications 10%).
"""

    def rank(self, candidate: dict, job: dict) -> dict:
        """Score a candidate against a job and return ranking data."""
        prompt = self.PROMPT_TEMPLATE.format(
            job_title=job.get("title", ""),
            department=job.get("department", ""),
            skills_required=", ".join(job.get("skills_required", [])),
            experience_required=job.get("experience_required", "Not specified"),
            job_description=job.get("description", "")[:1000],
            candidate_name=candidate.get("name", ""),
            candidate_skills=", ".join(candidate.get("skills", [])),
            candidate_education=json.dumps(candidate.get("education", [])),
            candidate_experience=json.dumps(candidate.get("experience", [])),
            candidate_certifications=", ".join(candidate.get("certifications", [])),
            total_experience=candidate.get("total_experience_years", 0),
        )
        raw = self._generate_json(prompt)
        try:
            result = json.loads(raw)
            # Clamp scores to 0-100
            for key in ["overall_score", "skills_match", "experience_match", "education_match", "certifications_match"]:
                if key in result:
                    result[key] = max(0, min(100, float(result[key])))
            return result
        except json.JSONDecodeError:
            return {
                "overall_score": 0,
                "skills_match": 0,
                "experience_match": 0,
                "education_match": 0,
                "certifications_match": 0,
                "explanation": "Could not evaluate candidate",
                "matched_skills": [],
                "missing_skills": [],
                "strengths": [],
                "concerns": []
            }
