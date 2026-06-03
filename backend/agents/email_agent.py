"""Email Automation Agent - generates professional recruitment emails."""
import json
from .base_agent import BaseAgent


class EmailAutomationAgent(BaseAgent):
    """Generates personalized recruitment emails for various stages."""

    TEMPLATES = {
        "interview_invitation": """
Generate a professional interview invitation email.

Candidate Name: {candidate_name}
Job Title: {job_title}
Company: RecruitAI Pro
Interview Round: {round_type}
Interview Date/Time: {interview_datetime}
Additional Info: {additional_info}

Return ONLY valid JSON:
{{
  "subject": "Interview Invitation - {job_title} at RecruitAI Pro",
  "body": "Full email body here (professional, warm, clear)"
}}
""",
        "offer_letter": """
Generate a professional job offer letter email.

Candidate Name: {candidate_name}
Job Title: {job_title}
Department: {department}
Salary: {salary}
Start Date: {start_date}

Return ONLY valid JSON:
{{
  "subject": "Job Offer - {job_title} at RecruitAI Pro",
  "body": "Full offer letter email body"
}}
""",
        "rejection": """
Generate a professional, empathetic rejection email.

Candidate Name: {candidate_name}
Job Title: {job_title}
Feedback: {feedback}

Return ONLY valid JSON:
{{
  "subject": "Application Update - {job_title} at RecruitAI Pro",
  "body": "Full rejection email body (kind, encouraging, professional)"
}}
""",
        "follow_up": """
Generate a professional follow-up email.

Candidate Name: {candidate_name}
Job Title: {job_title}
Context: {context}

Return ONLY valid JSON:
{{
  "subject": "Following Up - {job_title} Application",
  "body": "Full follow-up email body"
}}
""",
    }

    def generate_email(self, email_type: str, **kwargs) -> dict:
        """Generate an email of the specified type."""
        template = self.TEMPLATES.get(email_type)
        if not template:
            raise ValueError(f"Unknown email type: {email_type}")

        # Fill in template with provided kwargs, use defaults for missing
        defaults = {
            "candidate_name": "Candidate",
            "job_title": "Position",
            "department": "Department",
            "round_type": "Interview",
            "interview_datetime": "TBD",
            "additional_info": "",
            "salary": "Competitive",
            "start_date": "TBD",
            "feedback": "",
            "context": "",
        }
        defaults.update(kwargs)

        prompt = template.format(**defaults)
        raw = self._generate_json(prompt)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {
                "subject": f"Regarding your application for {kwargs.get('job_title', 'the position')}",
                "body": f"Dear {kwargs.get('candidate_name', 'Candidate')},\n\nThank you for your interest.\n\nBest regards,\nRecruitAI Pro Team"
            }
