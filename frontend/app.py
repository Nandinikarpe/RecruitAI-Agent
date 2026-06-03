"""
RecruitAI Pro - Streamlit Frontend
Main application entry point
"""
import sys
import os

# Add frontend directory to path
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

# Page config must be first Streamlit call
st.set_page_config(
    page_title="RecruitAI Pro",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    /* Main theme */
    .stApp { background-color: #F8FAFC; }
    
    /* Sidebar */
    [data-testid="stSidebar"] { background-color: #1E1B4B; }
    [data-testid="stSidebar"] * { color: #E0E7FF !important; }
    [data-testid="stSidebar"] .stButton button {
        background: transparent !important;
        border: 1px solid #3730A3 !important;
        color: #E0E7FF !important;
        text-align: left !important;
        border-radius: 8px !important;
        margin: 2px 0 !important;
    }
    [data-testid="stSidebar"] .stButton button:hover {
        background: #3730A3 !important;
    }
    [data-testid="stSidebar"] .stButton button[kind="primary"] {
        background: #4F46E5 !important;
        border-color: #4F46E5 !important;
    }
    
    /* Cards / metrics */
    [data-testid="metric-container"] {
        background: white;
        border: 1px solid #E5E7EB;
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    /* Buttons */
    .stButton button[kind="primary"] {
        background: #4F46E5 !important;
        border-color: #4F46E5 !important;
        border-radius: 8px !important;
    }
    
    /* Expanders */
    .streamlit-expanderHeader {
        background: white !important;
        border-radius: 8px !important;
        border: 1px solid #E5E7EB !important;
    }
    
    /* Hide default Streamlit menu */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

from components.auth import login_form, is_authenticated
from components.sidebar import render_sidebar

# Auth gate
if not is_authenticated():
    login_form()
    st.stop()

# Render sidebar
render_sidebar()

# Route to pages
page = st.session_state.get("current_page", "Dashboard")

if page == "Dashboard":
    from pages.dashboard import render
elif page == "Candidates":
    from pages.candidates import render
elif page == "Jobs":
    from pages.jobs import render
elif page == "Resume Analysis":
    from pages.resume_analysis import render
elif page == "Rankings":
    from pages.rankings import render
elif page == "Interviews":
    from pages.interviews import render
elif page == "Emails":
    from pages.emails_page import render
elif page == "Analytics":
    from pages.analytics import render
elif page == "Settings":
    from pages.settings import render
else:
    from pages.dashboard import render

render()
