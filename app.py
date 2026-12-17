"""Python in Urdu - 35 Days Course (MS Meer AI Academy)."""
import io
import random
from pathlib import Path

import streamlit as st
from PIL import Image, ImageDraw, ImageFont

import auth
import course_extra
import extras
import video
from i18n import language_switch

ROOT = Path(__file__).parent
LOGO = ROOT / "ms_meer_ai_academy_logo.png"
COURSE, ACADEMY, LECTURER = "Python in Urdu - 35 Days Course", "MS Meer AI Academy", "Haris Ali Khan"
PLAYLIST = "PLu0W_9lII9agwh1XjRt242xIpHhPT2llg"
DAYS, EXAM_PASS = 35, 9  # pass mark: 9 of 15

# (day topic, handwriting task)
LESSONS = """Introduction to Python|Write 3 reasons to learn Python.
Where Python is used|List 5 things built with Python.
Modules and pip|Write what a module and pip are.
Your first program|Write a program that prints your name.
Comments and print|Write 2 comments and a print with sep and end.
Variables and data types|Make one variable of each basic type.
Operators and calculator|Write a calculator using + - * /.
Type casting|Convert "25" to int and add 5.
User input|Ask for a name and greet the user.
Strings|Write 3 ways to create a string.
String slicing|Slice the word PYTHON 3 ways.
String methods|Write upper, lower and replace examples.
If, elif, else|Write a program that gives a grade.
Time-based greeting|Greet according to the hour.
Match case|Print a day name using match.
For loops|Print the table of 5.
While loops|Count down from 10.
Break and continue|Show one example of each.
Functions|Write a function that adds two numbers.
Function arguments|Show default and keyword arguments.
Lists|Make a list of 5 subjects.
List methods|Use append, sort and reverse.
Tuples|Make a tuple and read its items.
Tuple methods|Use count and index.
Quiz game|Write 3 quiz questions in code.
f-strings|Print name and age with an f-string.
Docstrings|Add a docstring to a function.
Recursion|Write factorial using recursion.
Sets|Make two sets.
Set methods|Find union and intersection.
Dictionaries|Make a student dictionary.
Dictionary methods|Use get, update and pop.
For loop with else|Write a for-else example.
Exception handling|Handle division by zero.
Revision and finally|Write try, except, finally and revise your notes."""
LESSONS = [line.split("|") for line in LESSONS.splitlines()]

# question | correct | wrong | wrong
EXAM = """Which prints text in Python?|print()|echo()|show()
Type of 3.5?|float|int|str
Which starts a comment?|#|//|<!--
What does input() return?|str|int|bool
What is 7 // 2?|3|3.5|4
"PYTHON"[0:2] is?|PY|PYT|YT
Which is a list?|[1, 2]|(1, 2)|{1, 2}
Which cannot be changed?|tuple|list|dict
Which defines a function?|def|func|function
Which stops a loop?|break|continue|pass
list(range(3)) is?|[0, 1, 2]|[1, 2, 3]|[0, 1, 2, 3]
Which keeps only unique items?|set|list|tuple
Dictionary stores?|key-value pairs|only numbers|only text
Which catches errors?|try / except|if / else|for / in
A function calling itself is?|recursion|iteration|casting"""
EXAM = [line.split("|") for line in EXAM.splitlines()]


def font(size, bold=False):
    return ImageFont.truetype(str(ROOT / f"CrimsonText-{'SemiBold' if bold else 'Regular'}.ttf"), size)


def certificate_pdf(cert):
    """A4 landscape certificate, returned as PDF bytes."""
    img = Image.new("RGB", (1754, 1240), "#fffdf6")
    d = ImageDraw.Draw(img)
    d.rectangle((40, 40, 1714, 1200), outline="#b8902f", width=10)
    for y, text, size, bold in (
            (170, ACADEMY, 70, True), (290, "Certificate of Completion", 90, True),
            (420, "This certifies that", 40, False), (520, cert["name"], 80, True),
            (630, "has passed the final exam of", 40, False), (710, COURSE, 56, True),
            (810, f"Date: {auth.pretty_date(cert['date'])}    Certificate No: {cert['number']}", 34, False),
            (1010, LECTURER, 46, True), (1065, "Lecturer", 32, False),
            (1150, "Video lessons: CodeWithHarry (YouTube)", 26, False)):
        d.text((877, y), text, font=font(size, bold), fill="#1b2540", anchor="mm")
    img.paste(auth.qr_image(auth.verify_text(cert["number"], "cert"), 200), (1430, 920))
    out = io.BytesIO()
    img.save(out, "PDF", resolution=150)
    return out.getvalue()


def lesson_page(uid, student, done):
    finished = len(done)
    st.progress(finished / DAYS, text=f"{finished}/{DAYS} Completed")
    unlocked = min(finished + 1, DAYS)
    day = st.selectbox(
        "Lesson", range(1, DAYS + 1), index=unlocked - 1, key=f"day_{finished}",
        format_func=lambda n: f"{'✅' if n in done else '▶️' if n == unlocked else '🔒'} Day {n}: {LESSONS[n - 1][0]}")
    if day > unlocked:
        st.warning(f"🔒 Day {day} is locked. Complete Day {unlocked} first.")
        return
    title, task = LESSONS[day - 1]
    st.header(f"Day {day}: {title}")
    result = video.video_player(PLAYLIST, day, key=f"video{day}")
    seen = set(student.get("watched35", []))
    if result.completed == day and day not in seen:
        seen.add(day)
        auth.db().collection("students").document(uid).update({"watched35": sorted(seen)})
    st.caption("Video credit: CodeWithHarry (Haris Ali Khan)")
    st.info(f"✍️ Handwriting task: {task}")
    if day in done:
        st.success("Completed")
        return
    watched = day in seen
    if not watched:
        st.caption("Watch at least 80% of the video to unlock Mark as Complete.")
    wrote = st.checkbox("I finished the handwriting task", key=f"h{day}")
    if st.button("Mark as Complete", type="primary", disabled=not (watched and wrote)):
        auth.save_progress(uid, sorted(done | {day}))
        st.rerun()


def exam_page(uid, student, done):
    st.header("📝 Final Exam")
    if len(done) < DAYS:
        st.warning(f"🔒 Locked. {len(done)}/{DAYS} Completed.")
        return
    if student.get("final", 0) >= EXAM_PASS:
        st.success(f"Passed: {student['final']}/{len(EXAM)}. Open the Certificate page.")
        return
    with st.form("exam"):
        answers = []
        for i, (question, *options) in enumerate(EXAM):
            random.Random(i).shuffle(options)
            answers.append(st.radio(f"{i + 1}. {question}", options, index=None, key=f"q{i}"))
        if st.form_submit_button("Submit exam"):
            score = sum(a == q[1] for a, q in zip(answers, EXAM))
            auth.db().collection("students").document(uid).update({"final": score})
            if score >= EXAM_PASS:
                st.success(f"Passed: {score}/{len(EXAM)}. Open the Certificate page.")
            else:
                st.error(f"{score}/{len(EXAM)}. You need {EXAM_PASS}. Please try again.")


def certificate_page(uid, student, done):
    st.header("🎓 Certificate")
    cert = student.get("certificate35")
    if not cert:
        todo = course_extra.pending(student)
        checks = [(len(done) >= DAYS, f"Days completed: {len(done)}/{DAYS}"),
                  (student.get("final", 0) >= EXAM_PASS, "Final exam passed"),
                  (not any(x.startswith("Quizzes") for x in todo), "10 quizzes passed"),
                  (not any(x.startswith("Projects") for x in todo), "10 projects submitted")]
        for ok, text in checks:
            st.write(f"{'✅' if ok else '⬜'} {text}")
        if len(done) < DAYS or student.get("final", 0) < EXAM_PASS:
            st.warning("🔒 Complete all 35 days and pass the Final Exam.")
            return
        if todo:
            st.warning("🔒 " + " • ".join(todo))
            return
        cert = auth.create_certificate(auth.db().transaction(), uid, student["full_name"])
    st.success(f"Congratulations! {cert['number']}")
    st.download_button("Download Certificate (PDF)", certificate_pdf(cert),
                       f"{cert['number']}.pdf", "application/pdf")


st.set_page_config(page_title=f"{COURSE} | {ACADEMY}", page_icon=Image.open(LOGO), layout="wide")
if st.query_params.get("cert"):
    auth.verify_certificate(str(st.query_params["cert"]).strip())
    st.stop()
if st.query_params.get("verify"):
    auth.verify_page(str(st.query_params["verify"]).strip())
    st.stop()
uid, student = auth.require_login()
course_extra.require_terms(uid, student)
done = set(student.get("days35", []))

with st.sidebar:
    st.image(str(LOGO), width=90)
    st.write(f"**{student['full_name']}**  \n{student['admission_no']}")
    pages = ["Lessons", "Quizzes", "Projects", "Final Exam", "Certificate", "Profile & ID Card", "Rate & Review", "About"]
    if auth.is_admin(student):
        pages.append("Admin")
    page = st.radio("Menu", pages)
    language_switch()
    if st.button("Logout"):
        auth.end_session()
        st.rerun()

st.title(COURSE)
st.caption(f"By {ACADEMY} • Lecturer: {LECTURER}")
if page == "Lessons":
    lesson_page(uid, student, done)
elif page == "Quizzes":
    course_extra.quiz_page(uid, student, done)
elif page == "Projects":
    course_extra.project_page(uid, student, done)
elif page == "Final Exam":
    exam_page(uid, student, done)
elif page == "Certificate":
    certificate_page(uid, student, done)
elif page == "Profile & ID Card":
    extras.profile_page(uid, student)
    auth.show_card(student, "card_profile")
elif page == "About":
    st.header("About")
    st.write(f"**{ACADEMY}**  \nLecturer: {LECTURER}  \nYouTube channel: CodeWithHarry")
    st.link_button("Follow our WhatsApp channel for new updates",
                   "https://whatsapp.com/channel/0029VbEPkhwKLaHwvEze5m1r")
elif page == "Rate & Review":
    extras.review_page(uid, student)
elif auth.is_admin(student):
    extras.admin_page()
