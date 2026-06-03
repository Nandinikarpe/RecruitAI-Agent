"""Dashboard page - overview metrics and charts."""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from components.auth import api_get


def render():
    st.title("🏠 Dashboard")
    st.markdown("Welcome to **RecruitAI Pro** — your AI-powered recruitment command center.")

    # Fetch analytics
    with st.spinner("Loading dashboard data..."):
        data = api_get("/analytics")

    if not data:
        st.info("No data available yet. Start by adding jobs and uploading resumes.")
        return

    summary = data.get("summary", {})

    # KPI Cards
    col1, col2, col3, col4, col5 = st.columns(5)
    metrics = [
        (col1, "👥 Total Candidates", summary.get("total_candidates", 0), None),
        (col2, "💼 Total Jobs", summary.get("total_jobs", 0), None),
        (col3, "🎤 Interviews", summary.get("interviews_scheduled", 0), None),
        (col4, "✅ Selected", summary.get("selected_candidates", 0), "normal"),
        (col5, "❌ Rejected", summary.get("rejected_candidates", 0), "inverse"),
    ]
    for col, label, value, delta_color in metrics:
        with col:
            st.metric(label, value)

    st.divider()

    col_left, col_right = st.columns(2)

    with col_left:
        # Hiring Funnel
        ai_insights = data.get("ai_insights", {})
        funnel = ai_insights.get("hiring_funnel", {})
        if funnel:
            st.subheader("📉 Hiring Funnel")
            stages = list(funnel.keys())
            values = [funnel[s] for s in stages]
            fig = go.Figure(go.Funnel(
                y=[s.title() for s in stages],
                x=values,
                textinfo="value+percent initial",
                marker=dict(color=["#4F46E5", "#7C3AED", "#A855F7", "#C084FC", "#E879F9"]),
            ))
            fig.update_layout(margin=dict(l=0, r=0, t=20, b=0), height=300)
            st.plotly_chart(fig, use_container_width=True)

    with col_right:
        # Score Distribution
        score_dist = data.get("score_distribution", {})
        if score_dist:
            st.subheader("📊 Match Score Distribution")
            fig = px.bar(
                x=list(score_dist.keys()),
                y=list(score_dist.values()),
                labels={"x": "Score Range", "y": "Candidates"},
                color=list(score_dist.values()),
                color_continuous_scale="Viridis",
            )
            fig.update_layout(margin=dict(l=0, r=0, t=20, b=0), height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    # Top Skills
    skill_dist = data.get("skill_distribution", {})
    if skill_dist:
        st.subheader("🔧 Top Skills in Candidate Pool")
        top_10 = dict(list(skill_dist.items())[:10])
        fig = px.bar(
            x=list(top_10.values()),
            y=list(top_10.keys()),
            orientation="h",
            labels={"x": "Count", "y": "Skill"},
            color=list(top_10.values()),
            color_continuous_scale="Blues",
        )
        fig.update_layout(margin=dict(l=0, r=0, t=20, b=0), height=350, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # AI Insights
    insights = ai_insights.get("insights", [])
    recommendations = ai_insights.get("recommendations", [])
    if insights or recommendations:
        st.subheader("🤖 AI Insights")
        col_i, col_r = st.columns(2)
        with col_i:
            st.markdown("**Key Insights**")
            for insight in insights:
                st.info(f"💡 {insight}")
        with col_r:
            st.markdown("**Recommendations**")
            for rec in recommendations:
                st.success(f"✅ {rec}")
