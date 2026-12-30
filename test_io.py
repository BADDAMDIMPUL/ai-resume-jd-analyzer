import csv
from pathlib import Path
import pytest
from main import ResumeAnalysis, filter_rankings, load_text, save_summary_csv


def test_load_text_reads_and_strips(tmp_path: Path):
    sample_file = tmp_path / "resume.txt"
    sample_file.write_text("  Python, SQL, FastAPI  \n", encoding="utf-8")

    result = load_text(str(sample_file))
    assert result == "Python, SQL, FastAPI"


def test_load_text_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        load_text("does_not_exist_12345.txt")


def test_save_summary_csv_creates_ranked_leaderboard(tmp_path: Path):
    analysis_high = ResumeAnalysis(
        score=90,
        matched_skills=["Python", "SQL"],
        missing_skills=["Docker"],
        summary="Strong match.",
    )
    analysis_low = ResumeAnalysis(
        score=60,
        matched_skills=["Python"],
        missing_skills=["SQL", "Docker"],
        summary="Partial match.",
    )

    rankings = [
        ("alice", analysis_high, tmp_path / "alice_report.json"),
        ("bob", analysis_low, tmp_path / "bob_report.json"),
    ]

    csv_path = save_summary_csv(rankings, output_dir=str(tmp_path))
    assert csv_path.exists()

    with csv_path.open("r", encoding="utf-8") as f:
        rows = list(csv.reader(f))

    assert rows[0] == [
        "Rank",
        "Candidate",
        "Score",
        "Matched Skills",
        "Missing Skills",
        "Summary",
        "JSON Report",
    ]
    assert rows[1][0] == "1"
    assert rows[1][1] == "alice"
    assert rows[1][2] == "90"
    assert rows[2][0] == "2"
    assert rows[2][1] == "bob"
    assert rows[2][2] == "60"


def _make_sample_rankings(tmp_path: Path):
    candidates = [
        ("alice", 90),
        ("bob", 70),
        ("charlie", 40),
        ("dana", 10),
    ]
    return [
        (
            name,
            ResumeAnalysis(
                score=score,
                matched_skills=["Python"],
                missing_skills=["SQL"],
                summary=f"Summary for {name}.",
            ),
            tmp_path / f"{name}.json",
        )
        for name, score in candidates
    ]


def test_filter_rankings_min_score(tmp_path: Path):
    rankings = _make_sample_rankings(tmp_path)
    result = filter_rankings(rankings, min_score=70)
    assert [item[0] for item in result] == ["alice", "bob"]


def test_filter_rankings_top_n(tmp_path: Path):
    rankings = _make_sample_rankings(tmp_path)
    result = filter_rankings(rankings, top=2)
    assert [item[0] for item in result] == ["alice", "bob"]


def test_filter_rankings_combined(tmp_path: Path):
    rankings = _make_sample_rankings(tmp_path)
    result = filter_rankings(rankings, min_score=40, top=2)
    assert [item[0] for item in result] == ["alice", "bob"]


def test_filter_rankings_no_matches(tmp_path: Path):
    rankings = _make_sample_rankings(tmp_path)
    result = filter_rankings(rankings, min_score=95)
    assert result == []
