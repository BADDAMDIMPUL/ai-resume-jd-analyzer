# AI Resume & JD Analyzer

A Python tool that compares a resume against a job description using the Gemini API and returns structured JSON feedback via Pydantic.

## Day 1 Progress
- Set up isolated Python `venv` and `.env` / `.gitignore` security
- Connected to Gemini (`gemini-3.5-flash-lite`) via `google-genai`
- Defined a `MatchReport` Pydantic schema (`score`, `matched_skills`, `missing_skills`, `summary`) for structured JSON output

## Day 2 Progress
- Refactored hardcoded text into external input files (`sample_resume.txt` and `sample_jd.txt`) with a `load_text()` helper
- Added `system_instruction` and `temperature=0.0` via `types.GenerateContentConfig` for consistent, objective scoring
- Added HTTP timeout configuration (`20000` ms) and `try...except` error handling for missing files and Gemini API errors

## Setup & Run
1. Add your Gemini API key to a `.env` file:
   ```env
   GEMINI_API_KEY=your_api_key_here