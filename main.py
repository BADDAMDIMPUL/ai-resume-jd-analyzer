from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

# 1. Load your secret key from .env
load_dotenv()

# 2. Define the strict JSON blueprint (Schema)


class MatchReport(BaseModel):
    score: int
    matched_skills: list[str]
    missing_skills: list[str]
    summary: str


# 3. Create the Gemini client
client = genai.Client()

# 4. Sample hardcoded Resume and Job Description
resume = """
Baddam Dimpul Reddy
Skills: Python, SQL, C, HTML, CSS, Git
Education: Recent Graduate
"""

job_description = """
Role: Junior AI/Python Developer
Requirements: Python, SQL, FastAPI, Git, Docker
"""

# 5. Build the prompt
prompt = f"""
Compare this resume against the job description.
Give a match score from 0 to 100, list matched_skills, list missing_skills, and write a one-sentence summary.

Resume:
{resume}

Job Description:
{job_description}
"""

# 6. Send the request with Structured Output enabled
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=MatchReport,
    ),
)

# 7. Print the raw JSON string from Gemini
print("--- Raw JSON String ---")
print(response.text)

# 8. Access it as a real, typed Python object
report = response.parsed
print("\n--- Parsed Python Object ---")
print("Score:", report.score)
print("Matched:", report.matched_skills)
print("Missing:", report.missing_skills)
print("Summary:", report.summary)
