"""Python in Urdu - 35 Days Course (MS Meer AI Academy)."""
import io
import math
import random
import re
from pathlib import Path

import streamlit as st
from icons import ic, mask
from PIL import Image, ImageDraw, ImageFont, ImageOps

import ai_teacher
import auth
import course_extra
import extras
import security
import uploads
import video
from i18n import language_switch, social_buttons, tr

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


def certificate_image(cert, student=None):
    """Navy and gold A4 landscape certificate with verify QR, as PDF bytes."""
    student = student or {}
    W, H, white = 2000, 1414, "#e8eefc"
    img = Image.composite(Image.new("RGB", (W, H), "#060c1c"), Image.new("RGB", (W, H), "#162a50"),
                          Image.radial_gradient("L").resize((W, H)))
    gold = Image.new("L", (W, H), 0)  # everything drawn here gets the gold gradient
    g, d = ImageDraw.Draw(gold), ImageDraw.Draw(img)
    fancy = lambda size: ImageFont.truetype(str(ROOT / "texgyrechorus-mediumitalic.otf"), size)

    def text(y, value, f, on=None, x=1000, limit=1500):
        while f.size > 20 and d.textlength(value, font=f) > limit:
            f = f.font_variant(size=f.size - 2)
        (on or g).text((x, y), value, font=f, fill=255 if on is None else white, anchor="mm")

    g.rectangle((40, 40, 1960, 1374), outline=255, width=12)
    g.rectangle((68, 68, 1932, 1346), outline=255, width=3)
    for x, sx in ((94, 1), (1906, -1)):
        for y, sy in ((94, 1), (1320, -1)):
            for k in (0, 18):
                g.line((x + sx * k, y + sy * 164, x + sx * k, y + sy * k, x + sx * 164, y + sy * k), fill=255, width=4)
            cx, cy = x + sx * 54, y + sy * 54
            g.polygon([(cx, cy - 18), (cx + 18, cy), (cx, cy + 18), (cx - 18, cy)], fill=255)

    round_mask = Image.new("L", (240, 240), 0)
    ImageDraw.Draw(round_mask).ellipse((0, 0, 239, 239), fill=255)
    img.paste(Image.open(LOGO).convert("RGB").resize((240, 240)), (880, 110), round_mask)
    g.ellipse((877, 107, 1123, 353), outline=255, width=6)

    text(420, ACADEMY.upper(), font(80, True))
    text(532, "Certificate of Completion", fancy(96))
    text(624, "This certificate is proudly presented to", font(40), d)
    text(752, cert["name"], fancy(140))
    g.line((520, 840, 1480, 840), fill=255, width=3)
    text(886, f"for successfully completing all {DAYS} days of", font(40), d)
    text(940, COURSE, font(50), d)
    text(987, "Director & Instructor: MS MEER", font(32, True), d)
    text(1020, ACADEMY, font(22), d)

    for x, file, title in ((460, "signature_director.png", "Director"),
                           (1540, "signature_instructor.png", "Instructor")):
        ink = Image.open(ROOT / file).convert("L")
        ink = ink.crop(ink.point(lambda v: 255 if v > 40 else 0).getbbox())
        ink.thumbnail((300, 150))
        gold.paste(255, (x - ink.width // 2, 1170 - ink.height), ink)
        g.line((x - 210, 1180, x + 210, 1180), fill=255, width=3)
        text(1215, title, font(36), x=x)

    for i in range(44):  # seal
        a = math.radians(i * 360 / 44)
        g.line((1000 + 88 * math.cos(a), 1150 + 88 * math.sin(a),
                1000 + 112 * math.cos(a), 1150 + 112 * math.sin(a)), fill=255, width=8)
    g.ellipse((920, 1070, 1080, 1230), outline=255, width=8)
    text(1135, str(DAYS), font(64, True))
    text(1186, "DAYS", font(28))

    issued = f"Certificate No: {cert['number']}     Issue Date: {cert['date']}"
    text(1283, issued, font(30), d)
    if student.get("admission_no"):
        text(1321, f"Admission No: {student['admission_no']}     Admission Date: {student.get('admission_date', '')}",
             font(30), d)

    for y, line, name in ((1283, issued, "award"), (1321, "admission", "idcard")):
        if name == "idcard":
            if not student.get("admission_no"):
                continue
            line = f"Admission No: {student['admission_no']}     Admission Date: {student.get('admission_date', '')}"
        g.bitmap((int(1000 - d.textlength(line, font=font(30)) / 2) - 44, y - 15), mask(name), fill=255)

    shade = Image.linear_gradient("L").rotate(90).resize((250, H))
    band = Image.new("L", (W, H))
    for i in range(W // 250):
        band.paste(shade if i % 2 else ImageOps.mirror(shade), (i * 250, 0))
    img.paste(Image.composite(Image.new("RGB", (W, H), "#ffeeb4"), Image.new("RGB", (W, H), "#b08530"), band),
              (0, 0), gold)

    img.paste(auth.qr_image(auth.verify_text(cert["number"], "cert"), 170), (1560, 140))
    d.text((1645, 335), "Scan to verify", font=font(28), fill=white, anchor="mm")
    return img


def certificate_pdf(cert, student=None):
    out = io.BytesIO()
    certificate_image(cert, student).save(out, "PDF", resolution=171, quality=95, subsampling=0)
    return out.getvalue()


def lesson_page(uid, student, done):
    finished = len(done)
    st.progress(finished / DAYS, text=tr(f"{finished}/{DAYS} completed", f"{finished}/{DAYS} مکمل"))
    unlocked = min(finished + 1, DAYS)
    day = st.selectbox(
        tr("Lesson", "سبق"), range(1, DAYS + 1), index=unlocked - 1, key=f"day_{finished}",
        format_func=lambda n: f"{tr('Day', 'دن')} {n}: {LESSONS[n - 1][0]}" + (f" ({tr('done', 'مکمل')})" if n in done else "" if n == unlocked else f" ({tr('locked', 'بند')})"))
    if day > unlocked:
        st.warning(tr(f"Day {day} is locked. Complete Day {unlocked} first.", f"دن {day} بند ہے۔ پہلے دن {unlocked} مکمل کریں۔"))
        return
    title, task = LESSONS[day - 1]
    _lesson_content(uid, student, done, day, title, task)
    ai_teacher.render(day, title, task)  # "Ask AI Teacher" box at the bottom of every open lesson


def _lesson_content(uid, student, done, day, title, task):
    st.header(f"{tr('Day', 'دن')} {day}: {title}")
    saved = (student.get("video35") or {}).get(str(day), {})
    result = video.video_player(PLAYLIST, day, key=f"video{day}", saved=saved)
    pct = video.store(uid, day, saved, result)  # saves the percent and the stop position
    note = video.resume_text(saved)
    if note:
        st.caption(note)
    seen = set(student.get("watched35", []))
    if (result.completed == day or pct >= 80) and day not in seen:
        seen.add(day)
        auth.db().collection("students").document(uid).update({"watched35": sorted(seen)})
    st.caption(tr("Video credit", "ویڈیو بشکریہ") + ": CodeWithHarry (Haris Ali Khan)")
    st.info(f"{tr('Handwriting task', 'لکھنے کی مشق')}: {task}")
    wrote = uploads.picture_box(
        uid, "handwriting", day,
        tr("Upload a photo of your handwritten task (JPG or PNG)", "اپنی ہاتھ سے لکھی مشق کی تصویر اپ لوڈ کریں (JPG یا PNG)"),
        f"hw_file{day}")
    if day in done:
        st.success(tr("Completed", "مکمل"))
        return
    watched = day in seen
    if not watched:
        st.caption(tr("Watch at least 80% of the video to unlock Mark as Complete.", "مکمل کا بٹن کھولنے کے لیے کم از کم 80% ویڈیو دیکھیں۔"))
    if not wrote:
        st.caption(tr("Upload your handwriting photo to unlock Mark as Complete.", "مکمل کا بٹن کھولنے کے لیے لکھائی کی تصویر اپ لوڈ کریں۔"))
    if st.button(tr("Mark as Complete", "مکمل کریں"), type="primary", disabled=not (watched and wrote)):
        auth.save_progress(uid, sorted(done | {day}))
        st.rerun()


def exam_page(uid, student, done):
    st.header(tr(ic("assignment") + " " + "Final Exam", ic("assignment") + " " + "فائنل امتحان"))
    if len(done) < DAYS:
        st.warning(tr(f"Locked. {len(done)}/{DAYS} completed.", f"بند ہے۔ {len(done)}/{DAYS} مکمل۔"))
        return
    if student.get("final", 0) >= EXAM_PASS:
        st.success(tr(f"Passed: {student['final']}/{len(EXAM)}. Open the Certificate page.", f"کامیاب: {student['final']}/{len(EXAM)}۔ سرٹیفکیٹ کا صفحہ کھولیں۔"))
        return
    with st.form("exam"):
        answers = []
        for i, (question, *options) in enumerate(EXAM):
            random.Random(i).shuffle(options)
            answers.append(st.radio(f"{i + 1}. {question}", options, index=None, key=f"q{i}"))
        if st.form_submit_button(tr("Submit exam", "امتحان جمع کریں")):
            score = sum(a == q[1] for a, q in zip(answers, EXAM))
            auth.db().collection("students").document(uid).update({"final": score})
            if score >= EXAM_PASS:
                st.success(tr(f"Passed: {score}/{len(EXAM)}. Open the Certificate page.", f"کامیاب: {score}/{len(EXAM)}۔ سرٹیفکیٹ کا صفحہ کھولیں۔"))
            else:
                st.error(tr(f"{score}/{len(EXAM)}. You need {EXAM_PASS}. Please try again.", f"{score}/{len(EXAM)}۔ کامیابی کے لیے {EXAM_PASS} درکار ہیں۔ دوبارہ کوشش کریں۔"))


def certificate_page(uid, student, done):
    st.header(tr(ic("workspace_premium") + " " + "Certificate", ic("workspace_premium") + " " + "سرٹیفکیٹ"))
    cert = student.get("certificate35")
    if not cert:
        todo = course_extra.pending(student)
        checks = [(len(done) >= DAYS, tr(f"Days completed: {len(done)}/{DAYS}", f"مکمل دن: {len(done)}/{DAYS}")),
                  (student.get("final", 0) >= EXAM_PASS, tr("Final exam passed", "فائنل امتحان پاس")),
                  (sum(v >= course_extra.PASS for v in (student.get("quiz35") or {}).values()) >= 10, tr("10 quizzes passed", "10 کوئز کامیاب")),
                  (len(student.get("projects35") or {}) >= 10, tr("10 projects submitted", "10 پراجیکٹ جمع"))]
        for ok, text in checks:
            st.write(ic('check' if ok else 'circle') + f" {text}")
        if len(done) < DAYS or student.get("final", 0) < EXAM_PASS:
            st.warning(tr("Complete all 35 days and pass the Final Exam.", "تمام 35 دن مکمل کریں اور فائنل امتحان پاس کریں۔"))
            return
        if todo:
            st.warning("" + " • ".join(todo))
            return
    if not extras.has_review(uid):
        st.info(tr("Please rate and review the course to get your certificate.", "سرٹیفکیٹ لینے کے لیے پہلے کورس کو ریٹنگ اور رائے دیں۔"))
        extras.review_form(uid, student)
        return
    if not cert:
        cert = auth.create_certificate(auth.db().transaction(), uid, student["full_name"])
    st.success(tr(f"Congratulations! {cert['number']}", f"مبارک ہو! {cert['number']}"))
    st.image(certificate_image(cert, student), width="stretch", output_format="PNG")
    st.download_button(tr("Download Certificate (PDF)", "سرٹیفکیٹ ڈاؤن لوڈ کریں (PDF)"), certificate_pdf(cert, student),
                       f"{cert['number']}.pdf", "application/pdf")


st.set_page_config(page_title=f"{COURSE} | {ACADEMY}", page_icon=Image.open(LOGO), layout="wide")
security.require_secrets(["FIREBASE_WEB_API_KEY", "firebase_service_account"])  # all keys live in Streamlit Secrets
SAFE_ID = re.compile(r"[A-Za-z0-9\-]{1,40}")  # admission / certificate numbers only
for param, page_fn in (("cert", auth.verify_certificate), ("verify", auth.verify_page)):
    if st.query_params.get(param):
        value = str(st.query_params[param]).strip()
        page_fn(value) if SAFE_ID.fullmatch(value) else st.error(tr("Invalid link.", "لنک درست نہیں ہے۔"))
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
    labels = {"Lessons": ("menu_book", "اسباق"), "Quizzes": ("quiz", "کوئز"), "Projects": ("code", "پراجیکٹس"),
              "Final Exam": ("assignment", "فائنل امتحان"), "Certificate": ("workspace_premium", "سرٹیفکیٹ"),
              "Profile & ID Card": ("badge", "پروفائل اور کارڈ"), "Rate & Review": ("star", "ریٹنگ اور رائے"),
              "About": ("info", "تعارف"), "Admin": ("shield", "ایڈمن")}
    page = st.radio(tr("Menu", "مینو"), pages,
                    format_func=lambda p: ic(labels[p][0]) + f" {tr(p, labels[p][1])}")
    language_switch()
    social_buttons("side")
    if st.button(tr("Logout", "لاگ آؤٹ")):
        auth.end_session()
        st.rerun()

if page != "Lessons":
    video.leave()  # the next lesson opens at the saved position
st.title(COURSE)
st.caption(tr(f"By {ACADEMY}. Lecturer: {LECTURER}", f"{ACADEMY}۔ لیکچرر: {LECTURER}"))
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
    st.header(tr("About", "تعارف"))
    st.write(f"**{ACADEMY}**")
    st.write(tr(f"Lecturer: {LECTURER}", f"لیکچرر: {LECTURER}"))
    st.write(tr("Email", "ای میل") + ": [msmeeraiacademy@gmail.com](mailto:msmeeraiacademy@gmail.com)")
    social_buttons("about")
elif page == "Rate & Review":
    extras.review_page(uid, student)
elif page == "Admin":
    if auth.require_admin(student):  # everybody else sees "Access Denied"
        extras.admin_page(student, certificate_image, certificate_pdf, LESSONS)
