import csv, io, random
import streamlit as st
import auth
from i18n import t, COUNTRIES, PROVINCES
from quiz_data import QUIZ, EXTRA_TASKS


def exercise_tasks(title, module_index):
    first = f"Run the example for '{title}' and write what every line does in your notes."
    return [first] + [x.format(t=title) for x in EXTRA_TASKS[module_index]]


def quiz_page(uid, student, module_names):
    st.header(":material/edit_note: " + t("quiz_title"))
    scores = student.get("quiz") or {}
    quiz_total = len(module_names)
    passed = sum(1 for k, v in scores.items() if int(k) <= quiz_total and v >= auth.PASS_MARK)
    st.progress(passed / quiz_total)
    st.caption(t("quizzes_passed", a=passed, b=quiz_total) + "  •  " + t("quiz_pass_mark", p=auth.PASS_MARK, n=5))
    idx = st.selectbox(t("quiz_pick"), range(quiz_total), format_func=lambda i: module_names[i] + (
        f"   ✅ {scores[str(i + 1)]}/5" if scores.get(str(i + 1), 0) >= auth.PASS_MARK else ""))
    seed_key = f"quiz_seed_{idx}"
    seed = st.session_state.setdefault(seed_key, random.randrange(10**6))
    rng = random.Random(seed)
    questions = QUIZ[idx][:]
    rng.shuffle(questions)
    shuffled = []
    for q, *opts in questions:
        options = opts[:]
        rng.shuffle(options)
        shuffled.append((q, opts[0], options))
    with st.form(f"quiz_{idx}_{seed}"):
        answers = [st.radio(f"{i}. {q}", options, index=None, key=f"a_{idx}_{seed}_{i}")
                   for i, (q, _, options) in enumerate(shuffled, 1)]
        submit = st.form_submit_button(t("quiz_submit"), type="primary")
    if not submit:
        return
    if None in answers:
        return st.warning(t("quiz_all"))
    score = sum(a == right for a, (_, right, _) in zip(answers, shuffled))
    for i, (a, (q, right, _)) in enumerate(zip(answers, shuffled), 1):
        st.write(("✅ " if a == right else "❌ ") + f"{i}. {q}")
    best = max(score, int(scores.get(str(idx + 1), 0)))
    auth.save_quiz(uid, idx + 1, best)
    if score >= auth.PASS_MARK:
        st.success(t("quiz_pass", s=score, n=5))
    else:
        st.error(t("quiz_fail", s=score, n=5))
    st.button(t("quiz_new"), on_click=st.session_state.pop, args=(seed_key, None))


def profile_page(uid, student):
    st.header(":material/person: " + t("profile_title"))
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
    st.subheader(":material/key: " + t("change_pw"))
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


def admin_page():
    st.header(":material/admin_panel_settings: " + t("admin_title"))
    rows = []
    for doc in auth.db().collection("students").limit(5000).stream():
        s = doc.to_dict()
        done = len(set(s.get("completed13", [])))
        rows.append({"Admission No": s.get("admission_no"), "Name": s.get("full_name"),
                     "Father": s.get("father_name"), "Admission Date": s.get("admission_date"),
                     "Country": s.get("country"), "Province": s.get("province"), "City": s.get("city"),
                     "Phone": s.get("phone"), "Email": s.get("email"), "Lessons": done,
                     "Videos watched": ", ".join(str(n) for n in sorted(set(s.get("completed13", [])))),
                     "Quizzes passed": sum(1 for v in (s.get("quiz") or {}).values() if v >= auth.PASS_MARK),
                     "Certificate": (s.get("certificate") or {}).get("number", "")})
    c1, c2 = st.columns(2)
    c1.metric(t("admin_total"), len(rows))
    c2.metric(t("cert"), sum(1 for r in rows if r["Certificate"]))
    word = st.text_input(":material/search: " + t("admin_search")).strip().lower()
    shown = [r for r in rows if not word or word in " ".join(str(v) for v in r.values()).lower()]
    st.dataframe(shown, use_container_width=True, hide_index=True)
    if shown:
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=list(shown[0]))
        writer.writeheader()
        writer.writerows(shown)
        st.download_button(t("admin_csv"), out.getvalue().encode("utf-8-sig"), "students.csv", "text/csv")


def csv_safe(value):
    """Stop spreadsheet apps from running user text as a formula."""
    text = str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


def review_form(uid, student):
    """Rating and written review are both required. Returns True once saved."""
    ref = auth.db().collection("reviews").document(uid)
    old = ref.get().to_dict() or {}
    with st.form("review"):
        rating = st.radio(t("rating"), [1, 2, 3, 4, 5], index=old["rating"] - 1 if old.get("rating") else None,
                          format_func=lambda n: "⭐" * n, horizontal=True)
        comment = st.text_area(t("comment"), old.get("comment", ""), max_chars=1000)
        if not st.form_submit_button(t("save"), type="primary"):
            return False
    if not rating or not comment.strip():
        st.error(t("err_review_need"))
        return False
    ref.set({"name": student.get("full_name", ""), "email": student.get("email", ""),
             "admission_no": student.get("admission_no", ""), "rating": rating,
             "comment": comment.strip(), "date": auth.today().strftime("%d-%m-%Y")})
    return True


def review_page(uid, student):
    """One review per student. Name, rating and comment are shown to all students."""
    st.header(t("nav_review"))
    ref = auth.db().collection("reviews").document(uid)
    old = ref.get().to_dict() or {}
    st.caption(t("review_private"))
    if review_form(uid, student):
        st.success(t("saved"))
    rows = [d.to_dict() for d in auth.db().collection("reviews").stream()]
    if not rows:
        return
    st.metric(t("err_avg"), f"{sum(r['rating'] for r in rows) / len(rows):.1f} / 5 ({len(rows)})")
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
        st.download_button("Reviews CSV", out.getvalue().encode("utf-8-sig"), "reviews.csv", "text/csv")
