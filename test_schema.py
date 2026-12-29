import csv
import pytest
from pydantic import ValidationError
from main import ResumeAnalysis, load_text, save_report, save_summary_csv


def test_valid_resume_analysis():
    data = {
        "score": 85,
        "matched_skills": ["Python", "SQL"],
        "missing_skills": ["Docker"],
        "summary": "Strong backend fit with minor gaps."
    }
    result = ResumeAnalysis.model_validate(data)
    assert result.score == 85
    assert "Python" in result.matched_skills
    assert isinstance(result.missing_skills, list)


def test_invalid_score_type_fails():
    bad_data = {
        "score": "eighty-five",
        "matched_skills": [],
        "missing_skills": [],
        "summary": "Invalid score type."
    }
    with pytest.raises(ValidationError):
        ResumeAnalysis.model_validate(bad_data)


@pytest.mark.parametrize("bad_score", [-5, 101, 150])
def test_out_of_range_score_fails(bad_score):
    bad_data = {
        "score": bad_score,
        "matched_skills": [],
        "missing_skills": [],
        "summary": "Score out of 0-100 range."
    }
    with pytest.raises(ValidationError):
        ResumeAnalysis.model_validate(bad_data)


def test_load_text_missing_file():
    with pytest.raises(FileNotFoundError):
        load_text("samples/resumes/does_not_exist.txt")


def test_load_text_empty_file_returns_empty_string():
    content = load_text("samples/resumes/edge_empty.txt")
    assert content == ""


def test_save_report_creates_json(tmp_path):
    result = ResumeAnalysis(
        score=60,
        matched_skills=["Python", "Git"],
        missing_skills=["RAG"],
        summary="Solid base."
    )
    saved_file = save_report(result, output_dir=str(tmp_path), prefix="test_cand")
    assert saved_file.exists()
    assert saved_file.suffix == ".json"
    loaded = ResumeAnalysis.model_validate_json(saved_file.read_text(encoding="utf-8"))
    assert loaded.score == 60


def test_save_summary_csv_creates_leaderboard(tmp_path):
    result = ResumeAnalysis(
        score=85,
        matched_skills=["Python", "SQL"],
        missing_skills=["Docker"],
        summary="Strong fit."
    )
    fake_json_path = tmp_path / "candidate_a.json"
    csv_path = save_summary_csv(
        rankings=[("candidate_a", result, fake_json_path)],
        output_dir=str(tmp_path),
    )
    assert csv_path.exists()
    assert csv_path.suffix == ".csv"

    with csv_path.open("r", encoding="utf-8") as f:
        rows = list(csv.reader(f))

    assert rows[0][0] == "Rank"
    assert rows[1][1] == "candidate_a"
    assert rows[1][2] == "85"