"""Authentication component for Streamlit."""
import streamlit as st
import requests
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def login_form():
    """Render login/register form and handle auth state."""
    st.markdown("""
    <div style='text-align:center; padding: 2rem 0 1rem 0;'>
        <h1 style='color:#4F46E5; font-size:2.5rem; font-weight:800;'>🤖 RecruitAI Pro</h1>
        <p style='color:#6B7280; font-size:1.1rem;'>AI-Powered Recruitment Automation Platform</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        with st.form("login_form"):
            email = st.text_input("Email", placeholder="you@company.com")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True, type="primary")

            if submitted:
                if not email or not password:
                    st.error("Please fill in all fields")
                    return
                try:
                    res = requests.post(
                        f"{BACKEND_URL}/auth/login",
                        json={"email": email, "password": password},
                        timeout=10,
                    )
                    if res.status_code == 200:
                        data = res.json()
                        st.session_state["token"] = data["access_token"]
                        st.session_state["user"] = {
                            "email": data["email"],
                            "role": data["role"],
                            "full_name": data.get("full_name", ""),
                            "user_id": data["user_id"],
                        }
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error(res.json().get("detail", "Login failed"))
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to backend. Make sure the API server is running.")

    with tab2:
        with st.form("register_form"):
            full_name = st.text_input("Full Name")
            reg_email = st.text_input("Email", key="reg_email")
            reg_password = st.text_input("Password", type="password", key="reg_pass")
            role = st.selectbox("Role", ["recruiter", "hr_manager", "admin"])
            submitted = st.form_submit_button("Register", use_container_width=True, type="primary")

            if submitted:
                if not all([full_name, reg_email, reg_password]):
                    st.error("Please fill in all fields")
                    return
                try:
                    res = requests.post(
                        f"{BACKEND_URL}/auth/register",
                        json={"email": reg_email, "password": reg_password, "full_name": full_name, "role": role},
                        timeout=10,
                    )
                    if res.status_code == 200:
                        st.success("Registration successful! Please login.")
                    else:
                        st.error(res.json().get("detail", "Registration failed"))
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to backend.")


def logout():
    for key in ["token", "user"]:
        st.session_state.pop(key, None)
    st.rerun()


def is_authenticated() -> bool:
    return "token" in st.session_state and st.session_state["token"]


def get_headers() -> dict:
    return {"Authorization": f"Bearer {st.session_state.get('token', '')}"}


def api_get(endpoint: str, params: dict = None) -> dict | None:
    try:
        res = requests.get(f"{BACKEND_URL}{endpoint}", headers=get_headers(), params=params, timeout=15)
        if res.status_code == 200:
            return res.json()
        st.error(f"API Error: {res.json().get('detail', res.text)}")
        return None
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to backend API.")
        return None


def api_post(endpoint: str, data: dict = None, files=None) -> dict | None:
    try:
        if files:
            res = requests.post(f"{BACKEND_URL}{endpoint}", headers=get_headers(), data=data, files=files, timeout=30)
        else:
            res = requests.post(f"{BACKEND_URL}{endpoint}", headers=get_headers(), json=data, timeout=30)
        if res.status_code == 200:
            return res.json()
        st.error(f"API Error: {res.json().get('detail', res.text)}")
        return None
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to backend API.")
        return None
