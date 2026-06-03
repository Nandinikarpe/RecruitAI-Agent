"""Interview Agent - generates interview questions and evaluates answers."""
import json
from .base_agent import BaseAgent


class InterviewAgent(BaseAgent):
    """Generates tailored interview questions and evaluates candidate answers."""

    QUESTION_PROMPT = """
You are an expert interviewer. Generate {num_questions} {round_type} interview questions for this role.

Job Title: {job_title}
Department: {department}
Required Skills: {skills_required}
Candidate Skills: {candidate_skills}
Difficulty Level: {difficulty}

Round Type Guidelines:
- hr: Focus on communication, personality, teamwork, culture fit, career goals
- technical: Focus on domain-specific technical knowledge, problem-solving, coding concepts
- behavioral: Focus on STAR-method situations, past experiences, decision-making

Return ONLY valid JSON array:
[
  {{
    "id": 1,
    "question": "Question text here",
    "type": "{round_type}",
    "difficulty": "{difficulty}",
    "expected_keywords": ["keyword1", "keyword2"],
    "max_score": 10
  }}
]
"""

    EVALUATION_PROMPT = """
You are an expert interview evaluator. Evaluate the candidate's answers to these interview questions.

Job Title: {job_title}
Round Type: {round_type}

Questions and Answers:
{qa_pairs}

Evaluate each answer and return ONLY valid JSON:
{{
  "question_scores": [
    {{
      "question_id": 1,
      "score": 8,
      "max_score": 10,
      "feedback": "Brief feedback on this answer"
    }}
  ],
  "overall_score": 75,
  "strengths": ["strength1", "strength2", "strength3"],
  "weaknesses": ["weakness1", "weakness2"],
  "recommendation": "hire",
  "summary": "Overall evaluation summary in 2-3 sentences"
}}

Recommendation must be one of: hire, reject, hold
Be fair, objective, and constructive.
"""

    def generate_questions(
        self,
        job: dict,
        candidate: dict,
        round_type: str,
        difficulty: str = "medium",
        num_questions: int = 5,
    ) -> list:
        """Generate interview questions for a candidate."""
        prompt = self.QUESTION_PROMPT.format(
            num_questions=num_questions,
            round_type=round_type,
            job_title=job.get("title", ""),
            department=job.get("department", ""),
            skills_required=", ".join(job.get("skills_required", [])),
            candidate_skills=", ".join(candidate.get("skills", [])),
            difficulty=difficulty,
        )
        raw = self._generate_json(prompt)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return []

    def evaluate_answers(self, job: dict, round_type: str, questions: list, answers: list) -> dict:
        """Evaluate candidate answers and return scores + recommendation."""
        qa_pairs = []
        for i, q in enumerate(questions):
            answer_text = ""
            for a in answers:
                if a.get("question_index") == i:
                    answer_text = a.get("answer", "No answer provided")
                    break
            qa_pairs.append(f"Q{i+1}: {q.get('question', '')}\nA{i+1}: {answer_text}")

        prompt = self.EVALUATION_PROMPT.format(
            job_title=job.get("title", ""),
            round_type=round_type,
            qa_pairs="\n\n".join(qa_pairs),
        )
        raw = self._generate_json(prompt)
        try:
            result = json.loads(raw)
            result["overall_score"] = max(0, min(100, float(result.get("overall_score", 0))))
            return result
        except json.JSONDecodeError:
            return {
                "question_scores": [],
                "overall_score": 0,
                "strengths": [],
                "weaknesses": [],
                "recommendation": "hold",
                "summary": "Evaluation could not be completed"
            }
