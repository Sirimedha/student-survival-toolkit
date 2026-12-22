import streamlit as st
from tools import render_attendance, render_study_balancer, render_cgpa
from collab_viva import render_viva, render_collab

st.set_page_config(page_title="Student Survival Toolkit", page_icon="🎓", layout="wide")

st.markdown("""
<style>
    .main-hero {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        padding: 3rem 2rem;
        border-radius: 20px;
        text-align: center;
        color: #f8fafc;
        border: 1px solid #334155;
        margin-bottom: 1.5rem;
    }
    .main-hero h1 {
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
</style>
""", unsafe_allow_html=True)

if "entered" not in st.session_state:
    st.session_state.entered = False
if "tool" not in st.session_state:
    st.session_state.tool = "attendance"

if not st.session_state.entered:
    st.markdown("""
    <div class="main-hero">
        <h1>🎓 Student Survival Toolkit</h1>
        <p>Subject-wise attendance tracking, after-class study planning, 4-year CGPA prediction, lab viva prep, and campus team matching—all in one place.</p>
    </div>
    """, unsafe_allow_html=True)
    _, mid, _ = st.columns([1.2, 1, 1.2])
    with mid:
        if st.button("🚀 Enter Student Survival Toolkit", use_container_width=True, type="primary"):
            st.session_state.entered = True
            st.rerun()
else:
    h1, h2 = st.columns([5, 1])
    h1.markdown("### 🎓 Student Survival Toolkit")
    if h2.button("🏠 Welcome", use_container_width=True):
        st.session_state.entered = False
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
        render_attendance()
    elif st.session_state.tool == "study":
        render_study_balancer()
    elif st.session_state.tool == "cgpa":
        render_cgpa()
    elif st.session_state.tool == "viva":
        render_viva()
    elif st.session_state.tool == "collab":
        render_collab()