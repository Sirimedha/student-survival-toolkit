import streamlit as st
from gsheets_db import get_worksheet
from tools import render_attendance, render_study_balancer, render_cgpa
from collab_viva import render_viva, render_collab

st.set_page_config(page_title="Student Survival Toolkit", page_icon="🎓", layout="wide")

@st.cache_data(ttl=30)
def fetch_users():
    try:
        ws = get_worksheet("users")
        records = ws.get_all_records()
        return {str(r["uid"]).strip(): r for r in records if r.get("uid")}
    except Exception:
        return {}

def register_user_in_sheet(profile):
    ws = get_worksheet("users")
    users = fetch_users()
    if profile["uid"] not in users:
        ws.append_row([profile["uid"], profile["name"], profile["raw_name"], profile["contact"]])
        fetch_users.clear()

st.markdown("""
<style>
    .main-hero {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        padding: 2.5rem 2rem;
        border-radius: 20px;
        text-align: center;
        color: #f8fafc;
        border: 1px solid #334155;
        margin-bottom: 1.5rem;
    }
    .main-hero h1 {
        font-size: 2.9rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
</style>
""", unsafe_allow_html=True)

saved_uid = st.query_params.get("uid", "").strip().lower()
users_db = fetch_users()

if "user_profile" not in st.session_state:
    if saved_uid and saved_uid in users_db:
        st.session_state.user_profile = users_db[saved_uid]
    else:
        st.session_state.user_profile = None

if "tool" not in st.session_state:
    st.session_state.tool = "attendance"

if st.session_state.user_profile is None:
    st.markdown("""
    <div class="main-hero">
        <h1>🎓 Student Survival Toolkit</h1>
        <p>Your personal cloud campus workspace—track subject-wise attendance, daily study timetables, 4-year CGPA targets, lab vivas, and live hackathon teams.</p>
    </div>
    """, unsafe_allow_html=True)

    _, mid, _ = st.columns([1, 1.4, 1])
    with mid:
        with st.container(border=True):
            st.subheader("👋 Student Sign-In")
            st.caption("Returning students: enter the same Email or Phone to load your saved data!")
            s_name = st.text_input("Full Name*", placeholder="e.g., Siri Medha")
            s_contact = st.text_input("College Email or Phone Number*", placeholder="e.g., sirimedha@college.edu.in or 9876543210")
            s_branch = st.text_input("Year & Branch (Optional)", placeholder="e.g., 1st Year CSE")

            if st.button("🚀 Enter Student Survival Toolkit", type="primary", use_container_width=True):
                if len(s_name.strip()) < 2 or len(s_contact.strip()) < 5:
                    st.error("⚠️ Please enter both your Name and a valid Email or Phone Number.")
                else:
                    uid = s_contact.strip().lower().replace(" ", "")
                    display_name = f"{s_name.strip()} ({s_branch.strip()})" if s_branch.strip() else s_name.strip()
                    profile = {"uid": uid, "name": display_name, "raw_name": s_name.strip(), "contact": s_contact.strip()}
                    register_user_in_sheet(profile)
                    st.session_state.user_profile = profile
                    st.query_params["uid"] = uid
                    st.rerun()
else:
    user = st.session_state.user_profile
    uid = user["uid"]

    h1, h2 = st.columns([5, 1])
    h1.markdown(f"### 🎓 Student Survival Toolkit &nbsp;|&nbsp; 👋 **{user['name']}**")
    if h2.button("🚪 Switch Student", use_container_width=True):
        st.session_state.user_profile = None
        st.query_params.clear()
        st.rerun()

    b1, b2, b3, b4, b5 = st.columns(5)
    if b1.button("📊 1. Attendance", use_container_width=True, type="primary" if st.session_state.tool == "attendance" else "secondary"):
        st.session_state.tool = "attendance"
        st.rerun()
    if b2.button("📅 2. Study Balancer", use_container_width=True, type="primary" if st.session_state.tool == "study" else "secondary"):
        st.session_state.tool = "study"
        st.rerun()
    if b3.button("🎯 3. CGPA & Grades", use_container_width=True, type="primary" if st.session_state.tool == "cgpa" else "secondary"):
        st.session_state.tool = "cgpa"
        st.rerun()
    if b4.button("🔬 4. Lab & Viva", use_container_width=True, type="primary" if st.session_state.tool == "viva" else "secondary"):
        st.session_state.tool = "viva"
        st.rerun()
    if b5.button("🤝 5. Team Matcher", use_container_width=True, type="primary" if st.session_state.tool == "collab" else "secondary"):
        st.session_state.tool = "collab"
        st.rerun()

    st.divider()

    if st.session_state.tool == "attendance":
        render_attendance(uid)
    elif st.session_state.tool == "study":
        render_study_balancer(uid)
    elif st.session_state.tool == "cgpa":
        render_cgpa(uid)
    elif st.session_state.tool == "viva":
        render_viva()
    elif st.session_state.tool == "collab":
        render_collab(user)