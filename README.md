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

## Day 4 Progress
- Added edge-case test resumes (`edge_empty.txt`, `edge_gibberish.txt`, `edge_messy.txt`) to verify scoring resilience
- Added a local empty-file guardrail in `main.py` to skip blank or whitespace-only resumes before calling the Gemini API
- Added an automated `pytest` suite (`test_schema.py`) covering Pydantic schema validation, file loading, empty-file handling, and JSON report export

## Day 5 Progress
- Locked `score` in `ResumeAnalysis` to `0–100` using Pydantic `Field(ge=0, le=100)`
- Added `save_summary_csv()` to export a ranked CSV leaderboard (`reports/summary_<timestamp>.csv`) alongside individual JSON reports
- Expanded `test_schema.py` to **9 passing tests**, covering out-of-range scores (`-5`, `101`, `150`) and CSV leaderboard export

## Project Structure
- `main.py` — Core analyzer, retry helper, JSON report saver, CSV leaderboard exporter, and batch runner
- `test_schema.py` — Automated `pytest` unit tests for schema, bounds, file loading, JSON export, and CSV leaderboard
- `samples/sample_jd.txt` — Target job description
- `samples/resumes/` — Candidate resume `.txt` files (`candidate_a.txt`, `candidate_b.txt`, and edge-case samples)
- `reports/` — Generated timestamped JSON reports and CSV leaderboards (gitignored)

## Setup & Run
1. Add your Gemini API key to a `.env` file:
   ```env
   GEMINI_API_KEY=your_api_key_here