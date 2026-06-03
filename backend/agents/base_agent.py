"""Base agent class for all RecruitAI agents."""
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


class BaseAgent:
    """Base class providing shared Gemini model access."""

    def __init__(self, model_name: str = "gemini-1.5-flash"):
        self.model = genai.GenerativeModel(model_name)
        self.name = self.__class__.__name__

    def _generate(self, prompt: str) -> str:
        """Send a prompt to Gemini and return the text response."""
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            raise RuntimeError(f"[{self.name}] Gemini API error: {e}")

    def _generate_json(self, prompt: str) -> str:
        """Generate content and strip markdown code fences if present."""
        raw = self._generate(prompt)
        # Strip ```json ... ``` wrappers if present
        if raw.startswith("```"):
            lines = raw.split("\n")
            raw = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])
        return raw.strip()
