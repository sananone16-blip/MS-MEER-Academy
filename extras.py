import csv, io, random
import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import auth
from i18n import t, tr, COUNTRIES, PROVINCES






def profile_page(uid, student):
    st.header(":material/badge: " + t("profile_title"))
    st.caption(t("locked_fields"))
    c1, c2 = st.columns(2)
    c1.text_input(t("full_name"), student["full_name"], disabled=True)
    c2.text_input(t("adm_no"), student["admission_no"], disabled=True)
    with st.form("edit_profile"):
        phone = st.text_input(t("phone"), student.get("phone", ""))
        education = st.text_input(t("education"), student.get("education", ""))
        country = st.selectbox(t("country"), COUNTRIES,
                               index=COUNTRIES.index(student["country"]) if student.get("country") in COUNTRIES else 0)
        province = st.text_input(t("province"), student.get("province", ""))
        city = st.text_input(t("city"), student.get("city", ""))
        photo = st.file_uploader(t("photo_change"), type=["jpg", "jpeg", "png"])
        if st.form_submit_button(t("save"), type="primary"):
            update = {"phone": phone.strip(), "education": education.strip(), "country": country,
                      "province": province.strip(), "city": city.strip()}
            if photo:
                if photo.size > 5 * 1024 * 1024:
                    return st.error(t("photo_big"))
                update["photo"] = auth.photo_data(photo)
            auth.db().collection("students").document(uid).update(update)
            st.success(t("saved"))
            st.rerun()
    st.subheader("🔑 " + t("change_pw"))
    with st.form("change_pw"):
        current = st.text_input(t("current_pw"), type="password")
        new = st.text_input(t("new_pw"), type="password", help=t("password_help"))
        if st.form_submit_button(t("change_pw")):
            user, error = auth.api("signInWithPassword", email=student["email"], password=current,
                                   returnSecureToken=True)
            if error:
                return st.error(t("pw_wrong"))
            if not auth.strong(new):
                return st.error(t("weak_pw"))
            _, error = auth.api("update", idToken=user["idToken"], password=new, returnSecureToken=False)
            st.error(error) if error else st.success(t("pw_changed"))


def admin_page(certificate_image, certificate_pdf):
    st.header(":material/shield: " + t("admin_title"))
    rows, projects, people = [], {}, {}
    for doc in auth.db().collection("students").limit(5000).stream():
        s = doc.to_dict()
        people[f"{s.get('admission_no')} - {s.get('full_name')}"] = s
        if s.get("projects35"):
            projects[f"{s.get('admission_no')} - {s.get('full_name')}"] = s["projects35"]
        done = len(set(s.get("days35", [])))
        rows.append({"Admission No": s.get("admission_no"), "Name": s.get("full_name"),
                     "Father": s.get("father_name"), "Admission Date": s.get("admission_date"),
                     "Country": s.get("country"), "Province": s.get("province"), "City": s.get("city"),
                     "Phone": s.get("phone"), "Email": s.get("email"), "Lessons": done,
                     "Videos watched": ", ".join(str(n) for n in sorted(set(s.get("days35", [])))),
                     "Final exam": s.get("final", ""),
                     "Quizzes passed": sum(v >= 7 for v in (s.get("quiz35") or {}).values()),
                     "Projects": len(s.get("projects35") or {}),
                     "Certificate": (s.get("certificate35") or {}).get("number", "")})
    c1, c2 = st.columns(2)
    c1.metric(t("admin_total"), len(rows))
    c2.metric(t("cert"), sum(1 for r in rows if r["Certificate"]))
    word = st.text_input("🔎 " + t("admin_search")).strip().lower()
    shown = [r for r in rows if not word or word in " ".join(str(v) for v in r.values()).lower()]
    st.dataframe(shown, hide_index=True)
    if shown:
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=list(shown[0]))
        writer.writeheader()
        writer.writerows({k: csv_safe(v) for k, v in r.items()} for r in shown)
        st.download_button(t("admin_csv"), out.getvalue().encode("utf-8-sig"), "students.csv", "text/csv")

    admin_documents(people, certificate_image, certificate_pdf)

    st.subheader(tr("🛠️ Student projects", "طلبہ کے پراجیکٹ"))
    if not projects:
        st.info(tr("No projects submitted yet.", "ابھی کوئی پراجیکٹ جمع نہیں ہوا۔"))
        return
    who = st.selectbox(tr("Student", "طالب علم"), list(projects))
    for number, code in sorted(projects[who].items(), key=lambda item: int(item[0])):
        with st.expander(tr("Project", "پراجیکٹ") + f" {int(number) + 1}"):
            st.code(code, language="python")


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
                           key="admin_cert", icon=":material/download:")
    else:
        st.info(tr("No certificate issued yet. Below is a preview only.",
                   "ابھی سرٹیفکیٹ جاری نہیں ہوا۔ نیچے صرف نمونہ ہے۔"))
        sample = certificate_image({"name": s.get("full_name", ""), "number": "SAMPLE",
                                    "date": auth.today().strftime("%d-%m-%Y")}, s)
        stamp = Image.new("RGBA", sample.size)
        ImageDraw.Draw(stamp).text((1000, 707), "SAMPLE", anchor="mm", fill=(255, 255, 255, 80),
                                   font=ImageFont.load_default(size=420))
        st.image(Image.alpha_composite(sample.convert("RGBA"), stamp.rotate(25)), width="stretch")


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
    st.caption(t("review_private"))
    with st.form("review"):
        rating = st.radio(t("rating"), [1, 2, 3, 4, 5], index=old["rating"] - 1 if old.get("rating") else None,
                          format_func=lambda n: "★" * n, horizontal=True)
        comment = st.text_area(t("comment"), old.get("comment", ""), max_chars=1000)
        if st.form_submit_button(t("save"), type="primary", icon=":material/send:"):
            if not rating or not comment.strip():
                return st.error(tr("Choose a star rating and write your review.", "ستاروں کی ریٹنگ چنیں اور اپنی رائے لکھیں۔"))
            ref.set({"name": student.get("full_name", ""), "email": student.get("email", ""),
                     "admission_no": student.get("admission_no", ""), "rating": rating,
                     "comment": comment.strip(), "date": auth.today().strftime("%d-%m-%Y")})
            st.rerun()


def review_page(uid, student):
    """One review per student. Name, rating and comment are shown to all students."""
    st.header(":material/star: " + t("nav_review"))
    review_form(uid, student)
    rows = [d.to_dict() for d in auth.db().collection("reviews").stream()]
    if not rows:
        return
    st.metric(tr("Average rating", "اوسط ریٹنگ"), f"{sum(r['rating'] for r in rows) / len(rows):.1f} / 5 ({len(rows)})")
    # everyone sees name, stars and comment only; email and ID stay with the admin
    for r in rows:
        with st.container(border=True):
            st.text(f"{r.get('name', '')}  {'⭐' * r['rating']}")
            if r.get("comment"):
                st.text(r["comment"])
    if auth.is_admin(student):
        st.dataframe(rows, hide_index=True)
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=["admission_no", "name", "email", "rating", "comment", "date"])
        writer.writeheader()
        writer.writerows({k: csv_safe(v) for k, v in r.items()} for r in rows)
        st.download_button(tr("Reviews CSV", "آراء CSV"), out.getvalue().encode("utf-8-sig"), "reviews.csv", "text/csv")
