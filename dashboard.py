"""Student Dashboard: one screen with the whole course progress and the next step to take."""
import streamlit as st

import course_extra
import exam
import final_project
from i18n import tr
from icons import ic


def numbers(student, days_done, days_total=35):
    """Plain numbers used by the page (kept separate so they can be tested)."""
    quiz = student.get("quiz35") or {}
    return {"days": days_done, "days_total": days_total,
            "quizzes": sum(v >= course_extra.PASS for v in quiz.values()),
            "projects": len(student.get("projects35") or {}),
            "exam": exam.passed(student),
            "final_project": final_project.done(student),
            "certificate": bool(student.get("certificate35"))}


def next_step(n):
    """(English, Urdu) text for the most useful next action, or None when everything is finished."""
    if n["certificate"]:
        return None
    if n["days"] < n["days_total"]:
        return (f"Continue with Day {n['days'] + 1} in Lessons.", f"اسباق میں دن {n['days'] + 1} جاری رکھیں۔")
    if not n["exam"]:
        return "Pass the Final Exam.", "فائنل امتحان پاس کریں۔"
    if n["quizzes"] < 10:
        return (f"Pass the remaining quizzes ({n['quizzes']}/10).", f"باقی کوئز پاس کریں ({n['quizzes']}/10)۔")
    if n["projects"] < 10:
        return (f"Submit the remaining projects ({n['projects']}/10).", f"باقی پراجیکٹ جمع کریں ({n['projects']}/10)۔")
    if not n["final_project"]:
        return "Build and submit your Final Project.", "اپنا فائنل پراجیکٹ بنا کر جمع کریں۔"
    return "Open the Certificate page: rate the course and download your certificate.", \
        "سرٹیفکیٹ کا صفحہ کھولیں: کورس کو ریٹنگ دیں اور سرٹیفکیٹ ڈاؤن لوڈ کریں۔"


def page(student, done, days_total=35):
    st.header(ic("chart") + " " + tr("Dashboard", "ڈیش بورڈ"))
    n = numbers(student, len(done), days_total)
    st.progress(min(n["days"] / days_total, 1.0), text=tr(f"{n['days']}/{days_total} lessons completed",
                                                          f"{n['days']}/{days_total} اسباق مکمل"))
    c = st.columns(4)
    c[0].metric(tr("Lessons", "اسباق"), f"{n['days']}/{days_total}")
    c[1].metric(tr("Quizzes passed", "کامیاب کوئز"), f"{n['quizzes']}/10")
    c[2].metric(tr("Projects", "پراجیکٹس"), f"{n['projects']}/10")
    c[3].metric(tr("Final exam", "فائنل امتحان"), tr("Passed", "پاس") if n["exam"] else tr("Not passed", "باقی"))
    steps = [(n["days"] >= days_total, tr("All lessons completed", "تمام اسباق مکمل")),
             (n["exam"], tr("Final exam passed", "فائنل امتحان پاس")),
             (n["quizzes"] >= 10, tr("10 quizzes passed", "10 کوئز کامیاب")),
             (n["projects"] >= 10, tr("10 projects submitted", "10 پراجیکٹ جمع")),
             (n["final_project"], tr("Final project approved", "فائنل پراجیکٹ منظور")),
             (n["certificate"], tr("Certificate issued", "سرٹیفکیٹ جاری"))]
    for ok, text in steps:
        st.write(ic("check" if ok else "circle") + f" {text}")
    nxt = next_step(n)
    if nxt:
        st.info(tr("Next step: ", "اگلا قدم: ") + tr(*nxt))
    else:
        st.success(tr("Congratulations! Your course is complete.", "مبارک ہو! آپ کا کورس مکمل ہو گیا۔"))
