import streamlit as st
import re
import uuid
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

def render_viva():
    st.subheader("🔬 Interactive Lab Viva Mock Examiner")
    st.caption("Answer viva questions step by step—reveal answers anytime or click Quit Viva to stop.")

    if "viva_active" not in st.session_state:
        st.session_state.viva_active = False
    if "viva_qs" not in st.session_state:
        st.session_state.viva_qs = []
    if "viva_idx" not in st.session_state:
        st.session_state.viva_idx = 0
    if "viva_show" not in st.session_state:
        st.session_state.viva_show = False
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
            key_sum = ", ".join(keys) if keys else "core algorithm steps and input/output constraints"

            qs = [
                {"q": f"What is the primary objective of '{topic}', and where is it used in real-world systems?",
                 "a": f"The goal of {topic} is to implement and verify {key_sum}. In real-world systems, it automates processing or hardware control.",
                 "kw": [w.lower() for w in keys] + ["purpose", "objective", "used", "application", "data", "system"]},
                {"q": f"What are the key components, variables, or steps in '{topic}'?",
                 "a": f"Key elements include: {key_sum}. Each stage processes inputs toward the expected output.",
                 "kw": [w.lower() for w in keys] + ["input", "output", "variable", "step", "function", "loop"]},
                {"q": f"What happens if invalid, empty, or extreme boundary inputs are given to '{topic}'?",
                 "a": "Without boundary checks, empty or out-of-range inputs cause runtime errors, infinite loops, or inaccurate readings.",
                 "kw": ["error", "empty", "null", "crash", "overflow", "boundary", "invalid", "base", "check"]},
                {"q": f"How can you optimize '{topic}' or what alternative method achieves the same result?",
                 "a": "Optimization involves lowering time/space complexity or noise—such as choosing iterative vs. recursive approaches.",
                 "kw": ["time", "space", "complexity", "faster", "memory", "optimize", "alternative", "library", "recursion"]}
            ]
            if any(k in notes.lower() for k in ["for ", "while ", "def ", "void ", "int "]):
                qs.append({"q": "In your code, how does your main loop or function know when to stop executing?",
                           "a": "It stops when the loop condition evaluates to False or the base return statement is reached.",
                           "kw": ["condition", "false", "true", "return", "break", "end", "limit", "base"]})

            st.session_state.viva_qs = qs
            st.session_state.viva_idx = 0
            st.session_state.viva_show = False
            st.session_state.viva_score = 0
            st.session_state.viva_active = True
            st.rerun()
    else:
        qs = st.session_state.viva_qs
        idx = st.session_state.viva_idx
        t1, t2 = st.columns([4, 1])
        t1.markdown(f"**Question {idx + 1} of {len(qs)}** | Score: **{st.session_state.viva_score} / {len(qs)}**")
        if t2.button("🛑 Quit Viva", use_container_width=True):
            st.session_state.viva_active = False
            st.rerun()

        st.progress((idx + 1) / len(qs))
        curr = qs[idx]
        with st.container(border=True):
            st.markdown(f"### 🧑‍🏫 Examiner: {curr['q']}")

        ans = st.text_area("Type your answer:", key=f"va_{idx}", height=100)
        b1, b2, _ = st.columns(3)
        if b1.button("✅ Submit Answer", type="primary", use_container_width=True):
            if not ans.strip():
                st.warning("Type an answer first, or click 'I Don't Know — Show Answer'!")
            else:
                if any(k in ans.lower() for k in curr["kw"]) or len(ans.split()) >= 5:
                    st.success("👏 Good explanation!")
                    if not st.session_state.viva_show:
                        st.session_state.viva_score += 1
                else:
                    st.warning("🤔 Partial answer—compare with the model answer below:")
                st.session_state.viva_show = True

        if b2.button("❓ I Don't Know — Show Answer", use_container_width=True):
            st.session_state.viva_show = True

        if st.session_state.viva_show:
            st.info(f"💡 **Model Answer:** {curr['a']}")
            if idx + 1 < len(qs):
                if st.button("➡️ Next Question", type="primary"):
                    st.session_state.viva_idx += 1
                    st.session_state.viva_show = False
                    st.rerun()
            else:
                st.success(f"🎉 **Viva Completed!** Final Score: **{st.session_state.viva_score} / {len(qs)}**")
                if st.button("🔄 Start New Viva"):
                    st.session_state.viva_active = False
                    st.rerun()

def render_collab(current_user):
    st.subheader("🤝 Campus Collaboration — Live Shared Team Board")
    st.caption("Posts are stored live in the cloud—visible to every student opening this website!")

    posts = list(reversed(fetch_all_posts()))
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
                    c_info, c_del = st.columns([4, 1.4])
                    c_info.markdown(f"#### {p.get('event_name','')} — *{p.get('name','')}* (`{p.get('event_type','')}`)")
                    c_info.write(f"**✅ Skills Brought:** {p.get('have','')}  |  **🔎 Looking For:** {p.get('need','')}")
                    if p.get("details"):
                        c_info.write(p["details"])
                    c_info.info(f"📩 **Contact:** {p.get('contact','')}")

                    if c_del.button("✅ Found / Remove", key=f"del_{p.get('id', shown)}", use_container_width=True):
                        delete_post_from_sheet(p.get("id"))
                        st.success("Post removed for everyone!")
                        st.rerun()
        if shown == 0:
            st.info("No active team posts yet—be the first to post in the next tab!")

    with t_post:
        SKILLS = ["Python", "C / C++", "Java", "Frontend / React", "Streamlit", "Machine Learning / AI", "UI/UX Design", "Pitching / PPT", "IoT / Hardware"]
        BANNED = ["betting", "crypto", "gambling", "loan", "xxx", "porn", "scam", "spam"]

        c1, c2 = st.columns(2)
        name = c1.text_input("Your Name, Year & Branch*", value=current_user.get("name", ""))
        etype = c1.selectbox("Category*", ["Hackathon", "Mini Project", "Major Project", "Research Paper"])
        ename = c2.text_input("Event / Project Name*", placeholder="e.g., Smart Campus Hackathon")
        contact = c2.text_input("Your Contact (Email / Phone)*", value=current_user.get("contact", ""))
        have = st.multiselect("Skills You Have*", SKILLS)
        need = st.multiselect("Skills You Need*", SKILLS)
        desc = st.text_area("Short Description (Optional)", max_chars=250)

        if st.button("🚀 Publish Post to All Students", type="primary"):
            if not name.strip() or not ename.strip() or not contact.strip() or not have or not need:
                st.error("⚠️ Please fill all (*) required fields.")
            elif any(b in f"{name} {ename} {desc}".lower() for b in BANNED):
                st.error("🚫 Blocked by campus moderation filter.")
            else:
                add_post_to_sheet({
                    "id": str(uuid.uuid4())[:8],
                    "name": name.strip(),
                    "event_type": etype,
                    "event_name": ename.strip(),
                    "have": ", ".join(have),
                    "need": ", ".join(need),
                    "details": desc.strip(),
                    "contact": contact.strip(),
                    "posted_on": str(date.today())
                })
                st.success("✅ Published live! Every student using this link can now see your post.")
                st.rerun()
