import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel, Field

load_dotenv()


# 1. Pydantic Schema (from Day 1)
class ResumeAnalysis(BaseModel):
    score: int = Field(description="Match score from 0 to 100 based strictly on explicit skill matches.")
    matched_skills: list[str] = Field(description="Skills explicitly present in both the resume and JD.")
    missing_skills: list[str] = Field(description="Skills required or preferred in the JD but missing from the resume.")
    summary: str = Field(description="A concise 2-3 sentence assessment of the candidate's fit.")


# 2. Helper function to read external text files
def load_text(filepath: str) -> str:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Could not find file: {filepath}")
    return path.read_text(encoding="utf-8").strip()


def analyze_resume(resume_text: str, jd_text: str) -> ResumeAnalysis | None:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing. Check your .env file.")

    client = genai.Client(api_key=api_key)

    # 3. System Instruction & Low Temperature (Block 1 concepts)
    config = types.GenerateContentConfig(
        system_instruction=(
            "You are an experienced technical recruiter. "
            "Compare the candidate's resume strictly against the job description. "
            "Only count skills that are explicitly mentioned—do not assume or invent skills. "
            "Be objective and consistent in your scoring."
        ),
        temperature=0.0,
        response_mime_type="application/json",
        response_schema=ResumeAnalysis,
    )

    user_prompt = f"""
    === JOB DESCRIPTION ===
    {jd_text}

    === CANDIDATE RESUME ===
    {resume_text}
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=user_prompt,
            config=config,
        )
        return ResumeAnalysis.model_validate_json(response.text)

    except APIError as e:
        print(f"Gemini API Error: {e}")
        return None
    except Exception as e:
        print(f"Unexpected Error: {e}")
        return None


if __name__ == "__main__":
    try:
        resume = load_text("sample_resume.txt")
        jd = load_text("sample_jd.txt")
        print("Analyzing resume against job description...\n")

        result = analyze_resume(resume, jd)
        if result:
            print(f"Match Score: {result.score}/100")
            print(f"Matched Skills: {', '.join(result.matched_skills)}")
            print(f"Missing Skills: {', '.join(result.missing_skills)}")
            print(f"\nSummary:\n{result.summary}")

    except (FileNotFoundError, ValueError) as e:
        print(f"Setup Error: {e}")