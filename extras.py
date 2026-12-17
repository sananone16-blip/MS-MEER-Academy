import csv, io, random
import streamlit as st
from icons import ic
import auth
import course_extra
import review_ui
import security
import uploads
from cities import location_fields
from i18n import t, tr, COUNTRIES, PROVINCES






def profile_page(uid, student):
    st.header(ic("badge") + " " + "" + t("profile_title"))
    st.caption(t("locked_fields"))
    c1, c2 = st.columns(2)
    c1.text_input(t("full_name"), student["full_name"], disabled=True)
    c2.text_input(t("adm_no"), student["admission_no"], disabled=True)
    place = location_fields(COUNTRIES, student)
    with st.form("edit_profile"):
        phone = st.text_input(t("phone"), student.get("phone", ""), max_chars=20)
        education = st.text_input(t("education"), student.get("education", ""), max_chars=60)
        photo = st.file_uploader(t("photo_change"), type=["jpg", "jpeg", "png"])
        if st.form_submit_button(t("save"), type="primary"):
            phone, error = security.phone(phone)
            if error:
                return st.error(error)
            education, error = security.clean(education, 60, label=tr("Education", "تعلیم"))
            if error:
                return st.error(error)
            for key in ("country", "province", "city"):
                place[key], error = security.clean(place[key], 60, label=key.title())
                if error:
                    return st.error(error)
            update = {"phone": phone, "education": education, **place}
            if photo:
                if photo.size > 5 * 1024 * 1024:
                    return st.error(t("photo_big"))
                try:
                    update["photo"] = auth.photo_data(photo)
                except Exception:
                    return st.error(t("bad_photo"))
            auth.db().collection("students").document(uid).update(update)
            st.success(t("saved"))
            st.rerun()
    st.subheader(ic("key") + " " + t("change_pw"))
    with st.form("change_pw"):
        current = st.text_input(t("current_pw"), type="password", max_chars=128)
        new = st.text_input(t("new_pw"), type="password", help=t("password_help"), max_chars=128)
        if st.form_submit_button(t("change_pw")):
            wait = security.blocked_seconds(auth.db(), student["email"])
            if wait:
                return st.error(security.block_message(wait))
            user, error = auth.api("signInWithPassword", email=student["email"], password=current,
                                   returnSecureToken=True)
            if error:
                if st.session_state.get("api_error_code") in auth.WRONG_LOGIN_CODES:
                    security.register_failure(auth.db(), student["email"])
                return st.error(t("pw_wrong"))
            security.register_success(auth.db(), student["email"])
            if not auth.strong(new) or security.password_ok(new):
                return st.error(t("weak_pw"))
            _, error = auth.api("update", idToken=user["idToken"], password=new, returnSecureToken=False)
            st.error(error) if error else st.success(t("pw_changed"))


def admin_page(student, certificate_image, certificate_pdf, lessons=None):
    if not auth.require_admin(student):  # second lock: even if called by mistake, non-admins see nothing
        return
    st.header(ic("shield") + " " + "" + t("admin_title"))
    rows, projects, people, uids = [], {}, {}, {}
    for doc in auth.db().collection("students").limit(5000).stream():
        s = doc.to_dict()
        people[f"{s.get('admission_no')} - {s.get('full_name')}"] = s
        uids[f"{s.get('admission_no')} - {s.get('full_name')}"] = doc.id
        if s.get("projects35"):
            projects[f"{s.get('admission_no')} - {s.get('full_name')}"] = s["projects35"]
        done = len(set(s.get("days35", [])))
        rows.append({"Admission No": s.get("admission_no"), "Name": s.get("full_name"),
                     "Father": s.get("father_name"), "Admission Date": s.get("admission_date"),
                     "Country": s.get("country"), "Province": s.get("province"), "City": s.get("city"),
                     "Phone": s.get("phone"), "Email": s.get("email"), "Lessons": done,
                     "Videos watched (80%+)": len(set(s.get("watched35", []))),
                     "Handwriting photos": len(set(s.get("hw35", []))),
                     "Final exam": s.get("final", ""),
                     "Quizzes passed": sum(v >= 7 for v in (s.get("quiz35") or {}).values()),
                     "Quiz correct answers": f"{sum((s.get('quiz35') or {}).values())}/100",
                     "Projects": len(s.get("projects35") or {}),
                     "Project screenshots": len(set(s.get("shots35", []))),
                     "Certificate": (s.get("certificate35") or {}).get("number", "")})
    c1, c2 = st.columns(2)
    c1.metric(t("admin_total"), len(rows))
    c2.metric(t("cert"), sum(1 for r in rows if r["Certificate"]))
    word = st.text_input(ic("search") + " " + t("admin_search")).strip().lower()
    shown = [r for r in rows if not word or word in " ".join(str(v) for v in r.values()).lower()]
    st.dataframe(shown, hide_index=True)
    if shown:
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=list(shown[0]))
        writer.writeheader()
        writer.writerows({k: csv_safe(v) for k, v in r.items()} for r in shown)
        st.download_button(t("admin_csv"), out.getvalue().encode("utf-8-sig"), "students.csv", "text/csv")

    admin_documents(people, certificate_image, certificate_pdf)
    admin_student_detail(people, uids, lessons)

    st.subheader(tr("Student projects", "طلبہ کے پراجیکٹ"))
    if not projects:
        st.info(tr("No projects submitted yet.", "ابھی کوئی پراجیکٹ جمع نہیں ہوا۔"))
        return
    who = st.selectbox(tr("Student", "طالب علم"), list(projects))
    for number, code in sorted(projects[who].items(), key=lambda item: int(item[0])):
        with st.expander(tr("Project", "پراجیکٹ") + f" {int(number) + 1}"):
            st.code(code, language="python")


def _stamp(sec):
    sec = int(sec or 0)
    return f"{sec // 60}:{sec % 60:02d}"


def admin_student_detail(people, uids, lessons):
    """One student: lessons, videos, handwriting photos, quiz scores and projects."""
    st.subheader(tr("Student report", "طالب علم کی رپورٹ"))
    if not people:
        return
    label = st.selectbox(tr("Choose student", "طالب علم چنیں"), list(people), key="report_student")
    s, uid = people[label], uids[label]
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
    rows = []
    for day in range(1, 36):
        v = video.get(str(day)) or {}
        rows.append({"Day": day, "Lesson": lessons[day - 1][0] if lessons else "",
                     "Video watched %": int(v.get("pct", 0)), "Stopped at": _stamp(v.get("pos")),
                     "Video 80%+": day in seen, "Handwriting photo": day in hw, "Lesson completed": day in days_done})
    st.dataframe(rows, hide_index=True)

    st.markdown("**" + tr("Quizzes (best score)", "کوئز (بہترین سکور)") + "**")
    st.dataframe([{"Quiz": f"{i + 1}. {q[0]}", "Correct answers": f"{quiz.get(str(i), 0)}/10" if str(i) in quiz else "not attempted",
                   "Passed": quiz.get(str(i), 0) >= course_extra.PASS} for i, q in enumerate(course_extra.QUIZZES)],
                 hide_index=True)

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


def admin_documents(people, certificate_image, certificate_pdf):
    st.subheader(tr("Student card and certificate", "طالب علم کا کارڈ اور سرٹیفکیٹ"))
    if not people:
        return
    s = people[st.selectbox(tr("Choose student", "طالب علم چنیں"), list(people), key="doc_student")]
    auth.show_card(s, "admin_card")
    cert = s.get("certificate35")
    if cert:
        st.image(certificate_image(cert, s), width="stretch", output_format="PNG")
        st.download_button(tr("Download certificate (PDF)", "سرٹیفکیٹ ڈاؤن لوڈ کریں (PDF)"),
                           certificate_pdf(cert, s), f"{cert['number']}.pdf", "application/pdf",
                           key="admin_cert")
    else:
        st.info(tr("No certificate issued yet. Below is a preview only.",
                   "ابھی سرٹیفکیٹ جاری نہیں ہوا۔ نیچے صرف نمونہ ہے۔"))
        sample = certificate_image({"name": s.get("full_name", ""), "number": "SAMPLE",
                                    "date": auth.today().strftime("%d-%m-%Y")}, s)
        st.image(sample, width="stretch", output_format="PNG")


def csv_safe(value):
    """Stop spreadsheet apps from running user text as a formula."""
    text = str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


def has_review(uid):
    r = auth.db().collection("reviews").document(uid).get().to_dict() or {}
    return bool(r.get("rating") and r.get("comment"))


def review_form(uid, student):
    ref = auth.db().collection("reviews").document(uid)
    old = ref.get().to_dict() or {}
    st.markdown(review_ui.CSS, unsafe_allow_html=True)
    with st.container(key="review_card"):
        st.subheader(tr("Your feedback helps other students", "آپ کی رائے دوسرے طلبہ کی مدد کرتی ہے"))
        rating = review_ui.star_picker([tr("Poor", "کمزور"), tr("Fair", "مناسب"), tr("Good", "اچھا"),
                                        tr("Very Good", "بہت اچھا"), tr("Excellent", "بہترین")], old.get("rating", 0))
        comment = st.text_area(tr("Your review", "آپ کی رائے"), old.get("comment", ""), max_chars=1000, height=170,
                               placeholder="Apna experience likhein... Kya aapko Python seekhne me maza aaya?")
        st.caption(t("review_private"))
        with st.container(key="submit_review"):
            if st.button(tr("Submit Review ⭐", "رائے جمع کریں ⭐"), type="primary"):
                comment, problem = security.clean(comment, 1000, multiline=True, label=tr("Review", "رائے"))
                if not rating or not comment.strip() and not problem:
                    st.error(tr("Choose a star rating and write your review.", "ستاروں کی ریٹنگ چنیں اور اپنی رائے لکھیں۔"))
                elif problem:
                    st.error(problem)
                else:
                    ref.set({"name": student.get("full_name", ""), "email": student.get("email", ""),
                             "admission_no": student.get("admission_no", ""), "rating": int(rating),
                             "comment": comment.strip(), "date": auth.today().strftime("%d-%m-%Y")})
                    st.rerun()


def review_page(uid, student):
    """One review per student. Name, rating and comment are shown to all students."""
    st.header(ic("star") + " " + t("nav_review"))
    review_form(uid, student)
    rows = [d.to_dict() for d in auth.db().collection("reviews").stream()]
    if not rows:
        return
    rows.sort(key=lambda r: str(r.get("date", "")).split("-")[::-1], reverse=True)
    average = sum(r.get("rating", 0) for r in rows) / len(rows)
    with st.container(key="review_card_all"):
        st.markdown(f"### {average:.1f} / 5 ({len(rows)})")
        st.markdown("".join(review_ui.card(r) for r in rows), unsafe_allow_html=True)
