# AI Resume & JD Analyzer

A Python tool that compares a resume against a job description using the Gemini API and returns structured JSON feedback via Pydantic.

## Day 1 Progress
- Set up isolated Python `venv` and `.env` / `.gitignore` security
- Connected to Gemini (`gemini-3.5-flash-lite`) via `google-genai`
- Defined a `MatchReport` Pydantic schema (`score`, `matched_skills`, `missing_skills`, `summary`) for structured JSON output

## Setup & Run
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install google-genai pydantic python-dotenv
python main.py