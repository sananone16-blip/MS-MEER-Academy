"""Student Reports page: only for admins (emails in ADMIN_EMAILS). Everybody else sees "Access Denied"."""
import csv
import io
import json
import time

import streamlit as st

from firebase_admin import firestore

import auth
import course_extra
import exam
import extras
import final_project
import uploads
from icons import ic
from i18n import tr


def _stamp(sec):
    sec = int(sec or 0)
    return f"{sec // 60}:{sec % 60:02d}"


def _summary(uid, s):
    quiz, video = s.get("quiz35") or {}, s.get("video35") or {}
    pcts = [int(v.get("pct", 0)) for v in video.values()]
    return {"Admission No": s.get("admission_no"), "Name": s.get("full_name"),
            "Lessons done": len(set(s.get("days35", []))),
            "Videos watched (80%+)": len(set(s.get("watched35", []))),
            "Average video %": round(sum(pcts) / len(pcts)) if pcts else 0,
            "Handwriting photos": len(set(s.get("hw35", []))),
            "Quizzes attempted": len(quiz),
            "Quizzes passed": sum(v >= course_extra.PASS for v in quiz.values()),
            "Quiz correct answers": f"{sum(quiz.values())}/100",
            "Projects": len(s.get("projects35") or {}),
            "Project screenshots": len(set(s.get("shots35", []))),
            "Final exam": exam.status(s),
            "Final project": final_project.status_text(s),
            "Exam attempts": len((s.get("exam35") or {}).get("attempts", [])),
            "Exam tab switches": sum(h.get("leaves", 0) for h in (s.get("exam35") or {}).get("history", [])),
            "Certificate": (s.get("certificate35") or {}).get("number", "")}


def reports_page(student, lessons):
    if not auth.require_admin(student):  # second lock: non-admins never reach the data below
        return
    st.header(ic("chart") + " " + tr("Student Reports", "طلبہ رپورٹس"))
    top = st.columns([3, 1])
    if top[1].button(tr("Refresh data", "ڈیٹا تازہ کریں")):
        extras.load_students(force=True)
    records, loaded = extras.load_students()
    top[0].caption(tr("Loaded at", "لوڈ ہوا") + " " + time.strftime("%H:%M:%S", time.localtime(loaded)) + " - " +
                   tr("the data is kept for 5 minutes; press Refresh to see new work.",
                      "ڈیٹا 5 منٹ محفوظ رہتا ہے؛ نیا کام دیکھنے کے لیے Refresh دبائیں۔"))
    rows = [_summary(uid, s) for uid, s in records]
    if not rows:
        st.info(tr("No students yet.", "ابھی کوئی طالب علم نہیں۔"))
        return
    c = st.columns(6)
    c[5].metric(tr("Final projects to review", "جائزے کے منتظر فائنل پراجیکٹ"), sum(r["Final project"] == "Waiting for review" for r in rows))
    c[0].metric(tr("Students", "طلبہ"), len(rows))
    c[1].metric(tr("Lessons done", "مکمل اسباق"), sum(r["Lessons done"] for r in rows))
    c[2].metric(tr("Videos watched", "دیکھی ویڈیوز"), sum(r["Videos watched (80%+)"] for r in rows))
    c[3].metric(tr("Handwriting photos", "لکھائی کی تصاویر"), sum(r["Handwriting photos"] for r in rows))
    c[4].metric(tr("Projects", "پراجیکٹس"), sum(r["Projects"] for r in rows))

    f1, f2 = st.columns([2, 1])
    word = f1.text_input(ic("search") + " " + tr("Search students", "طلبہ تلاش کریں"), key="rep_search").strip().lower()
    waiting_only = st.checkbox(tr("Show only final projects waiting for review", "صرف جائزے کے منتظر فائنل پراجیکٹ دکھائیں"),
                               key="rep_waiting")
    order = f2.selectbox(tr("Sort by", "ترتیب"), ["Admission No", "Most lessons done", "Fewest lessons done"], key="rep_sort")
    shown = [r for r in rows if (not word or word in " ".join(str(v) for v in r.values()).lower())
             and (not waiting_only or r["Final project"] == "Waiting for review")]
    if order == "Most lessons done":
        shown.sort(key=lambda r: -r["Lessons done"])
    elif order == "Fewest lessons done":
        shown.sort(key=lambda r: r["Lessons done"])
    else:
        shown.sort(key=lambda r: str(r["Admission No"]))
    st.dataframe(shown, hide_index=True)
    if shown:
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=list(shown[0]))
        writer.writeheader()
        writer.writerows({k: extras.csv_safe(v) for k, v in r.items()} for r in shown)
        st.download_button(tr("Download report (CSV)", "رپورٹ ڈاؤن لوڈ (CSV)"), out.getvalue().encode("utf-8-sig"),
                           "student_reports.csv", "text/csv")

    _detail(records, {r["Admission No"] for r in shown}, lessons, student.get("full_name", "admin"))
    _backup()


def _detail(records, allowed, lessons, reviewer="admin"):
    """One student: lessons, videos, handwriting photos, quiz scores and projects."""
    st.subheader(tr("One student in detail", "ایک طالب علم کی تفصیل"))
    people = {f"{s.get('admission_no')} - {s.get('full_name')}": (uid, s)
              for uid, s in records if s.get("admission_no") in allowed}
    if not people:
        return
    label = st.selectbox(tr("Choose student", "طالب علم چنیں"), list(people), key="report_student")
    uid, s = people[label]
    days_done, seen = set(s.get("days35", [])), set(s.get("watched35", []))
    video, quiz = s.get("video35") or {}, s.get("quiz35") or {}
    hw, shots, projects = set(s.get("hw35", [])), set(s.get("shots35", [])), s.get("projects35") or {}
    c = st.columns(5)
    c[0].metric(tr("Lessons done", "مکمل اسباق"), f"{len(days_done)}/35")
    c[1].metric(tr("Videos watched", "دیکھی ویڈیوز"), len(seen))
    c[2].metric(tr("Handwriting photos", "لکھائی کی تصاویر"), len(hw))
    c[3].metric(tr("Quiz correct answers", "کوئز کے درست جوابات"), f"{sum(quiz.values())}/100")
    c[4].metric(tr("Projects", "پراجیکٹس"), len(projects))

    st.markdown("**" + tr("Lessons and videos", "اسباق اور ویڈیوز") + "**")
    st.dataframe([{"Day": d, "Lesson": lessons[d - 1][0] if lessons else "",
                   "Video watched %": int((video.get(str(d)) or {}).get("pct", 0)),
                   "Stopped at": _stamp((video.get(str(d)) or {}).get("pos")),
                   "Video 80%+": d in seen, "Handwriting photo": d in hw, "Lesson completed": d in days_done}
                  for d in range(1, 36)], hide_index=True)

    st.markdown("**" + tr("Final exam attempts", "فائنل امتحان کی کوششیں") + "**")
    history = (s.get("exam35") or {}).get("history", [])
    if history:
        st.dataframe([{"Date": h.get("date"), "Score": f"{h.get('score')}/{h.get('total')}", "Result": h.get("result"),
                       "Tab/app switches": h.get("leaves", 0), "Minutes taken": round(h.get("secs", 0) / 60, 1)}
                      for h in reversed(history)], hide_index=True)
        st.caption(tr("Result: pass, fail, late (time over) or tabs (left the exam too often). "
                      "Very fast attempts or many tab switches need a closer look.",
                      "Result: pass, fail، late (وقت ختم) یا tabs (امتحان بہت بار چھوڑا)۔ بہت کم وقت یا زیادہ ٹیب بدلنے والوں پر نظر رکھیں۔"))
    else:
        st.info(tr("The student has not taken the new final exam yet.", "طالب علم نے ابھی نیا فائنل امتحان نہیں دیا۔"))

    _reset_exam(uid, s)

    st.markdown("**" + tr("Quizzes (best score)", "کوئز (بہترین سکور)") + "**")
    st.dataframe([{"Quiz": f"{i + 1}. {q[0]}",
                   "Correct answers": f"{quiz[str(i)]}/10" if str(i) in quiz else "not attempted",
                   "Passed": quiz.get(str(i), 0) >= course_extra.PASS}
                  for i, q in enumerate(course_extra.QUIZZES)], hide_index=True)

    st.markdown("**" + tr("Handwriting photos", "لکھائی کی تصاویر") + "**")
    if hw:
        day = st.selectbox(tr("Day", "دن"), sorted(hw), key=f"hw_day_{uid}")
        pic = uploads.load(uid, "handwriting", day)
        if pic:
            st.image(pic["image"], caption=f"Day {day} - {pic['date']}", width=600)
    else:
        st.info(tr("No handwriting photo uploaded yet.", "ابھی کوئی لکھائی کی تصویر اپ لوڈ نہیں ہوئی۔"))

    st.markdown("**" + tr("Projects", "پراجیکٹس") + "**")
    if not projects:
        st.info(tr("No projects submitted yet.", "ابھی کوئی پراجیکٹ جمع نہیں ہوا۔"))
    for number, code in sorted(projects.items(), key=lambda item: int(item[0])):
        n = int(number)
        with st.expander(f"{n + 1}. {course_extra.PROJECTS[n][0]}"):
            st.code(code, language="python")
            if n in shots:
                pic = uploads.load(uid, "project_shots", n)
                if pic:
                    st.image(pic["image"], caption=f"Output screenshot - {pic['date']}", width=500)

    final_project.review_box(uid, s, reviewer)


def _reset_exam(uid, s):
    """Admin: give the student a fresh set of attempts (clears the 24 h limit, the wait time and a running exam).
    The history of past attempts and the best score stay."""
    rec = s.get("exam35") or {}
    if not rec or exam.passed(s):
        return
    with st.expander(tr("Reset exam attempts for this student", "اس طالب علم کی امتحان کی کوششیں ری سیٹ کریں")):
        st.caption(tr("Use this when a student lost attempts because of a problem (internet, power cut). "
                      "Past results stay in the history.",
                      "جب کسی طالب علم کی کوششیں کسی مسئلے (انٹرنیٹ، بجلی) کی وجہ سے ضائع ہوئی ہوں تو استعمال کریں۔ پرانے نتائج ہسٹری میں رہتے ہیں۔"))
        sure = st.checkbox(tr("I am sure", "مجھے یقین ہے"), key=f"reset_sure_{uid}")
        if st.button(tr("Reset attempts", "کوششیں ری سیٹ کریں"), key=f"reset_btn_{uid}", disabled=not sure):
            auth.db().collection("students").document(uid).update(
                {"exam35.attempts": [], "exam35.ended": 0, "exam35.active": firestore.DELETE_FIELD})
            st.success(tr("Done. Press Refresh data to see the change.", "ہو گیا۔ تبدیلی دیکھنے کے لیے Refresh دبائیں۔"))


def _backup():
    """A copy of all student records that the admin keeps on their own computer (safe before every update)."""
    st.subheader(tr("Backup", "بیک اپ"))
    st.caption(tr("Student data lives in Firebase, not in the website files, so a website update does not touch it. "
                  "Still, download a backup now and then. Pictures are not included (see each student's report).",
                  "طلبہ کا ڈیٹا ویب سائٹ کی فائلوں میں نہیں بلکہ Firebase میں ہوتا ہے، اس لیے ویب سائٹ اپڈیٹ سے ختم نہیں ہوتا۔ "
                  "پھر بھی کبھی کبھی بیک اپ ڈاؤن لوڈ کر لیں۔ تصاویر شامل نہیں۔"))
    if st.button(tr("Prepare backup", "بیک اپ تیار کریں")):
        data = {"saved_on": auth.today().strftime("%d-%m-%Y")}
        for name in ("students", "certificates", "reviews", "counters"):
            data[name] = {d.id: d.to_dict() for d in auth.db().collection(name).limit(5000).stream()}
        st.session_state["_backup"] = (data["saved_on"], json.dumps(data, ensure_ascii=False, default=str, indent=1))
    ready = st.session_state.get("_backup")
    if ready:
        st.download_button(tr("Download backup (JSON)", "بیک اپ ڈاؤن لوڈ (JSON)"), ready[1].encode("utf-8"),
                           f"msm_backup_{ready[0]}.json", "application/json")
        st.warning(tr("This file contains private student data (emails, phones). Keep it safe.",
                      "اس فائل میں طلبہ کا نجی ڈیٹا ہے (ای میل، فون)۔ اسے محفوظ رکھیں۔"))
