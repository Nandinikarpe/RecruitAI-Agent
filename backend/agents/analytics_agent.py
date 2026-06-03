"""Analytics Agent - generates hiring insights and recruitment statistics."""
import json
from .base_agent import BaseAgent


class AnalyticsAgent(BaseAgent):
    """Analyzes recruitment data and generates actionable insights."""

    INSIGHTS_PROMPT = """
You are a recruitment analytics expert. Analyze this recruitment data and generate insights.

Recruitment Statistics:
- Total Candidates: {total_candidates}
- Total Jobs: {total_jobs}
- Interviews Scheduled: {interviews_scheduled}
- Selected Candidates: {selected_candidates}
- Rejected Candidates: {rejected_candidates}
- Average Match Score: {avg_match_score}
- Top Skills in Demand: {top_skills}
- Departments Hiring: {departments}

Generate actionable insights and return ONLY valid JSON:
{{
  "hiring_funnel": {{
    "applied": {total_candidates},
    "screened": {screened},
    "interviewed": {interviews_scheduled},
    "selected": {selected_candidates},
    "rejected": {rejected_candidates}
  }},
  "insights": [
    "Insight 1 about recruitment efficiency",
    "Insight 2 about skill gaps",
    "Insight 3 about hiring trends"
  ],
  "recommendations": [
    "Recommendation 1",
    "Recommendation 2"
  ],
  "interview_success_rate": 45.5,
  "recruitment_efficiency_score": 72,
  "skill_demand_analysis": "Brief analysis of skill trends",
  "bottleneck": "Where the pipeline is losing most candidates"
}}
"""

    def generate_insights(self, stats: dict) -> dict:
        """Generate recruitment insights from statistics."""
        screened = int(stats.get("total_candidates", 0) * 0.7)
        prompt = self.INSIGHTS_PROMPT.format(
            total_candidates=stats.get("total_candidates", 0),
            total_jobs=stats.get("total_jobs", 0),
            interviews_scheduled=stats.get("interviews_scheduled", 0),
            selected_candidates=stats.get("selected_candidates", 0),
            rejected_candidates=stats.get("rejected_candidates", 0),
            avg_match_score=stats.get("avg_match_score", 0),
            top_skills=", ".join(stats.get("top_skills", [])),
            departments=", ".join(stats.get("departments", [])),
            screened=screened,
        )
        raw = self._generate_json(prompt)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {
                "hiring_funnel": stats,
                "insights": ["Data analysis in progress"],
                "recommendations": ["Continue monitoring pipeline"],
                "interview_success_rate": 0,
                "recruitment_efficiency_score": 0,
                "skill_demand_analysis": "Insufficient data",
                "bottleneck": "Unknown"
            }
