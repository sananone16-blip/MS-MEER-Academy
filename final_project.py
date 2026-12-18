"""Final project: after passing the final exam the student builds an app of their own choice.

students/{uid}.final_project35 = {"title", "status": "submitted" | "approved" | "changes", "submitted", "feedback", "reviewed", "reviewer"}
students/{uid}/final_project/main = {"description", "how_to_run", "reflection", "uses", "link", "code"}
students/{uid}/final_project/zip  = {"name", "data": bytes}             (optional: a zip with the whole app)
students/{uid}/final_project_shots/{1|2|3} = pictures (1 = handwritten plan, 2 and 3 = screenshots of the running app)
"""
import io
import re
import zipfile

import streamlit as st

import auth
import exam
import security
import uploads
from i18n import tr
from icons import ic

REQUIRED = True            # the certificate needs an approved final project (False = not needed)
NEEDS_APPROVAL = True      # True: the teacher must approve it. False: submitting is enough
MIN_DESCRIPTION = 100      # characters
MIN_REFLECTION = 80
MIN_USES = 4               # concepts of the course that the app must use
MAX_ZIP = 700 * 1024
MAX_CODE = 30000
USES = ["Functions", "Lists, tuples, sets or dictionaries", "Loops (for / while)", "input() and if / elif / else",
        "try / except for errors", "f-strings, comments or docstrings"]
IDEAS = ["Expense tracker", "To-do list manager", "Quiz game with score", "Student result / marks manager",
         "Simple bank account system", "Unit converter", "Password generator and checker", "Hangman or number guessing game",
         "Contact book", "Daily habit tracker"]
_BAD_EXT = (".exe", ".dll", ".bat", ".cmd", ".msi", ".scr", ".com", ".jar", ".apk", ".vbs", ".ps1", ".sh")
_URL = re.compile(r"https?://[^\s<>\"']{4,180}")
_STATUS = {"submitted": ("Waiting for review", "جائزے کا انتظار"), "approved": ("Approved", "منظور"),
           "changes": ("Changes needed", "تبدیلی درکار")}


def done(student):
    """Is the final project finished as far as the certificate is concerned?"""
    if not REQUIRED:
        return True
    status = (student.get("final_project35") or {}).get("status")
    return status == "approved" or (not NEEDS_APPROVAL and status == "submitted")


def status_text(student):
    rec = student.get("final_project35") or {}
    return _STATUS.get(rec.get("status"), ("Not started", ""))[0] if rec else "Not started"


def _doc(uid, name):
    return auth.db().collection("students").document(uid).collection("final_project").document(name)


def load(uid, name="main"):
    snap = _doc(uid, name).get()
    return snap.to_dict() if snap.exists else None


def check_zip(file):
    """(bytes, error). Looks inside the zip but never runs anything."""
    if file.size > MAX_ZIP:
        return None, tr("The zip is too big (maximum 700 KB). Leave out big files.", "زپ فائل بہت بڑی ہے (زیادہ سے زیادہ 700 KB)۔")
    data = file.getvalue()
    if not zipfile.is_zipfile(io.BytesIO(data)):
        return None, tr("This is not a valid .zip file.", "یہ درست .zip فائل نہیں ہے۔")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        infos = z.infolist()
        if len(infos) > 60 or sum(i.file_size for i in infos) > 5 * 1024 * 1024:
            return None, tr("The zip has too many or too large files.", "زپ میں فائلیں بہت زیادہ یا بہت بڑی ہیں۔")
        for i in infos:
            name = i.filename.replace("\\", "/")
            if name.startswith("/") or ".." in name.split("/") or name.lower().endswith(_BAD_EXT):
                return None, tr("The zip contains a file that is not allowed.", "زپ میں ایسی فائل ہے جس کی اجازت نہیں۔")
    return data, None


def page(uid, student):
    st.header(ic("award") + " " + tr("Final Project", "فائنل پراجیکٹ"))
    if not exam.passed(student):
        st.warning(tr("Locked. Pass the Final Exam first, then build an app of your own choice.",
                      "بند ہے۔ پہلے فائنل امتحان پاس کریں، پھر اپنی مرضی کی ایک ایپ بنائیں۔"))
        return
    rec = student.get("final_project35") or {}
    status = rec.get("status")
    if status in _STATUS:
        text = tr(*_STATUS[status])
        {"approved": st.success, "submitted": st.info, "changes": st.warning}[status](
            f"{text}: **{rec.get('title', '')}**")
        if rec.get("feedback"):
            st.write(tr("Teacher's feedback", "استاد کی رائے") + ": " + rec["feedback"])
    if status == "approved":
        st.write(tr("Well done! Open the Certificate page.", "شاباش! سرٹیفکیٹ کا صفحہ کھولیں۔"))
        return
    st.write(tr("Build an app of your own choice with Python, using what you learned in this course. "
                "The teacher will read your work before approving it.",
                "اس کورس میں جو سیکھا اسے استعمال کر کے Python میں اپنی مرضی کی ایک ایپ بنائیں۔ "
                "منظوری سے پہلے استاد آپ کا کام دیکھیں گے۔"))
    with st.expander(tr("Ideas (or choose your own)", "آئیڈیاز (یا اپنا خود چنیں)")):
        st.write(" • ".join(IDEAS))
    st.markdown(tr(
        f"**Rules:** it must be your own work and use at least {MIN_USES} of these: " + ", ".join(USES) + ". "
        "You must explain it in your own words, upload a photo of your handwritten plan (what the app does, "
        "its menu and steps) and screenshots of the app running.",
        f"**شرائط:** کام آپ کا اپنا ہو اور ان میں سے کم از کم {MIN_USES} چیزیں استعمال ہوں: " + "، ".join(USES) + "۔ "
        "اپنے الفاظ میں وضاحت لکھیں، ہاتھ سے لکھے پلان (ایپ کیا کرتی ہے، مینو اور مراحل) کی تصویر اور چلتی ایپ کے اسکرین شاٹ دیں۔"))

    st.subheader(tr("1. Pictures", "1۔ تصاویر"))
    have = set(student.get("fpshots35", []))
    st.caption(tr("Handwritten plan (required)", "ہاتھ سے لکھا پلان (ضروری)"))
    uploads.picture_box(uid, "final_project_shots", 1, tr("Upload your handwritten plan (JPG or PNG)", "ہاتھ سے لکھے پلان کی تصویر اپ لوڈ کریں"), "fp_plan")
    st.caption(tr("Screenshots of your running app (at least one)", "چلتی ایپ کے اسکرین شاٹ (کم از کم ایک)"))
    uploads.picture_box(uid, "final_project_shots", 2, tr("Screenshot 1 (JPG or PNG)", "اسکرین شاٹ 1"), "fp_shot2")
    uploads.picture_box(uid, "final_project_shots", 3, tr("Screenshot 2 (optional)", "اسکرین شاٹ 2 (اختیاری)"), "fp_shot3")

    st.subheader(tr("2. Details and code", "2۔ تفصیل اور کوڈ"))
    old = load(uid) or {}
    with st.form("final_project_form"):
        title = st.text_input(tr("App name", "ایپ کا نام"), rec.get("title", ""), max_chars=60)
        description = st.text_area(tr("What does your app do and who is it for?", "آپ کی ایپ کیا کرتی ہے اور کس کے لیے ہے؟"),
                                   old.get("description", ""), max_chars=1200, height=130)
        uses = st.multiselect(tr("My app uses", "میری ایپ میں استعمال ہوا"), USES, [u for u in old.get("uses", []) if u in USES])
        reflection = st.text_area(tr("Which part was hardest and how did you solve it?", "کون سا حصہ سب سے مشکل تھا اور آپ نے کیسے حل کیا؟"),
                                  old.get("reflection", ""), max_chars=800, height=110)
        how = st.text_input(tr("How to run it (example: python app.py)", "کیسے چلائیں (مثال: python app.py)"),
                            old.get("how_to_run", ""), max_chars=300)
        link = st.text_input(tr("Link to the code or a demo (optional)", "کوڈ یا ڈیمو کا لنک (اختیاری)"), old.get("link", ""), max_chars=200)
        pasted = st.text_area(tr("Paste your main code here", "اپنا مین کوڈ یہاں پیسٹ کریں"), old.get("code", ""),
                              height=260, max_chars=MAX_CODE)
        code_file = st.file_uploader(tr("or upload the main .py file", "یا مین .py فائل اپ لوڈ کریں"), type=["py"], key="fp_code")
        zip_file = st.file_uploader(tr("Extra files as one .zip (optional, up to 700 KB)", "باقی فائلیں ایک .zip میں (اختیاری)"),
                                    type=["zip"], key="fp_zip")
        send = st.form_submit_button(tr("Submit final project", "فائنل پراجیکٹ جمع کریں"), type="primary")
    if not send:
        return
    problems = []
    title, e = security.clean(title, 60, label=tr("App name", "ایپ کا نام"))
    problems += [e] if e else []
    description, e = security.clean(description, 1200, multiline=True, label=tr("Description", "تفصیل"))
    problems += [e] if e else []
    reflection, e = security.clean(reflection, 800, multiline=True, label=tr("Your explanation", "آپ کی وضاحت"))
    problems += [e] if e else []
    how, e = security.clean(how, 300, required=False, label=tr("How to run", "کیسے چلائیں"))
    problems += [e] if e else []
    code = pasted
    if code_file is not None:
        code, e = uploads.read_code_file(code_file, MAX_CODE)
        problems += [e] if e else []
    else:
        code, e = security.clean(code, MAX_CODE, multiline=True, code=True, required=False, label=tr("Code", "کوڈ"))
        problems += [e] if e else []
    zipped = None
    if zip_file is not None:
        zipped, e = check_zip(zip_file)
        problems += [e] if e else []
    link = link.strip()
    if link and not _URL.fullmatch(link):
        problems.append(tr("The link must start with http:// or https://", "لنک http:// یا https:// سے شروع ہونا چاہیے۔"))
    if len(description) < MIN_DESCRIPTION:
        problems.append(tr(f"Describe your app in at least {MIN_DESCRIPTION} characters.", f"ایپ کی تفصیل کم از کم {MIN_DESCRIPTION} حروف میں لکھیں۔"))
    if len(reflection) < MIN_REFLECTION:
        problems.append(tr(f"Explain the hardest part in at least {MIN_REFLECTION} characters.", f"مشکل حصے کی وضاحت کم از کم {MIN_REFLECTION} حروف میں لکھیں۔"))
    if len(uses) < MIN_USES:
        problems.append(tr(f"Choose at least {MIN_USES} course topics that your app uses.", f"کم از کم {MIN_USES} ایسے موضوعات چنیں جو ایپ میں استعمال ہوئے۔"))
    if not code.strip() and not (zipped or load(uid, "zip")):
        problems.append(tr("Add your code (paste, .py file or .zip).", "اپنا کوڈ شامل کریں (پیسٹ، .py یا .zip)۔"))
    if 1 not in have:
        problems.append(tr("Upload the photo of your handwritten plan.", "ہاتھ سے لکھے پلان کی تصویر اپ لوڈ کریں۔"))
    if not (have & {2, 3}):
        problems.append(tr("Upload at least one screenshot of the running app.", "چلتی ایپ کا کم از کم ایک اسکرین شاٹ اپ لوڈ کریں۔"))
    problems = [p for p in problems if p]
    if problems:
        for p in problems:
            st.error(p)
        return
    _doc(uid, "main").set({"description": description, "how_to_run": how, "reflection": reflection, "uses": uses,
                           "link": link, "code": code})
    if zipped:
        _doc(uid, "zip").set({"name": zip_file.name[:80], "data": zipped})
    auth.db().collection("students").document(uid).update({"final_project35": {
        "title": title, "status": "submitted" if NEEDS_APPROVAL else "approved",
        "submitted": auth.today().strftime("%d-%m-%Y"), "feedback": "", "reviewed": "", "reviewer": ""}})
    st.success(tr("Submitted! The teacher will review it.", "جمع ہو گیا! استاد جائزہ لیں گے۔"))
    st.rerun()


def review_box(uid, s, reviewer):
    """Admin: read the student's final project and approve it or ask for changes."""
    rec = s.get("final_project35") or {}
    st.markdown("**" + tr("Final project", "فائنل پراجیکٹ") + "**")
    if not rec:
        st.info(tr("Not submitted yet.", "ابھی جمع نہیں ہوا۔"))
        return
    st.write(f"**{rec.get('title', '')}** - {tr(*_STATUS.get(rec.get('status'), ('', '')))} "
             f"({tr('submitted', 'جمع')} {rec.get('submitted', '')})")
    main = load(uid) or {}
    st.write(main.get("description", ""))
    st.caption(tr("Uses", "استعمال") + ": " + ", ".join(main.get("uses", [])))
    st.write("**" + tr("Hardest part (student's words)", "مشکل حصہ (طالب علم کے الفاظ)") + ":** " + main.get("reflection", ""))
    if main.get("how_to_run"):
        st.write("**" + tr("How to run", "کیسے چلائیں") + ":** " + main["how_to_run"])
    if main.get("link"):
        st.write("**" + tr("Link", "لنک") + ":** `" + main["link"] + "`")
    if main.get("code"):
        with st.expander(tr("Code", "کوڈ")):
            st.code(main["code"], language="python")
    zipped = load(uid, "zip")
    if zipped:
        st.download_button(tr("Download the student's zip", "طالب علم کی zip ڈاؤن لوڈ کریں"), bytes(zipped["data"]),
                           zipped.get("name", "project.zip"), "application/zip", key=f"fpzip_{uid}")
    for key, caption in ((1, "Handwritten plan"), (2, "Screenshot 1"), (3, "Screenshot 2")):
        if key in set(s.get("fpshots35", [])):
            pic = uploads.load(uid, "final_project_shots", key)
            if pic:
                st.image(pic["image"], caption=f"{caption} - {pic['date']}", width=500)
    with st.form(f"fp_review_{uid}"):
        decision = st.radio(tr("Decision", "فیصلہ"), ["Approve", "Ask for changes"], horizontal=True)
        feedback = st.text_area(tr("Feedback for the student", "طالب علم کے لیے رائے"), rec.get("feedback", ""), max_chars=600)
        save = st.form_submit_button(tr("Save decision", "فیصلہ محفوظ کریں"), type="primary")
    if save:
        feedback, error = security.clean(feedback, 600, multiline=True, required=decision == "Ask for changes",
                                         label=tr("Feedback", "رائے"))
        if error:
            st.error(error)
            return
        auth.db().collection("students").document(uid).update({"final_project35.status": "approved" if decision == "Approve" else "changes",
                                                               "final_project35.feedback": feedback,
                                                               "final_project35.reviewed": auth.today().strftime("%d-%m-%Y"),
                                                               "final_project35.reviewer": reviewer})
        st.success(tr("Saved. Press Refresh data to see the new status in the table.", "محفوظ ہو گیا۔ ٹیبل میں نیا اسٹیٹس دیکھنے کے لیے Refresh دبائیں۔"))
