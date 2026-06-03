"""Resume Screening Agent - extracts structured data from resume text."""
import json
from .base_agent import BaseAgent


class ResumeScreeningAgent(BaseAgent):
    """Parses raw resume text and extracts structured candidate profile."""

    PROMPT_TEMPLATE = """
You are an expert HR resume parser. Analyze the following resume text and extract structured information.

Resume Text:
---
{resume_text}
---

Return ONLY a valid JSON object with this exact structure (no extra text):
{{
  "name": "Full Name",
  "email": "email@example.com",
  "phone": "+1234567890",
  "skills": ["skill1", "skill2", "skill3"],
  "education": [
    {{
      "degree": "Bachelor of Science",
      "field": "Computer Science",
      "institution": "University Name",
      "year": "2020"
    }}
  ],
  "experience": [
    {{
      "title": "Job Title",
      "company": "Company Name",
      "duration": "2 years",
      "start_date": "2021-01",
      "end_date": "2023-01",
      "description": "Key responsibilities and achievements"
    }}
  ],
  "certifications": ["Certification 1", "Certification 2"],
  "summary": "Brief professional summary",
  "total_experience_years": 3
}}

Rules:
- Extract ALL skills mentioned (technical and soft skills)
- If a field is not found, use null or empty array
- Dates should be in YYYY-MM format when possible
- Be thorough and accurate
"""

    def parse(self, resume_text: str) -> dict:
        """Parse resume text and return structured candidate data."""
        prompt = self.PROMPT_TEMPLATE.format(resume_text=resume_text[:8000])
        raw = self._generate_json(prompt)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # Fallback: return minimal structure
            return {
                "name": "Unknown",
                "email": None,
                "phone": None,
                "skills": [],
                "education": [],
                "experience": [],
                "certifications": [],
                "summary": resume_text[:200],
                "total_experience_years": 0,
                "parse_error": "Could not fully parse resume"
            }
