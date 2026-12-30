import argparse
import csv
import os
import time
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel, Field

load_dotenv()


# 1. Pydantic Schema (Day 1 + Day 5 bounds guardrail)
class ResumeAnalysis(BaseModel):
    score: int = Field(
        ge=0,
        le=100,
        description="Match score from 0 to 100 based strictly on explicit skill matches."
    )
    matched_skills: list[str] = Field(
        description="Skills explicitly present in both the resume and JD."
    )
    missing_skills: list[str] = Field(
        description="Skills required or preferred in the JD but missing from the resume."
    )
    summary: str = Field(
        description="A concise 2-3 sentence assessment of the candidate's fit."
    )


# 2. Helper function to read external text files
def load_text(filepath: str) -> str:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Could not find file: {filepath}")
    return path.read_text(encoding="utf-8").strip()


# 3. Retry helper with exponential backoff (Day 3)
def call_gemini_with_retry(
    client: genai.Client,
    model: str,
    contents: str,
    config: types.GenerateContentConfig,
    max_retries: int = 3,
):
    for attempt in range(1, max_retries + 1):
        try:
            return client.models.generate_content(
                model=model,
                contents=contents,
                config=config,
            )
        except APIError as e:
            if attempt == max_retries:
                raise
            wait_seconds = 2 ** attempt  # 2s, 4s
            print(
                f"API error on attempt {attempt}/{max_retries} ({e}). Retrying in {wait_seconds}s..."
            )
            time.sleep(wait_seconds)


# 4. Save validated Pydantic report to a timestamped JSON file (Day 3)
def save_report(result: ResumeAnalysis, output_dir: str = "reports", prefix: str = "report") -> Path:
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = folder / f"{prefix}_{timestamp}.json"
    filepath.write_text(result.model_dump_json(indent=2), encoding="utf-8")
    return filepath


# 5. Save ranked batch summary to a CSV leaderboard (Day 5)
def save_summary_csv(
    rankings: list[tuple[str, ResumeAnalysis, Path]],
    output_dir: str = "reports",
) -> Path:
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = folder / f"summary_{timestamp}.csv"

    with filepath.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow([
            "Rank",
            "Candidate",
            "Score",
            "Matched Skills",
            "Missing Skills",
            "Summary",
            "JSON Report",
        ])
        for rank, (name, analysis, report_path) in enumerate(rankings, start=1):
            writer.writerow([
                rank,
                name,
                analysis.score,
                ", ".join(analysis.matched_skills),
                ", ".join(analysis.missing_skills),
                analysis.summary,
                report_path.name,
            ])
    return filepath


# 6. Filter and limit ranked candidates (Block 4)
def filter_rankings(
    rankings: list[tuple[str, ResumeAnalysis, Path]],
    min_score: int = 0,
    top: int | None = None,
) -> list[tuple[str, ResumeAnalysis, Path]]:
    filtered = [item for item in rankings if item[1].score >= min_score]
    if top is not None:
        filtered = filtered[:top]
    return filtered


# 7. CLI argument parser
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze and rank a folder of resumes against a job description."
    )
    parser.add_argument(
        "--jd",
        default="samples/sample_jd.txt",
        help="Path to the job description text file (default: samples/sample_jd.txt)",
    )
    parser.add_argument(
        "--resumes",
        default="samples/resumes",
        help="Folder containing candidate .txt resumes (default: samples/resumes)",
    )
    parser.add_argument(
        "--out",
        default="reports",
        help="Output folder for JSON reports and CSV leaderboard (default: reports)",
    )
    parser.add_argument(
        "--min-score",
        type=int,
        default=0,
        help="Only include candidates with score >= min-score (default: 0)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=None,
        help="Only include the top N candidates in the summary and CSV (default: all)",
    )
    return parser.parse_args()


def analyze_resume(resume_text: str, jd_text: str) -> ResumeAnalysis | None:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing. Check your .env file.")

    client = genai.Client(api_key=api_key)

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
        response = call_gemini_with_retry(
            client=client,
            model="gemini-3.5-flash-lite",
            contents=user_prompt,
            config=config,
        )
        return ResumeAnalysis.model_validate_json(response.text)

    except APIError as e:
        print(f"Gemini API Error (after retries): {e}")
        return None
    except Exception as e:
        print(f"Unexpected Error: {e}")
        return None


if __name__ == "__main__":
    args = parse_args()

    try:
        jd = load_text(args.jd)
        resumes_dir = Path(args.resumes)

        if not resumes_dir.exists():
            raise FileNotFoundError(f"Could not find folder: {resumes_dir}")

        resume_files = sorted(resumes_dir.glob("*.txt"))
        if not resume_files:
            raise FileNotFoundError(
                f"No .txt resume files found in {resumes_dir}"
            )

        print(
            f"Found {len(resume_files)} resume(s). Starting batch analysis...\n"
        )

        rankings: list[tuple[str, ResumeAnalysis, Path]] = []
        for resume_path in resume_files:
            print(f"Analyzing: {resume_path.name}...")
            resume_text = load_text(str(resume_path))

            if not resume_text:
                print(f"  -> Skipping empty file: {resume_path.name}")
                continue

            result = analyze_resume(resume_text, jd)

            if result:
                saved_path = save_report(
                    result, output_dir=args.out, prefix=resume_path.stem
                )
                rankings.append((resume_path.stem, result, saved_path))
                print(f"  -> Score: {result.score}/100 | Saved: {saved_path}")
            else:
                print(f"  -> Failed to analyze {resume_path.name}")

        rankings.sort(key=lambda item: item[1].score, reverse=True)
        rankings = filter_rankings(
            rankings, min_score=args.min_score, top=args.top)

        print("\n=== RANKED CANDIDATE SUMMARY ===")
        if not rankings:
            print("No candidates matched the given filter criteria.")
        else:
            for rank, (name, analysis, path) in enumerate(rankings, start=1):
                print(f"{rank}. {name}: {analysis.score}/100 ({path.name})")

        if rankings:
            csv_path = save_summary_csv(rankings, output_dir=args.out)
            print(f"\nCSV leaderboard saved to: {csv_path}")

    except (FileNotFoundError, ValueError) as e:
        print(f"Setup Error: {e}")
