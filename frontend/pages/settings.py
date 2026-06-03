"""Settings page."""
import streamlit as st
import os
import requests

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def render():
    st.title("⚙️ Settings")

    user = st.session_state.get("user", {})

    tab1, tab2, tab3 = st.tabs(["Profile", "System Status", "About"])

    with tab1:
        st.subheader("User Profile")
        st.markdown(f"**Email:** {user.get('email', 'N/A')}")
        st.markdown(f"**Role:** {user.get('role', 'N/A').replace('_', ' ').title()}")
        st.markdown(f"**Name:** {user.get('full_name', 'N/A')}")

        st.divider()
        st.subheader("Environment Configuration")
        st.markdown("Configure these in your `.env` file:")

        config_items = [
            ("SUPABASE_URL", "Supabase project URL"),
            ("SUPABASE_ANON_KEY", "Supabase anonymous key"),
            ("GOOGLE_API_KEY", "Google Gemini API key"),
            ("SMTP_HOST", "SMTP server host"),
            ("SMTP_USERNAME", "SMTP email address"),
        ]
        for key, desc in config_items:
            val = os.getenv(key, "")
            masked = f"{val[:8]}..." if len(val) > 8 else ("✅ Set" if val else "❌ Not set")
            st.markdown(f"- **{key}**: {masked} — _{desc}_")

    with tab2:
        st.subheader("System Status")

        # Backend health check
        try:
            res = requests.get(f"{BACKEND_URL}/health", timeout=5)
            if res.status_code == 200:
                st.success("✅ Backend API: Online")
            else:
                st.error("❌ Backend API: Error")
        except Exception:
            st.error("❌ Backend API: Offline")

        # Check env vars
        checks = {
            "Supabase URL": bool(os.getenv("SUPABASE_URL")),
            "Supabase Key": bool(os.getenv("SUPABASE_SERVICE_ROLE_KEY")),
            "Google API Key": bool(os.getenv("GOOGLE_API_KEY")),
            "SMTP Config": bool(os.getenv("SMTP_USERNAME")),
            "JWT Secret": bool(os.getenv("JWT_SECRET_KEY")),
        }
        for name, status in checks.items():
            icon = "✅" if status else "❌"
            st.markdown(f"{icon} **{name}**: {'Configured' if status else 'Not configured'}")

    with tab3:
        st.subheader("About RecruitAI Pro")
        st.markdown("""
        **RecruitAI Pro** is an AI-powered recruitment automation platform built with:

        - **Backend:** FastAPI + Python
        - **Frontend:** Streamlit
        - **Database:** Supabase (PostgreSQL)
        - **AI:** Google Gemini 1.5 Flash
        - **Auth:** Supabase Auth + JWT

        **Version:** 1.0.0

        **AI Agents:**
        - Resume Screening Agent
        - Candidate Ranking Agent
        - Interview Generation & Evaluation Agent
        - Email Automation Agent
        - Analytics & Insights Agent

        Built for portfolio showcase — internship-level professional project.
        """)
