import streamlit as st
import math
import json
from datetime import date, timedelta
from gsheets_db import get_worksheet

@st.cache_data(ttl=15)
def fetch_user_data(uid):
    try:
        ws = get_worksheet("student_data")
        records = ws.get_all_records()
        for row in records:
            if str(row.get("uid", "")).strip() == uid:
                return json.loads(row.get("data_json", "{}"))
    except Exception:
        pass
    return {}

def sync_user_data(uid, data_dict):
    try:
        ws = get_worksheet("student_data")
        records = ws.get_all_records()
        json_str = json.dumps(data_dict)
        for idx, row in enumerate(records, start=2):
            if str(row.get("uid", "")).strip() == uid:
                ws.update_cell(idx, 2, json_str)
                fetch_user_data.clear()
                return
        ws.append_row([uid, json_str])
        fetch_user_data.clear()
    except Exception:
        pass

def render_attendance(uid):
    st.subheader("📊 Subject-Wise Safe Attendance Calculator (Fixed Semester Classes)")
    st.caption("Calculates exact classes needed or safe bunks out of your fixed semester classes (e.g., 30).")
    saved = fetch_user_data(uid).copy()

    c1, c2 = st.columns(2)
    num_subs = c1.number_input("How many subjects do you have?", min_value=1, max_value=12, value=int(saved.get("att_num_subs", 5)), step=1)
    target_pct = c2.number_input("Minimum Required Attendance (%)", min_value=50, max_value=95, value=int(saved.get("att_target_pct", 75)), step=1)

    target_ratio = target_pct / 100.0
    defaults = ["Mathematics", "Data Structures", "Python Programming", "Physics / Electronics", "English"]
    records = []

    for i in range(int(num_subs)):
        col1, col2, col3 = st.columns([2, 1, 1])
        def_name = saved.get(f"att_n_{i}", defaults[i] if i < len(defaults) else f"Subject {i+1}")
        def_held = int(saved.get(f"att_h_{i}", 30))
        def_done = min(int(saved.get(f"att_d_{i}", 21 if i == 4 else 27)), def_held)

        name = col1.text_input(f"Subject {i+1}", value=def_name, key=f"att_n_{i}")
        total_sem = col2.number_input("Total Semester Classes", min_value=1, max_value=200, value=def_held, step=1, key=f"att_h_{i}")
        done = col3.number_input("Classes Attended", min_value=0, max_value=total_sem, value=def_done, step=1, key=f"att_d_{i}")

        saved[f"att_n_{i}"] = name
        saved[f"att_h_{i}"] = int(total_sem)
        saved[f"att_d_{i}"] = int(done)
        records.append({"name": name, "total": total_sem, "done": done})

    saved["att_num_subs"] = int(num_subs)
    saved["att_target_pct"] = int(target_pct)
    if st.button("💾 Save My Attendance Data", use_container_width=True):
        sync_user_data(uid, saved)
        st.success("✅ Attendance saved to your cloud profile!")

    st.divider()
    tot_all = sum(r["total"] for r in records)
    tot_d = sum(r["done"] for r in records)
    st.metric("Overall Aggregate Attendance", f"{(tot_d / tot_all) * 100:.2f}%", f"{tot_d} / {tot_all} total classes")

    for r in records:
        pct = (r["done"] / r["total"]) * 100
        min_req = math.ceil(target_ratio * r["total"])
        with st.container(border=True):
            a1, a2, a3 = st.columns([2, 1, 2.8])
            a1.markdown(f"**📘 {r['name']}**\n\nAttended: `{r['done']} / {r['total']}` (Min needed: `{min_req}`)")
            a2.metric("Current %", f"{pct:.2f}%")
            with a3:
                st.progress(min(int(pct), 100))
                if r["done"] >= min_req:
                    bunks = r["done"] - min_req
                    after_pct = ((r["done"] - bunks) / r["total"]) * 100
                    if bunks > 0:
                        st.success(f"✅ Safe: Can miss **{bunks}** class(es) out of {r['total']} → keeps `{min_req}/{r['total']}` (**{after_pct:.2f}%**).")
                    else:
                        st.warning(f"⚠️ Borderline (**{pct:.2f}%**): You can miss **0** classes!")
                else:
                    need = min_req - r["done"]
                    after_pct = (min_req / r["total"]) * 100
                    st.error(f"🚨 Shortage: Attend **{need}** more class(es) → reaches `{min_req}/{r['total']}` (**{after_pct:.2f}%**).")

def render_study_balancer(uid):
    st.subheader("📅 Day-by-Day After-Class Exam Study Timetable")
    saved = fetch_user_data(uid).copy()

    c1, c2, c3 = st.columns(3)
    try:
        def_date = max(date.fromisoformat(saved.get("st_exam_date", str(date.today() + timedelta(days=7)))), date.today() + timedelta(days=1))
    except Exception:
        def_date = date.today() + timedelta(days=7)

    exam_date = c1.date_input("First Exam Date", min_value=date.today() + timedelta(days=1), value=def_date)
    wd_hrs = c2.number_input("Free Study Hours on College Days (Mon–Fri)", min_value=0.5, max_value=12.0, value=float(saved.get("st_wd_hrs", 3.0)), step=0.5)
    we_hrs = c3.number_input("Study Hours on Weekends (Sat–Sun)", min_value=1.0, max_value=16.0, value=float(saved.get("st_we_hrs", 6.0)), step=0.5)
    num_subs = st.number_input("Number of Subjects", min_value=1, max_value=10, value=int(saved.get("st_num_subs", 3)), step=1, key="study_n")

    def auto_diff(name):
        n = name.lower()
        if any(k in n for k in ["math", "calculus", "data structure", "dsa", "algorithm", "physics", "circuit", "machine learning", "ai", "statistics"]):
            return 2
        if any(k in n for k in ["english", "communication", "lab", "workshop", "environmental", "evs", "ethics"]):
            return 0
        return 1

    subjects = []
    defaults = ["Data Structures", "Discrete Math", "English Communication", "Physics", "Python"]
    for i in range(int(num_subs)):
        s1, s2, s3 = st.columns([2, 1, 1])
        s_name = s1.text_input(f"Subject {i+1}", value=saved.get(f"st_n_{i}", defaults[i] if i < len(defaults) else f"Subject {i+1}"), key=f"st_n_{i}")
        chaps = s2.number_input("Units Left", min_value=1, max_value=25, value=int(saved.get(f"st_c_{i}", 5)), key=f"st_c_{i}")
        diff_opts = ["Easy", "Medium", "Hard"]
        saved_d = saved.get(f"st_d_{i}", None)
        diff = s3.selectbox("Difficulty", diff_opts, index=diff_opts.index(saved_d) if saved_d in diff_opts else auto_diff(s_name), key=f"st_d_{i}")

        saved[f"st_n_{i}"] = s_name
        saved[f"st_c_{i}"] = int(chaps)
        saved[f"st_d_{i}"] = diff
        w = {"Easy": 1.0, "Medium": 1.5, "Hard": 2.2}[diff]
        subjects.append({"name": s_name, "chaps": chaps, "diff": diff, "score": chaps * w})

    saved["st_exam_date"] = str(exam_date)
    saved["st_wd_hrs"] = float(wd_hrs)
    saved["st_we_hrs"] = float(we_hrs)
    saved["st_num_subs"] = int(num_subs)

    if st.button("✨ Save & Generate My Everyday Timetable", type="primary", use_container_width=True):
        sync_user_data(uid, saved)
        days_left = (exam_date - date.today()).days
        tot_score = sum(s["score"] for s in subjects)
        st.success(f"🗓️ **Your Everyday Study Timetable ({days_left} Days Until Exam)**")
        rows = []
        for d in range(days_left):
            curr_day = date.today() + timedelta(days=d)
            is_we = curr_day.weekday() >= 5
            day_hrs = we_hrs if is_we else wd_hrs
            label = curr_day.strftime("%b %d (%a)") + (" [Weekend]" if is_we else " [After Class]")
            if d == days_left - 1 and days_left > 2:
                plan = f"🔁 Full Revision & Mock Paper ({day_hrs:.1f} hrs)"
            else:
                plan = "  |  ".join([f"{s['name']}: {(s['score']/tot_score)*day_hrs:.1f} hrs ({int(round((s['score']/tot_score)*day_hrs*60))} mins)" for s in subjects])
            rows.append({"Date & Day": label, "Available Time": f"{day_hrs:.1f} hrs", "Daily Subject-Wise Schedule": plan})
        st.table(rows)

def render_cgpa(uid):
    st.subheader("🎯 4-Year Graduation CGPA & Required Marks Predictor")
    saved = fetch_user_data(uid).copy()
    t1, t2 = st.tabs(["🎓 4-Year Graduation CGPA & Marks Goal", "📝 Single Subject Final Exam Marks"])

    with t1:
        preset = st.selectbox("Degree Credit Structure:", ["4-Year B.Tech Standard (160 Credits)", "4-Year B.Tech Honors (168 Credits)", "3-Year Degree (120 Credits)", "Custom"])
        def_cred = 168 if "168" in preset else (120 if "120" in preset else 160)

        g1, g2 = st.columns(2)
        tot_cred = g1.number_input("Total Graduation Credits", min_value=40, max_value=250, value=int(saved.get("cg_tot", def_cred)), step=1)
        done_cred = g1.number_input("Credits Completed So Far (0 if 1st Sem)", min_value=0, max_value=tot_cred - 1, value=min(int(saved.get("cg_done", 40)), tot_cred - 1), step=1)
        curr_cgpa = g2.number_input("Current CGPA (out of 10)", min_value=0.0, max_value=10.0, value=float(saved.get("cg_curr", 7.85)), step=0.05)
        targ_cgpa = g2.number_input("Target Final Graduation CGPA", min_value=4.0, max_value=10.0, value=float(saved.get("cg_targ", 8.50)), step=0.05)

        rem = tot_cred - done_cred
        st.progress(int((done_cred / tot_cred) * 100))

        if st.button("🎯 Save & Calculate Required SGPA & Marks", type="primary"):
            saved.update({"cg_tot": int(tot_cred), "cg_done": int(done_cred), "cg_curr": float(curr_cgpa), "cg_targ": float(targ_cgpa)})
            sync_user_data(uid, saved)
            req_sgpa = ((targ_cgpa * tot_cred) - (curr_cgpa * done_cred)) / rem
            if req_sgpa > 10.0:
                max_p = ((curr_cgpa * done_cred) + (10.0 * rem)) / tot_cred
                st.error(f"❌ Needs **{req_sgpa:.2f} SGPA** (above 10.0). Max achievable graduation CGPA with 10.0 in all remaining credits is **{max_p:.2f}**.")
            elif req_sgpa <= 0:
                st.success(f"🎉 Already secured **{targ_cgpa:.2f} CGPA**!")
            else:
                st.success(f"🚀 **Target Roadmap Across Remaining {rem} Credits:**\n\n* **Required Average SGPA:** **{req_sgpa:.2f} / 10.0**\n* **Required Average Marks:** **~{min(req_sgpa * 9.5, 100):.1f}%** (9.5× scale) to **{min(req_sgpa * 10, 100):.1f}%** (10× scale) in upcoming subjects!")

    with t2:
        st.info("💡 Enter your Internal Marks (out of 40) to see how many marks you need in the Final Semester Exam (out of 60) for your target grade.")
        s1, s2, s3 = st.columns(3)
        internal = s1.number_input("Internal Marks Secured", min_value=0.0, max_value=50.0, value=float(saved.get("sub_int", 31.0)), step=0.5)
        ext_max = s2.number_input("Final Exam Max Marks", min_value=20, max_value=100, value=int(saved.get("sub_ext", 60)), step=5)
        grade = s3.selectbox("Target Grade (%)", ["90% (O Grade)", "80% (A+ Grade)", "70% (A Grade)", "60% (B+ Grade)", "40% (Pass)"])

        need = int(grade.split("%")[0]) - internal
        if need > ext_max:
            st.error(f"🚨 Impossible: Needs **{need:.1f}/{ext_max}** in final exam.")
        elif need <= 0:
            st.success(f"✅ Already secured **{grade}** from internal marks alone!")
        else:
            st.success(f"📝 You need at least **{need:.1f} out of {ext_max}** marks in your final exam for **{grade}**.")