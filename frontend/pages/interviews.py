"""Interview management page."""
import streamlit as st
from components.auth import api_get, api_post


def render():
    st.title("🎤 Interviews")

    tab1, tab2, tab3 = st.tabs(["Generate Interview", "Evaluate Answers", "Interview History"])

    with tab1:
        st.subheader("Generate Interview Questions")

        jobs_data = api_get("/jobs/list", {"status": "open"})
        jobs = jobs_data.get("jobs", []) if jobs_data else []
        candidates_data = api_get("/candidate/list", {"status": "active"})
        candidates = candidates_data.get("candidates", []) if candidates_data else []

        if not jobs:
            st.warning("No open jobs available.")
            return
        if not candidates:
            st.warning("No active candidates available.")
            return

        with st.form("generate_interview"):
            col1, col2 = st.columns(2)
            with col1:
                job_options = {f"{j['title']}": j["id"] for j in jobs}
                selected_job = st.selectbox("Job Position", list(job_options.keys()))
                round_type = st.selectbox("Interview Round", ["hr", "technical", "behavioral"],
                                          format_func=lambda x: {"hr": "HR Round", "technical": "Technical Round", "behavioral": "Behavioral Round"}[x])
            with col2:
                candidate_options = {f"{c['name']} ({c['email']})": c["id"] for c in candidates}
                selected_candidate = st.selectbox("Candidate", list(candidate_options.keys()))
                difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard"])

            num_questions = st.slider("Number of Questions", 3, 10, 5)
            submitted = st.form_submit_button("🤖 Generate Questions", type="primary", use_container_width=True)

            if submitted:
                with st.spinner("AI is generating interview questions..."):
                    result = api_post("/interview/generate", {
                        "candidate_id": candidate_options[selected_candidate],
                        "job_id": job_options[selected_job],
                        "round_type": round_type,
                        "difficulty": difficulty,
                        "num_questions": num_questions,
                    })
                    if result:
                        st.session_state["current_interview"] = result
                        st.success(f"Generated {len(result.get('questions', []))} questions!")

        # Display generated questions
        if "current_interview" in st.session_state:
            interview = st.session_state["current_interview"]
            st.divider()
            st.subheader(f"Interview: {interview.get('candidate_name')} for {interview.get('job_title')}")
            st.markdown(f"**Round:** {interview.get('round_type', '').title()} | **Difficulty:** {interview.get('difficulty', '').title()}")
            st.markdown(f"**Interview ID:** `{interview.get('interview_id')}`")

            for i, q in enumerate(interview.get("questions", []), 1):
                st.markdown(f"**Q{i}.** {q.get('question', '')}")
                st.caption(f"Type: {q.get('type', '')} | Difficulty: {q.get('difficulty', '')} | Max Score: {q.get('max_score', 10)}")

    with tab2:
        st.subheader("Submit & Evaluate Answers")

        interview_id = st.text_input("Interview ID", placeholder="Paste the interview ID from above")

        if interview_id:
            interview_data = api_get(f"/interview/{interview_id}")
            if interview_data:
                questions = interview_data.get("questions", [])
                st.markdown(f"**{len(questions)} questions to answer**")

                answers = []
                with st.form("evaluate_form"):
                    for i, q in enumerate(questions):
                        st.markdown(f"**Q{i+1}.** {q.get('question', '')}")
                        answer = st.text_area(f"Answer {i+1}", key=f"ans_{i}", height=100)
                        answers.append({"question_index": i, "answer": answer})

                    submitted = st.form_submit_button("📊 Evaluate Answers", type="primary", use_container_width=True)
                    if submitted:
                        with st.spinner("AI is evaluating answers..."):
                            result = api_post("/interview/evaluate", {
                                "interview_id": interview_id,
                                "answers": answers,
                            })
                            if result:
                                st.session_state["last_evaluation"] = result
                                st.success("Evaluation complete!")

        if "last_evaluation" in st.session_state:
            eval_data = st.session_state["last_evaluation"].get("evaluation", {})
            st.divider()
            st.subheader("Evaluation Results")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Overall Score", f"{eval_data.get('overall_score', 0):.1f}%")
            with col2:
                rec = eval_data.get("recommendation", "hold")
                rec_color = {"hire": "🟢", "reject": "🔴", "hold": "🟡"}.get(rec, "⚪")
                st.metric("Recommendation", f"{rec_color} {rec.title()}")
            with col3:
                st.metric("Questions Evaluated", len(eval_data.get("question_scores", [])))

            if eval_data.get("summary"):
                st.info(eval_data["summary"])

            col_s, col_w = st.columns(2)
            with col_s:
                st.markdown("**Strengths:**")
                for s in eval_data.get("strengths", []):
                    st.success(f"✅ {s}")
            with col_w:
                st.markdown("**Areas for Improvement:**")
                for w in eval_data.get("weaknesses", []):
                    st.warning(f"⚠️ {w}")

    with tab3:
        st.subheader("Interview History")
        data = api_get("/interview/list")
        if data and data.get("interviews"):
            for interview in data["interviews"]:
                candidate_name = (interview.get("candidates") or {}).get("name", "Unknown")
                job_title = (interview.get("jobs") or {}).get("title", "Unknown")
                status_icon = {"pending": "⏳", "in_progress": "🔄", "completed": "✅"}.get(interview.get("status"), "⚪")
                rec = interview.get("recommendation")
                rec_str = f" | Rec: {rec.title()}" if rec else ""

                with st.expander(f"{status_icon} {candidate_name} — {job_title} ({interview.get('round_type', '').title()}){rec_str}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**Status:** {interview.get('status', '').title()}")
                        st.markdown(f"**Round:** {interview.get('round_type', '').title()}")
                    with col2:
                        if interview.get("overall_score") is not None:
                            st.metric("Score", f"{interview['overall_score']:.1f}%")
        else:
            st.info("No interviews found.")
