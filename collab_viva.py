import streamlit as st
import re
import uuid
import random
from datetime import date
from gsheets_db import get_worksheet

@st.cache_data(ttl=10)
def fetch_all_posts():
    try:
        ws = get_worksheet("posts")
        return ws.get_all_records()
    except Exception:
        return []

def add_post_to_sheet(post_dict):
    ws = get_worksheet("posts")
    ws.append_row([
        post_dict["id"], post_dict["name"], post_dict["event_type"],
        post_dict["event_name"], post_dict["have"], post_dict["need"],
        post_dict["details"], post_dict["contact"], post_dict["posted_on"]
    ])
    fetch_all_posts.clear()

def delete_post_from_sheet(post_id):
    ws = get_worksheet("posts")
    records = ws.get_all_records()
    for idx, row in enumerate(records, start=2):
        if str(row.get("id", "")).strip() == str(post_id).strip():
            ws.delete_rows(idx)
            fetch_all_posts.clear()
            return

def make_viva_question(topic, notes, q_num):
    words = list(set(re.findall(r"\b[A-Za-z]{5,}\b", notes)))
    ignore = {"return", "import", "printf", "system", "public", "static", "string", "output", "result", "values", "include", "using", "namespace"}
    keys = [w for w in words if w.lower() not in ignore]
    sentences = [s.strip() for s in re.split(r"[.\n;]", notes) if len(s.strip()) > 18]
    kw = keys[(q_num - 1) % len(keys)] if keys else topic
    sent = sentences[(q_num - 1) % len(sentences)] if sentences else f"Core working principle of {topic}"

    templates = [
        (f"What is the primary objective of '{topic}', and where is it applied in real-world systems?",
         f"The goal of {topic} is to implement and verify {kw}. In real-world systems, it automates tasks, improves reliability, or optimizes resource usage.",
         [kw.lower(), "purpose", "objective", "used", "application", "system", "automate", "control"]),
        (f"Explain the role of '{kw}' in your experiment '{topic}'.",
         f"In {topic}, '{kw}' handles core logic, measurement, or data flow as referenced in: '{sent}'.",
         [kw.lower(), "role", "used", "value", "data", "process", "input", "output"]),
        (f"What happens if invalid, empty, or extreme boundary inputs are given to '{topic}'?",
         "Without boundary checks, extreme or invalid inputs cause runtime errors, hardware inaccuracies, or infinite loops.",
         ["error", "empty", "null", "crash", "overflow", "boundary", "invalid", "fail", "wrong"]),
        (f"How can you optimize '{topic}' for better speed, accuracy, or lower cost?",
         "Optimization involves reducing time/space complexity, eliminating redundant steps, or calibrating components for higher accuracy.",
         ["time", "space", "complexity", "faster", "memory", "optimize", "accuracy", "cost", "better"]),
        (f"Explain this part of your notes/code in your own words: '{sent[:90]}...'",
         f"This step executes a key operation in {topic}, ensuring the input is processed accurately toward the expected output.",
         [kw.lower(), "step", "works", "executes", "function", "output", "input", "means"]),
        (f"What alternative method or component could replace '{kw}' in '{topic}', and what are the trade-offs?",
         f"An alternative approach to {kw} may offer simpler setup or lower cost, but could trade off speed, scalability, or precision.",
         ["alternative", "instead", "compare", "faster", "simpler", "trade", "better", "cost"])
    ]
    q_text, a_text, kws = templates[(q_num - 1) % len(templates)]
    return {"q": q_text, "a": a_text, "kw": kws}

def render_viva():
    st.subheader("🔬 Continuous Lab Viva Mock Examiner")
    st.caption("Keeps asking fresh viva questions nonstop until you click Quit Viva.")

    if "viva_active" not in st.session_state:
        st.session_state.viva_active = False
    if "viva_topic" not in st.session_state:
        st.session_state.viva_topic = ""
    if "viva_notes" not in st.session_state:
        st.session_state.viva_notes = ""
    if "viva_num" not in st.session_state:
        st.session_state.viva_num = 1
    if "viva_curr" not in st.session_state:
        st.session_state.viva_curr = None
    if "viva_show" not in st.session_state:
        st.session_state.viva_show = False
    if "viva_score" not in st.session_state:
        st.session_state.viva_score = 0

    if not st.session_state.viva_active:
        title = st.text_input("Experiment Title / Aim*", placeholder="e.g., Automatic Plant Watering System")
        notes = st.text_area("Paste Experiment Theory, Algorithm, or Code*", height=150, placeholder="Paste your lab notes, circuit working, or code here...")

        if st.button("🎤 Start Continuous Viva Session", type="primary"):
            if not title.strip() and not notes.strip():
                st.warning("Please enter an experiment title or paste your notes/code first!")
                return
            topic = title.strip() if title.strip() else "this experiment"
            st.session_state.viva_topic = topic
            st.session_state.viva_notes = notes.strip()
            st.session_state.viva_num = 1
            st.session_state.viva_score = 0
            st.session_state.viva_show = False
            st.session_state.viva_curr = make_viva_question(topic, notes, 1)
            st.session_state.viva_active = True
            st.rerun()
    else:
        num = st.session_state.viva_num
        curr = st.session_state.viva_curr

        t1, t2 = st.columns([4, 1])
        t1.markdown(f"**Question #{num}** &nbsp;|&nbsp; Correct Answers: **{st.session_state.viva_score}**")
        if t2.button("🛑 Quit Viva", use_container_width=True):
            st.session_state.viva_active = False
            st.success(f"🏁 Viva Ended! You answered **{st.session_state.viva_score}** out of **{num}** question(s) correctly.")
            st.rerun()

        with st.container(border=True):
            st.markdown(f"### 🧑‍🏫 Examiner: {curr['q']}")

        ans = st.text_area("Type your answer:", key=f"va_{num}", height=100)
        b1, b2, b3 = st.columns(3)

        if b1.button("✅ Submit Answer", type="primary", use_container_width=True):
            if not ans.strip():
                st.warning("Type an answer first, or click 'I Don't Know'!")
            else:
                if any(k in ans.lower() for k in curr["kw"]) or len(ans.split()) >= 5:
                    st.success("👏 Good answer!")
                    if not st.session_state.viva_show:
                        st.session_state.viva_score += 1
                else:
                    st.warning("🤔 Partial answer—check the model answer below:")
                st.session_state.viva_show = True

        if b2.button("❓ I Don't Know — Show Answer", use_container_width=True):
            st.session_state.viva_show = True

        if b3.button("➡️ Next Question", use_container_width=True):
            st.session_state.viva_num += 1
            st.session_state.viva_show = False
            st.session_state.viva_curr = make_viva_question(st.session_state.viva_topic, st.session_state.viva_notes, st.session_state.viva_num)
            st.rerun()

        if st.session_state.viva_show:
            st.info(f"💡 **Model Answer:** {curr['a']}")

def render_collab(current_user):
    st.subheader("🤝 Campus Collaboration — Live Shared Team Board")
    st.caption("Visible to all students. Only the student who created a post can remove it.")

    posts = list(reversed(fetch_all_posts()))
    t_find, t_post = st.tabs([f"🔍 All Campus Posts ({len(posts)})", "➕ Post Team Requirement"])

    user_uid = str(current_user.get("uid", "")).strip().lower().replace(" ", "")
    user_contact = str(current_user.get("contact", "")).strip().lower().replace(" ", "")

    with t_find:
        f1, f2 = st.columns([2, 1])
        q = f1.text_input("Search by skill, project, or name", "")
        cat = f2.selectbox("Category", ["All", "Hackathon", "Mini Project", "Major Project", "Research Paper"])

        shown = 0
        for p in posts:
            if (cat == "All" or p.get("event_type") == cat) and q.lower() in str(p).lower():
                shown += 1
                post_contact = str(p.get("contact", "")).strip().lower().replace(" ", "")
                is_owner = (post_contact != "") and (post_contact == user_uid or post_contact == user_contact)

                with st.container(border=True):
                    c_info, c_del = st.columns([4, 1.4])
                    c_info.markdown(f"#### {p.get('event_name','')} — *{p.get('name','')}* (`{p.get('event_type','')}`)")
                    c_info.write(f"**✅ Skills Brought:** {p.get('have','')}  |  **🔎 Looking For:** {p.get('need','')}")
                    if p.get("details"):
                        c_info.write(p["details"])
                    c_info.info(f"📩 **Contact:** {p.get('contact','')}")

                    if is_owner:
                        if c_del.button("✅ Found / Remove", key=f"del_{p.get('id', shown)}", use_container_width=True):
                            delete_post_from_sheet(p.get("id"))
                            st.success("Your post has been removed!")
                            st.rerun()
                    else:
                        c_del.caption("🔒 Posted by Author")
        if shown == 0:
            st.info("No active team posts yet—be the first to post in the next tab!")

    with t_post:
        SKILLS = ["Python", "C / C++", "Java", "Frontend / React", "Streamlit", "Machine Learning / AI", "UI/UX Design", "Pitching / PPT", "IoT / Hardware"]
        BANNED = ["betting", "crypto", "gambling", "loan", "xxx", "porn", "scam", "spam"]

        c1, c2 = st.columns(2)
        name = c1.text_input("Your Name, Year & Branch*", value=current_user.get("name", ""))
        etype = c1.selectbox("Category*", ["Hackathon", "Mini Project", "Major Project", "Research Paper"])
