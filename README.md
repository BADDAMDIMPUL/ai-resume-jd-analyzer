# AI Resume & JD Analyzer

A Python CLI and real-time Streamlit web app that compares resumes (`.pdf` or `.txt`) against a job description using the Gemini API (`gemini-3.5-flash-lite`) and returns structured JSON feedback, live skill-gap analysis, and ranked CSV leaderboards via Pydantic.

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

## Day 6 Progress
- Added `argparse` CLI support (`--jd`, `--resumes`, `--out`) via `parse_args()` for configurable terminal runs
- Added `filter_rankings()` helper along with `--min-score` and `--top` CLI flags to filter and limit ranked candidates in both terminal output and CSV export
- Added `test_io.py` covering `load_text()`, `save_summary_csv()`, and `filter_rankings()`, bringing the offline `pytest` suite to **16 passing tests**
- Added a real-time **Streamlit** web interface (`app.py`) with **PDF & TXT resume upload** (`pypdf`), live leaderboard updates, expandable candidate score cards, sidebar filters, and one-click CSV leaderboard download
- Updated pinned `requirements.txt` with `streamlit` and `pypdf` for reproducible installs

## Project Structure
- `app.py` — Real-time Streamlit web UI with PDF/TXT upload, live leaderboard, candidate cards, sidebar filters, and CSV download
- `main.py` — Core analyzer, retry helper, JSON report saver, CSV leaderboard exporter, `filter_rankings()`, and `argparse` CLI batch runner
- `test_schema.py` — Automated `pytest` unit tests for schema, bounds, file loading, JSON export, and CSV leaderboard
- `test_io.py` — Additional `pytest` unit tests for `load_text()`, CSV leaderboard output, and `filter_rankings()`
- `requirements.txt` — Pinned project dependencies (including `google-genai`, `pydantic`, `streamlit`, `pypdf`, and `pytest`)
- `samples/sample_jd.txt` — Target job description
- `samples/resumes/` — Candidate resume `.txt` files (`candidate_a.txt`, `candidate_b.txt`, and edge-case samples)
- `reports/` — Generated timestamped JSON reports and CSV leaderboards (gitignored)

## Setup & Run
1. Create and activate your virtual environment: `python -m venv venv` then `.\venv\Scripts\Activate.ps1`
2. Install dependencies: `pip install -r requirements.txt`
3. Add your Gemini API key to a `.env` file: `GEMINI_API_KEY=your_api_key_here`
4. Launch the real-time web UI: `streamlit run app.py`
5. Or run the CLI analyzer: `python main.py`, `python main.py --jd samples/sample_jd.txt --resumes samples/resumes --out reports`, `python main.py --min-score 50 --top 3`, or `python main.py --help`
6. Run the offline test suite: `pytest -v`