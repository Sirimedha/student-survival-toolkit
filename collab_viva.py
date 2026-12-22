import streamlit as st
import re
import json
import os
import uuid
from datetime import date

POSTS_FILE = "campus_posts.json"
DEFAULT_POSTS = [
    {
        "id": "demo1",
        "name": "Aarav Sharma (2nd Yr CSE)",
        "event_type": "Hackathon",
        "event_name": "Smart India Hackathon",
        "have": ["Python", "Backend / APIs"],
        "need": ["UI/UX Design", "Presentation / Pitching"],
        "details": "Building an AI crop disease detector. Need a designer & presenter.",
        "contact": "aarav.cse@college.edu.in",
        "posted_on": str(date.today())
    }
]

def load_posts():
    if not os.path.exists(POSTS_FILE):
        with open(POSTS_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_POSTS, f, indent=2)
        return DEFAULT_POSTS
    try:
        with open(POSTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return DEFAULT_POSTS

def save_posts(posts):
    with open(POSTS_FILE, "w", encoding="utf-8") as f:
        json.dump(posts, f, indent=2)

def render_viva():
    st.subheader("🔬 Interactive Lab Viva Mock Examiner")
    st.caption("Practice answering viva questions one by one—reveal answers when stuck or quit anytime.")

    if "viva_active" not in st.session_state:
        st.session_state.viva_active = False
    if "viva_qs" not in st.session_state:
        st.session_state.viva_qs = []
    if "viva_idx" not in st.session_state:
        st.session_state.viva_idx = 0
    if "viva_show_ans" not in st.session_state:
        st.session_state.viva_show_ans = False
    if "viva_score" not in st.session_state:
        st.session_state.viva_score = 0

    if not st.session_state.viva_active:
        title = st.text_input("Experiment Title / Aim*", placeholder="e.g., Binary Search Tree Implementation in Python")
        notes = st.text_area("Paste Experiment Theory, Algorithm, or Code*", height=150, placeholder="Paste your lab manual text or program code here...")

        if st.button("🎤 Start Interactive Viva Session", type="primary"):
            if not title.strip() and not notes.strip():
                st.warning("Please enter an experiment title or paste your notes/code first!")
                return

            topic = title.strip() if title.strip() else "this experiment"
            words = list(set(re.findall(r"\b[A-Za-z]{5,}\b", notes)))
            ignore = {"return", "import", "printf", "system", "public", "static", "string", "output", "result", "values", "include"}
            keys = [w for w in words if w.lower() not in ignore][:4]
            key_summary = ", ".join(keys) if keys else "core algorithm steps and input/output constraints"

            qs = [
                {
                    "q": f"What is the primary objective of '{topic}', and where is it used in real-world applications?",
                    "a": f"The goal of {topic} is to implement and verify {key_summary}. In real-world systems, it optimizes data processing, hardware control, or automated problem-solving.",
                    "keywords": [w.lower() for w in keys] + ["purpose", "objective", "used", "application", "data", "system"]
                },
                {
                    "q": f"What are the key components, variables, or steps involved in your implementation of '{topic}'?",
                    "a": f"Key elements in your notes/code include: {key_summary}. Each step transforms the initial input into the expected verified output.",
                    "keywords": [w.lower() for w in keys] + ["input", "output", "variable", "step", "function", "loop"]
                },
                {
                    "q": f"What happens if invalid, empty, or extreme boundary inputs are given to '{topic}'?",
                    "a": "Without boundary checks, empty or out-of-range inputs cause runtime errors, infinite loops, or inaccurate readings. Proper base conditions prevent crashes.",
                    "keywords": ["error", "empty", "null", "crash", "overflow", "underflow", "boundary", "invalid", "base", "check"]
                },
                {
                    "q": f"How can you optimize '{topic}' or what alternative method achieves the same result?",
                    "a": "Efficiency depends on reducing time/space overhead or hardware noise—for example, choosing iterative vs. recursive logic or using built-in optimized libraries.",
                    "keywords": ["time", "space", "complexity", "faster", "memory", "optimize", "alternative", "library", "recursion", "loop"]
                }
            ]

            low = notes.lower()
            if any(k in low for k in ["for ", "while ", "def ", "void ", "int "]):
                qs.append({
                    "q": "In your code, how does your main loop or function know when to stop executing?",
                    "a": "It terminates when the loop counter reaches the boundary condition or the base return statement is triggered.",
                    "keywords": ["condition", "false", "true", "return", "break", "end", "limit", "counter", "base"]
                })

            st.session_state.viva_qs = qs
            st.session_state.viva_idx = 0
            st.session_state.viva_show_ans = False
            st.session_state.viva_score = 0
            st.session_state.viva_active = True
            st.rerun()

    else:
        qs = st.session_state.viva_qs
        idx = st.session_state.viva_idx

        top1, top2 = st.columns([4, 1])
        top1.markdown(f"**Question {idx + 1} of {len(qs)}**  |  Score: **{st.session_state.viva_score} / {len(qs)}**")
        if top2.button("🛑 Quit Viva", use_container_width=True):
            st.session_state.viva_active = False
            st.rerun()

        st.progress((idx + 1) / len(qs))
        curr_q = qs[idx]

        with st.container(border=True):
            st.markdown(f"### 🧑‍🏫 Examiner: {curr_q['q']}")

        user_ans = st.text_area("Type your answer here:", key=f"viva_ans_{idx}", height=100)

        b1, b2, b3 = st.columns(3)
        if b1.button("✅ Submit My Answer", type="primary", use_container_width=True):
            if not user_ans.strip():
                st.warning("Type your answer first, or click 'I Don't Know — Show Answer'!")
            else:
                matched = any(k in user_ans.lower() for k in curr_q["keywords"])
                if matched or len(user_ans.split()) >= 5:
                    st.success("👏 Good explanation! Your answer covers key points.")
                    if not st.session_state.viva_show_ans:
                        st.session_state.viva_score += 1
                else:
                    st.warning("🤔 Partial answer—compare yours with the model answer below:")
                st.session_state.viva_show_ans = True

        if b2.button("❓ I Don't Know — Show Answer", use_container_width=True):
            st.session_state.viva_show_ans = True

        if st.session_state.viva_show_ans:
            st.info(f"💡 **Model Answer:** {curr_q['a']}")
            if idx + 1 < len(qs):
                if st.button("➡️ Next Question", type="primary"):
                    st.session_state.viva_idx += 1
                    st.session_state.viva_show_ans = False
                    st.rerun()
            else:
                st.success(f"🎉 **Viva Completed!** Final Score: **{st.session_state.viva_score} / {len(qs)}**")
                if st.button("🔄 Practice Another Experiment"):
                    st.session_state.viva_active = False
                    st.rerun()

def render_collab(current_user):
    st.subheader("🤝 Campus Collaboration — Shared Team Board")
    st.caption("All students see active team requests below. Remove your post once you find your teammate!")

    posts = load_posts()
    t_find, t_post = st.tabs([f"🔍 All Campus Posts ({len(posts)})", "➕ Post Team Requirement"])

    with t_find:
        f1, f2 = st.columns([2, 1])
        q = f1.text_input("Search by skill, project, or name", "")
        cat = f2.selectbox("Category", ["All", "Hackathon", "Mini Project", "Major Project", "Research Paper"])

        shown = 0
        for p in posts:
            if (cat == "All" or p.get("event_type") == cat) and q.lower() in str(p).lower():
                shown += 1
                with st.container(border=True):
                    c_info, c_del = st.columns([4, 1.3])
                    c_info.markdown(f"#### {p['event_name']} — *{p['name']}* (`{p['event_type']}`)")
                    c_info.write(f"**✅ Skills Brought:** {', '.join(p['have'])}  |  **🔎 Looking For:** {', '.join(p['need'])}")
                    if p.get("details"):
                        c_info.write(p["details"])
                    c_info.info(f"📩 **Contact:** {p['contact']}")

                    # Show remove button if posted by current user or if user wants to close their post
                    if c_del.button("✅ Found / Remove", key=f"del_{p.get('id', shown)}", use_container_width=True):
                        updated = [item for item in posts if item.get("id") != p.get("id")]
                        save_posts(updated)
                        st.success("Post removed from the board!")
                        st.rerun()
        if shown == 0:
            st.warning("No matching team posts right now.")

    with t_post:
        SKILLS = ["Python", "C / C++", "Java", "Frontend / React", "Streamlit", "Machine Learning / AI", "UI/UX Design", "Pitching / PPT", "IoT / Hardware"]
        BANNED = ["betting", "crypto", "gambling", "loan", "xxx", "porn", "scam", "spam"]

        c1, c2 = st.columns(2)
        name = c1.text_input("Your Name, Year & Branch*", value=current_user.get("name", ""))
        etype = c1.selectbox("Category*", ["Hackathon", "Mini Project", "Major Project", "Research Paper"])
        ename = c2.text_input("Event / Project Name*", placeholder="e.g., Smart Campus Hackathon")