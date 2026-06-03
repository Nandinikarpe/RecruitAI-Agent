"""Resume upload and analysis page."""
import streamlit as st
import json
from components.auth import api_get
import requests
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def render():
    st.title("📄 Resume Analysis")
    st.markdown("Upload a resume (PDF or DOCX) and let AI extract the candidate profile.")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Upload Resume")
        uploaded_file = st.file_uploader(
            "Choose a resume file",
            type=["pdf", "docx", "txt"],
            help="Supported formats: PDF, DOCX, TXT (max 10MB)"
        )

        with st.form("resume_upload_form"):
            override_name = st.text_input("Candidate Name (optional override)")
            override_email = st.text_input("Candidate Email (optional override)")
            submitted = st.form_submit_button("🔍 Analyze Resume", type="primary", use_container_width=True)

            if submitted:
                if not uploaded_file:
                    st.error("Please upload a resume file first.")
                else:
                    with st.spinner("AI is analyzing the resume..."):
                        file_bytes = uploaded_file.read()
                        files = {"file": (uploaded_file.name, file_bytes, uploaded_file.type)}
                        data = {}
                        if override_name:
                            data["candidate_name"] = override_name
                        if override_email:
                            data["candidate_email"] = override_email

                        try:
                            res = requests.post(
                                f"{BACKEND_URL}/candidate/upload",
                                headers={"Authorization": f"Bearer {st.session_state.get('token')}"},
                                files=files,
                                data=data,
                                timeout=60,
                            )
                            if res.status_code == 200:
                                result = res.json()
                                st.session_state["last_parsed"] = result
                                st.success("Resume analyzed successfully!")
                            else:
                                st.error(res.json().get("detail", "Analysis failed"))
                        except requests.exceptions.ConnectionError:
                            st.error("Cannot connect to backend.")

    with col2:
        st.subheader("Parsed Profile")
        if "last_parsed" in st.session_state:
            parsed = st.session_state["last_parsed"].get("parsed_data", {})

            # Basic info
            st.markdown(f"**Name:** {parsed.get('name', 'N/A')}")
            st.markdown(f"**Email:** {parsed.get('email', 'N/A')}")
            st.markdown(f"**Phone:** {parsed.get('phone', 'N/A')}")
            st.markdown(f"**Experience:** {parsed.get('total_experience_years', 0)} years")

            if parsed.get("summary"):
                st.markdown("**Summary:**")
                st.info(parsed["summary"])

            # Skills
            skills = parsed.get("skills", [])
            if skills:
                st.markdown("**Skills:**")
                cols = st.columns(3)
                for i, skill in enumerate(skills[:15]):
                    with cols[i % 3]:
                        st.markdown(f"✅ {skill}")

            # Education
            education = parsed.get("education", [])
            if education:
                st.markdown("**Education:**")
                for edu in education:
                    st.markdown(f"🎓 {edu.get('degree', '')} in {edu.get('field', '')} — {edu.get('institution', '')} ({edu.get('year', '')})")

            # Experience
            experience = parsed.get("experience", [])
            if experience:
                st.markdown("**Experience:**")
                for exp in experience[:3]:
                    st.markdown(f"💼 **{exp.get('title', '')}** at {exp.get('company', '')} ({exp.get('duration', '')})")
                    if exp.get("description"):
                        st.caption(exp["description"][:150])

            # Certifications
            certs = parsed.get("certifications", [])
            if certs:
                st.markdown("**Certifications:**")
                for cert in certs:
                    st.markdown(f"🏆 {cert}")

            st.markdown(f"**Candidate ID:** `{st.session_state['last_parsed'].get('candidate_id', 'N/A')}`")
        else:
            st.info("Upload a resume to see the AI-parsed profile here.")

    # Recent resumes
    st.divider()
    st.subheader("Recent Candidates")
    data = api_get("/candidate/list")
    if data and data.get("candidates"):
        for c in data["candidates"][:5]:
            skills_preview = ", ".join(c.get("skills", [])[:5])
            st.markdown(f"**{c['name']}** — {c['email']} | Skills: {skills_preview or 'N/A'}")
