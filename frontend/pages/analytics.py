"""Analytics and insights page."""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from components.auth import api_get


def render():
    st.title("📊 Analytics & Insights")
    st.markdown("Deep dive into your recruitment pipeline performance.")

    with st.spinner("Loading analytics..."):
        data = api_get("/analytics")

    if not data:
        st.info("No analytics data available yet.")
        return

    summary = data.get("summary", {})
    ai_insights = data.get("ai_insights", {})

    # Top KPIs
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Avg Match Score", f"{summary.get('avg_match_score', 0):.1f}%")
    with col2:
        st.metric("Interview Success Rate", f"{summary.get('interview_success_rate', 0):.1f}%")
    with col3:
        efficiency = ai_insights.get("recruitment_efficiency_score", 0)
        st.metric("Recruitment Efficiency", f"{efficiency}/100")
    with col4:
        st.metric("Total Pipeline", summary.get("total_candidates", 0))

    st.divider()

    # Row 1: Funnel + Pie
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("🔽 Hiring Funnel")
        funnel = ai_insights.get("hiring_funnel", {})
        if funnel:
            fig = go.Figure(go.Funnel(
                y=[k.replace("_", " ").title() for k in funnel.keys()],
                x=list(funnel.values()),
                textinfo="value+percent initial",
                marker=dict(color=["#4F46E5", "#6366F1", "#818CF8", "#A5B4FC", "#C7D2FE"]),
            ))
            fig.update_layout(height=350, margin=dict(l=0, r=0, t=20, b=0))
            st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.subheader("📈 Candidate Status Distribution")
        status_data = {
            "Active": summary.get("total_candidates", 0) - summary.get("selected_candidates", 0) - summary.get("rejected_candidates", 0),
            "Selected": summary.get("selected_candidates", 0),
            "Rejected": summary.get("rejected_candidates", 0),
        }
        status_data = {k: max(0, v) for k, v in status_data.items()}
        if sum(status_data.values()) > 0:
            fig = px.pie(
                values=list(status_data.values()),
                names=list(status_data.keys()),
                color_discrete_sequence=["#4F46E5", "#10B981", "#EF4444"],
                hole=0.4,
            )
            fig.update_layout(height=350, margin=dict(l=0, r=0, t=20, b=0))
            st.plotly_chart(fig, use_container_width=True)

    # Row 2: Skills + Score Distribution
    col_left2, col_right2 = st.columns(2)

    with col_left2:
        st.subheader("🔧 Skill Distribution")
        skill_dist = data.get("skill_distribution", {})
        if skill_dist:
            top_skills = dict(list(skill_dist.items())[:12])
            fig = px.bar(
                x=list(top_skills.values()),
                y=list(top_skills.keys()),
                orientation="h",
                color=list(top_skills.values()),
                color_continuous_scale="Purples",
                labels={"x": "Candidates", "y": "Skill"},
            )
            fig.update_layout(height=400, margin=dict(l=0, r=0, t=20, b=0), showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    with col_right2:
        st.subheader("📊 Match Score Distribution")
        score_dist = data.get("score_distribution", {})
        if score_dist:
            fig = px.bar(
                x=list(score_dist.keys()),
                y=list(score_dist.values()),
                labels={"x": "Score Range", "y": "Candidates"},
                color=list(score_dist.values()),
                color_continuous_scale="RdYlGn",
            )
            fig.update_layout(height=400, margin=dict(l=0, r=0, t=20, b=0), showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    # AI Insights section
    st.divider()
    st.subheader("🤖 AI-Generated Insights")

    col_i, col_r = st.columns(2)
    with col_i:
        st.markdown("**Key Insights**")
        for insight in ai_insights.get("insights", []):
            st.info(f"💡 {insight}")

        bottleneck = ai_insights.get("bottleneck")
        if bottleneck:
            st.error(f"🚧 Bottleneck: {bottleneck}")

    with col_r:
        st.markdown("**Recommendations**")
        for rec in ai_insights.get("recommendations", []):
            st.success(f"✅ {rec}")

        skill_analysis = ai_insights.get("skill_demand_analysis")
        if skill_analysis:
            st.markdown("**Skill Demand Analysis:**")
            st.markdown(skill_analysis)

    # Email stats
    email_stats = data.get("email_stats", {})
    if email_stats.get("total_sent", 0) > 0:
        st.divider()
        st.subheader("📧 Email Campaign Stats")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Emails Sent", email_stats.get("total_sent", 0))
        with col2:
            by_type = email_stats.get("by_type", {})
            if by_type:
                fig = px.pie(
                    values=list(by_type.values()),
                    names=[k.replace("_", " ").title() for k in by_type.keys()],
                    title="Emails by Type",
                )
                fig.update_layout(height=300, margin=dict(l=0, r=0, t=40, b=0))
                st.plotly_chart(fig, use_container_width=True)
