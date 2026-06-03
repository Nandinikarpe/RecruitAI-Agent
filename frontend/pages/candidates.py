"""Candidates management page."""
import streamlit as st
import pandas as pd
from components.auth import api_get, api_post


def render():
    st.title("👥 Candidates")

    tab1, tab2 = st.tabs(["Candidate List", "Add Candidate"])

    with tab1:
        col1, col2 = st.columns([3, 1])
        with col2:
            status_filter = st.selectbox("Filter by Status", ["All", "active", "hired", "rejected", "inactive"])

        params = {} if status_filter == "All" else {"status": status_filter}
        data = api_get("/candidate/list", params=params)

        if data and data.get("candidates"):
            candidates = data["candidates"]
            st.markdown(f"**{len(candidates)} candidates found**")

            for c in candidates:
                with st.expander(f"👤 {c['name']} — {c['email']}"):
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        st.markdown(f"**Phone:** {c.get('phone') or 'N/A'}")
                        status_color = {"active": "🟢", "hired": "✅", "rejected": "❌", "inactive": "⚪"}.get(c.get("status", "active"), "⚪")
                        st.markdown(f"**Status:** {status_color} {c.get('status', 'active').title()}")
                    with col_b:
                        skills = c.get("skills", [])
                        if skills:
                            st.markdown("**Skills:**")
                            st.markdown(" ".join([f"`{s}`" for s in skills[:8]]))
                    with col_c:
                        exp = c.get("experience", [])
                        st.markdown(f"**Experience:** {len(exp)} role(s)")
                        edu = c.get("education", [])
                        st.markdown(f"**Education:** {len(edu)} degree(s)")

                    # Status update
                    new_status = st.selectbox(
                        "Update Status",
                        ["active", "hired", "rejected", "inactive"],
                        index=["active", "hired", "rejected", "inactive"].index(c.get("status", "active")),
                        key=f"status_{c['id']}",
                    )
                    if st.button("Update Status", key=f"update_{c['id']}"):
                        import requests, os
                        res = requests.patch(
                            f"{os.getenv('BACKEND_URL', 'http://localhost:8000')}/candidate/{c['id']}/status",
                            headers={"Authorization": f"Bearer {st.session_state.get('token')}"},
                            params={"status": new_status},
                            timeout=10,
                        )
                        if res.status_code == 200:
                            st.success("Status updated!")
                            st.rerun()
        else:
            st.info("No candidates found. Upload resumes to get started.")

    with tab2:
        st.subheader("Quick Add Candidate")
        with st.form("add_candidate"):
            name = st.text_input("Full Name *")
            email = st.text_input("Email *")
            phone = st.text_input("Phone")
            submitted = st.form_submit_button("Add Candidate", type="primary")
            if submitted:
                if not name or not email:
                    st.error("Name and email are required")
                else:
                    import requests, os
                    res = requests.post(
                        f"{os.getenv('BACKEND_URL', 'http://localhost:8000')}/candidate/upload",
                        headers={"Authorization": f"Bearer {st.session_state.get('token')}"},
                        data={"candidate_name": name, "candidate_email": email},
                        files={"file": ("placeholder.txt", b"No resume uploaded", "text/plain")},
                        timeout=15,
                    )
                    if res.status_code == 200:
                        st.success(f"Candidate {name} added successfully!")
                        st.rerun()
                    else:
                        st.error(res.json().get("detail", "Failed to add candidate"))
