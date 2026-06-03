"""Jobs management page."""
import streamlit as st
from components.auth import api_get, api_post


def render():
    st.title("💼 Jobs")

    tab1, tab2 = st.tabs(["Job Listings", "Post New Job"])

    with tab1:
        data = api_get("/jobs/list")
        if data and data.get("jobs"):
            jobs = data["jobs"]
            st.markdown(f"**{len(jobs)} job postings**")

            for job in jobs:
                status_icon = {"open": "🟢", "closed": "🔴", "draft": "🟡"}.get(job.get("status", "open"), "⚪")
                with st.expander(f"{status_icon} {job['title']} — {job['department']}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**Location:** {job.get('location') or 'Remote/Any'}")
                        st.markdown(f"**Salary:** {job.get('salary_range') or 'Not specified'}")
                        st.markdown(f"**Experience:** {job.get('experience_required') or 'Not specified'}")
                    with col2:
                        skills = job.get("skills_required", [])
                        if skills:
                            st.markdown("**Required Skills:**")
                            st.markdown(" ".join([f"`{s}`" for s in skills]))

                    if job.get("description"):
                        st.markdown("**Description:**")
                        st.markdown(job["description"])

                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button("🏆 Rank Candidates", key=f"rank_{job['id']}"):
                            st.session_state["rank_job_id"] = job["id"]
                            st.session_state["current_page"] = "Rankings"
                            st.rerun()
                    with col_b:
                        if st.button("🎤 Schedule Interview", key=f"interview_{job['id']}"):
                            st.session_state["interview_job_id"] = job["id"]
                            st.session_state["current_page"] = "Interviews"
                            st.rerun()
        else:
            st.info("No jobs posted yet.")

    with tab2:
        st.subheader("Post a New Job")
        with st.form("create_job"):
            col1, col2 = st.columns(2)
            with col1:
                title = st.text_input("Job Title *", placeholder="e.g. Senior Python Developer")
                department = st.text_input("Department *", placeholder="e.g. Engineering")
                location = st.text_input("Location", placeholder="e.g. New York / Remote")
            with col2:
                experience = st.text_input("Experience Required", placeholder="e.g. 3-5 years")
                salary = st.text_input("Salary Range", placeholder="e.g. $80,000 - $120,000")
                status = st.selectbox("Status", ["open", "draft", "closed"])

            skills_input = st.text_input(
                "Required Skills (comma-separated)",
                placeholder="Python, FastAPI, PostgreSQL, Docker"
            )
            description = st.text_area("Job Description", height=150)

            submitted = st.form_submit_button("Post Job", type="primary", use_container_width=True)
            if submitted:
                if not title or not department:
                    st.error("Job title and department are required")
                else:
                    skills = [s.strip() for s in skills_input.split(",") if s.strip()]
                    result = api_post("/jobs/create", {
                        "title": title,
                        "department": department,
                        "skills_required": skills,
                        "experience_required": experience,
                        "location": location,
                        "salary_range": salary,
                        "description": description,
                        "status": status,
                    })
                    if result:
                        st.success(f"Job '{title}' posted successfully!")
                        st.rerun()
