"""Candidate ranking page."""
import streamlit as st
import plotly.express as px
from components.auth import api_get, api_post


def render():
    st.title("🏆 Candidate Rankings")
    st.markdown("AI-powered candidate scoring and ranking against job requirements.")

    # Job selector
    jobs_data = api_get("/jobs/list", {"status": "open"})
    jobs = jobs_data.get("jobs", []) if jobs_data else []

    if not jobs:
        st.warning("No open jobs found. Create a job first.")
        return

    job_options = {f"{j['title']} ({j['department']})": j["id"] for j in jobs}

    col1, col2 = st.columns([3, 1])
    with col1:
        selected_job_label = st.selectbox("Select Job", list(job_options.keys()))
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        run_ranking = st.button("🤖 Run AI Ranking", type="primary", use_container_width=True)

    selected_job_id = job_options[selected_job_label]

    # Pre-select from navigation
    if "rank_job_id" in st.session_state:
        selected_job_id = st.session_state.pop("rank_job_id")

    if run_ranking:
        with st.spinner("AI is ranking candidates... This may take a moment."):
            result = api_post("/rank", {"job_id": selected_job_id})
            if result:
                st.session_state[f"rankings_{selected_job_id}"] = result
                st.success(f"Ranked {result['total_candidates']} candidates!")

    # Show existing rankings
    rankings_data = st.session_state.get(f"rankings_{selected_job_id}")
    if not rankings_data:
        # Try fetching from DB
        rankings_data = api_get(f"/rank/{selected_job_id}")

    if rankings_data and rankings_data.get("rankings"):
        rankings = rankings_data["rankings"]
        st.subheader(f"Rankings for: {selected_job_label}")

        # Top 3 podium
        if len(rankings) >= 3:
            st.markdown("### 🥇 Top Candidates")
            cols = st.columns(3)
            medals = ["🥇", "🥈", "🥉"]
            for i, (col, medal) in enumerate(zip(cols, medals)):
                r = rankings[i]
                with col:
                    score = r.get("overall_score") or r.get("score", 0)
                    name = r.get("candidate_name") or r.get("candidates", {}).get("name", "Unknown")
                    st.metric(
                        f"{medal} #{i+1} {name}",
                        f"{score:.1f}%",
                    )

        st.divider()

        # Full rankings table
        st.subheader("All Rankings")
        for r in rankings:
            score = r.get("overall_score") or r.get("score", 0)
            name = r.get("candidate_name") or (r.get("candidates") or {}).get("name", "Unknown")
            rank = r.get("rank", "?")

            with st.expander(f"#{rank} {name} — Score: {score:.1f}%"):
                col_a, col_b, col_c, col_d = st.columns(4)
                with col_a:
                    st.metric("Skills Match", f"{r.get('skills_match', 0):.1f}%")
                with col_b:
                    st.metric("Experience", f"{r.get('experience_match', 0):.1f}%")
                with col_c:
                    st.metric("Education", f"{r.get('education_match', 0):.1f}%")
                with col_d:
                    st.metric("Certifications", f"{r.get('certifications_match', 0):.1f}%")

                if r.get("explanation"):
                    st.info(r["explanation"])

                matched = r.get("matched_skills", [])
                missing = r.get("missing_skills", [])
                if matched:
                    st.markdown(f"**Matched Skills:** {', '.join(matched)}")
                if missing:
                    st.markdown(f"**Missing Skills:** {', '.join(missing)}")

        # Score comparison chart
        if len(rankings) > 1:
            st.subheader("Score Comparison")
            names = [r.get("candidate_name") or "Unknown" for r in rankings[:10]]
            scores = [r.get("overall_score") or r.get("score", 0) for r in rankings[:10]]
            fig = px.bar(
                x=scores, y=names, orientation="h",
                labels={"x": "Match Score (%)", "y": "Candidate"},
                color=scores, color_continuous_scale="RdYlGn",
                range_color=[0, 100],
            )
            fig.update_layout(height=max(300, len(names) * 40), margin=dict(l=0, r=0, t=20, b=0))
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Click 'Run AI Ranking' to rank candidates for this job.")
