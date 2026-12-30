import csv
import io
from pypdf import PdfReader
import streamlit as st
from main import analyze_resume, ResumeAnalysis

st.set_page_config(
    page_title="AI Resume & JD Analyzer",
    page_icon="📄",
    layout="wide",
)

st.title("📄 AI Resume & JD Analyzer")
st.caption(
    "Upload PDF or TXT resumes, paste a job description, and get real-time AI scoring and skill-gap analysis."
)


def extract_text(uploaded_file) -> str:
    """Extract text from an uploaded .pdf or .txt file."""
    filename = uploaded_file.name.lower()
    if filename.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(uploaded_file.read()))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()
    return uploaded_file.read().decode("utf-8", errors="ignore").strip()


def apply_filters(
    items: list[tuple[str, ResumeAnalysis]],
    min_score: int,
    top_n: int,
) -> list[tuple[str, ResumeAnalysis]]:
    sorted_items = sorted(items, key=lambda x: x[1].score, reverse=True)
    filtered = [x for x in sorted_items if x[1].score >= min_score]
    if top_n > 0:
        filtered = filtered[:top_n]
    return filtered


# Sidebar filters
with st.sidebar:
    st.header("Filter Settings")
    min_score = st.slider("Minimum Score", min_value=0, max_value=100, value=0)
    top_n = st.number_input("Top N Candidates (0 = all)",
                            min_value=0, value=0, step=1)

# Inputs
col1, col2 = st.columns(2)
with col1:
    jd_text = st.text_area(
        "Job Description",
        height=240,
        placeholder="Paste the target job description here...",
    )
with col2:
    uploaded_files = st.file_uploader(
        "Upload Resumes (.pdf or .txt)",
        type=["pdf", "txt"],
        accept_multiple_files=True,
    )

if st.button("Analyze Resumes (Live)", type="primary", use_container_width=True):
    if not jd_text.strip():
        st.warning("Please paste a job description first.")
    elif not uploaded_files:
        st.warning("Please upload at least one PDF or TXT resume.")
    else:
        rankings: list[tuple[str, ResumeAnalysis]] = []
        total = len(uploaded_files)

        progress = st.progress(0, text="Starting real-time analysis...")
        leaderboard_slot = st.empty()
        cards_slot = st.container()
        download_slot = st.empty()

        with st.status("Processing resumes live...", expanded=True) as status:
            for i, uploaded_file in enumerate(uploaded_files, start=1):
                name = uploaded_file.name
                status.write(f"Reading **{name}** ({i}/{total})...")
                progress.progress(
                    i / total, text=f"Analyzing {name} ({i}/{total})...")

                try:
                    resume_text = extract_text(uploaded_file)
                except Exception as e:
                    status.write(f"Could not read **{name}**: {e}")
                    continue

                if not resume_text:
                    status.write(
                        f"Skipped empty or unreadable file: **{name}**")
                    continue

                result = analyze_resume(resume_text, jd_text)
                if not result:
                    status.write(f"Failed to analyze **{name}**")
                    continue

                rankings.append((name, result))
                status.write(
                    f"Done: **{name}** — Score: **{result.score}/100**")

                # Live leaderboard updates immediately after each file
                current_filtered = apply_filters(rankings, min_score, top_n)
                with leaderboard_slot.container():
                    st.subheader("Live Leaderboard")
                    rows = [
                        {
                            "Rank": r,
                            "Candidate": cand,
                            "Score": f"{res.score}/100",
                            "Matched Skills": len(res.matched_skills),
                            "Missing Skills": len(res.missing_skills),
                        }
                        for r, (cand, res) in enumerate(current_filtered, start=1)
                    ]
                    if rows:
                        st.dataframe(
                            rows, use_container_width=True, hide_index=True)
                    else:
                        st.info("No candidates match the current filters yet.")

                # Candidate card renders immediately as it finishes
                with cards_slot:
                    with st.expander(
                        f"{name}  |  Score: {result.score}/100", expanded=(i == 1)
                    ):
                        st.metric("Match Score", f"{result.score} / 100")
                        st.progress(result.score / 100)
                        st.write(f"**Summary:** {result.summary}")
                        c1, c2 = st.columns(2)
                        with c1:
                            st.markdown("**Matched Skills**")
                            st.write(
                                ", ".join(result.matched_skills) or "None")
                        with c2:
                            st.markdown("**Missing Skills**")
                            st.write(
                                ", ".join(result.missing_skills) or "None")

            status.update(
                label=f"Finished analyzing {len(rankings)}/{total} resume(s).",
                state="complete",
                expanded=False,
            )

        progress.empty()

        # Download final filtered CSV
        final_filtered = apply_filters(rankings, min_score, top_n)
        if final_filtered:
            csv_buffer = io.StringIO()
            writer = csv.writer(csv_buffer)
            writer.writerow(
                ["Rank", "Candidate", "Score", "Matched Skills",
                    "Missing Skills", "Summary"]
            )
            for rank, (name, analysis) in enumerate(final_filtered, start=1):
                writer.writerow([
                    rank,
                    name,
                    analysis.score,
                    ", ".join(analysis.matched_skills),
                    ", ".join(analysis.missing_skills),
                    analysis.summary,
                ])
            download_slot.download_button(
                label="Download Final CSV Leaderboard",
                data=csv_buffer.getvalue(),
                file_name="resume_leaderboard.csv",
                mime="text/csv",
            )
