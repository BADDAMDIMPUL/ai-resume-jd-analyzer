# AI Resume & JD Analyzer

A Python tool that compares a resume against a job description using the Gemini API and returns structured JSON feedback via Pydantic.

## Day 1 Progress
- Set up isolated Python `venv` and `.env` / `.gitignore` security
- Connected to Gemini (`gemini-3.5-flash-lite`) via `google-genai`
- Defined a `ResumeAnalysis` Pydantic schema (`score`, `matched_skills`, `missing_skills`, `summary`) for structured JSON output

## Day 2 Progress
- Refactored hardcoded text into external input files (`sample_resume.txt` and `sample_jd.txt`) with a `load_text()` helper
- Added `system_instruction` and `temperature=0.0` via `types.GenerateContentConfig` for consistent, objective scoring
- Added `try...except` error handling for missing files and Gemini API errors

## Day 3 Progress
- Organized inputs into a dedicated `samples/` folder (`samples/sample_jd.txt` and `samples/resumes/`)
- Added `call_gemini_with_retry()` with exponential backoff (`2s`, `4s`) to handle transient API errors like `503 UNAVAILABLE`
- Added `save_report()` to export each validated Pydantic result as a timestamped JSON file in `reports/` (added to `.gitignore`)
- Upgraded `main.py` to **Batch Mode** to analyze multiple `.txt` resumes in `samples/resumes/` and print a ranked candidate summary

## Project Structure
- `main.py` — Core analyzer, retry helper, JSON report saver, and batch runner
- `samples/sample_jd.txt` — Target job description
- `samples/resumes/` — Candidate resume `.txt` files (e.g., `candidate_a.txt`, `candidate_b.txt`)
- `reports/` — Generated timestamped JSON reports (gitignored)

## Setup & Run
1. Add your Gemini API key to a `.env` file:
   ```env
   GEMINI_API_KEY=your_api_key_here