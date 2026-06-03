"""Email automation page."""
import streamlit as st
from components.auth import api_get, api_post


def render():
    st.title("📧 Email Automation")
    st.markdown("Send AI-generated recruitment emails to candidates.")

    tab1, tab2 = st.tabs(["Send Email", "Email History"])

    with tab1:
        st.subheader("Send Recruitment Email")

        candidates_data = api_get("/candidate/list")
        candidates = candidates_data.get("candidates", []) if candidates_data else []
        jobs_data = api_get("/jobs/list")
        jobs = jobs_data.get("jobs", []) if jobs_data else []

        if not candidates:
            st.warning("No candidates found.")
            return

        with st.form("send_email_form"):
            candidate_options = {f"{c['name']} ({c['email']})": c["id"] for c in candidates}
            selected_candidate = st.selectbox("Candidate", list(candidate_options.keys()))

            email_type = st.selectbox(
                "Email Type",
                ["interview_invitation", "offer_letter", "rejection", "follow_up"],
                format_func=lambda x: {
                    "interview_invitation": "📅 Interview Invitation",
                    "offer_letter": "🎉 Offer Letter",
                    "rejection": "❌ Rejection Email",
                    "follow_up": "🔄 Follow-up Email",
                }[x],
            )

            job_options = {"None": None, **{f"{j['title']}": j["id"] for j in jobs}}
            selected_job = st.selectbox("Related Job (optional)", list(job_options.keys()))

            # Extra data based on type
            extra_data = {}
            if email_type == "interview_invitation":
                interview_datetime = st.text_input("Interview Date/Time", placeholder="Monday, June 10 at 2:00 PM EST")
                round_type = st.selectbox("Round Type", ["HR Round", "Technical Round", "Behavioral Round"])
                extra_data = {"interview_datetime": interview_datetime, "round_type": round_type}
            elif email_type == "offer_letter":
                salary = st.text_input("Salary Offered", placeholder="$85,000/year")
                start_date = st.text_input("Start Date", placeholder="July 1, 2025")
                department = st.text_input("Department")
                extra_data = {"salary": salary, "start_date": start_date, "department": department}
            elif email_type == "rejection":
                feedback = st.text_area("Feedback (optional)", placeholder="Brief reason for rejection")
                extra_data = {"feedback": feedback}
            elif email_type == "follow_up":
                context = st.text_area("Context", placeholder="What are you following up about?")
                extra_data = {"context": context}

            submitted = st.form_submit_button("🤖 Generate & Send Email", type="primary", use_container_width=True)

            if submitted:
                with st.spinner("AI is generating and sending email..."):
                    result = api_post("/emails/send", {
                        "candidate_id": candidate_options[selected_candidate],
                        "email_type": email_type,
                        "job_id": job_options.get(selected_job),
                        "extra_data": extra_data,
                    })
                    if result:
                        status = result.get("status", "unknown")
                        if status == "sent":
                            st.success(f"Email sent successfully! Subject: {result.get('subject')}")
                        else:
                            st.warning(f"Email status: {status}. Check SMTP configuration.")

    with tab2:
        st.subheader("Email History")
        data = api_get("/emails/list")
        if data and data.get("emails"):
            emails = data["emails"]
            st.markdown(f"**{len(emails)} emails tracked**")

            for email in emails:
                candidate_name = (email.get("candidates") or {}).get("name", "Unknown")
                status_icon = {"sent": "✅", "failed": "❌", "pending": "⏳", "opened": "👁️"}.get(email.get("status"), "⚪")
                type_icon = {
                    "interview_invitation": "📅",
                    "offer_letter": "🎉",
                    "rejection": "❌",
                    "follow_up": "🔄",
                }.get(email.get("email_type"), "📧")

                with st.expander(f"{status_icon} {type_icon} {candidate_name} — {email.get('subject', 'No subject')}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**To:** {email.get('recipient_email')}")
                        st.markdown(f"**Type:** {email.get('email_type', '').replace('_', ' ').title()}")
                    with col2:
                        st.markdown(f"**Status:** {status_icon} {email.get('status', '').title()}")
                        if email.get("sent_at"):
                            st.markdown(f"**Sent:** {email['sent_at'][:19]}")

                    if email.get("content"):
                        st.text_area("Email Content", email["content"][:500], height=100, disabled=True, key=f"content_{email['id']}")
        else:
            st.info("No emails sent yet.")
