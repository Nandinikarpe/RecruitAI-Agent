"""Sidebar navigation component."""
import streamlit as st
from components.auth import logout


def render_sidebar():
    """Render the sidebar with navigation and user info."""
    user = st.session_state.get("user", {})

    with st.sidebar:
        st.markdown("""
        <div style='text-align:center; padding:1rem 0;'>
            <h2 style='color:#4F46E5; margin:0;'>🤖 RecruitAI Pro</h2>
            <p style='color:#9CA3AF; font-size:0.8rem; margin:0;'>AI Recruitment Platform</p>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        # User info
        role_colors = {"admin": "#EF4444", "hr_manager": "#F59E0B", "recruiter": "#10B981"}
        role_color = role_colors.get(user.get("role", "recruiter"), "#6B7280")
        st.markdown(f"""
        <div style='background:#F9FAFB; border-radius:8px; padding:0.75rem; margin-bottom:1rem;'>
            <p style='margin:0; font-weight:600; color:#111827;'>👤 {user.get('full_name') or user.get('email', 'User')}</p>
            <span style='background:{role_color}; color:white; padding:2px 8px; border-radius:12px; font-size:0.75rem;'>
                {user.get('role', 'recruiter').replace('_', ' ').title()}
            </span>
        </div>
        """, unsafe_allow_html=True)

        # Navigation
        st.markdown("**Navigation**")
        pages = {
            "🏠 Dashboard": "Dashboard",
            "👥 Candidates": "Candidates",
            "💼 Jobs": "Jobs",
            "📄 Resume Analysis": "Resume Analysis",
            "🏆 Rankings": "Rankings",
            "🎤 Interviews": "Interviews",
            "📧 Emails": "Emails",
            "📊 Analytics": "Analytics",
            "⚙️ Settings": "Settings",
        }

        if "current_page" not in st.session_state:
            st.session_state["current_page"] = "Dashboard"

        for label, page in pages.items():
            is_active = st.session_state["current_page"] == page
            if st.button(
                label,
                key=f"nav_{page}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                st.session_state["current_page"] = page
                st.rerun()

        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            logout()
