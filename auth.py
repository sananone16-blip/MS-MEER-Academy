import base64, datetime, hashlib, io, math, re, secrets, time
from pathlib import Path

import requests
import streamlit as st
from i18n import t, COUNTRIES, PROVINCES, language_switch, theme_css, channel_buttons
import firebase_admin
from firebase_admin import credentials, firestore
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

LOGO = Path(__file__).parent / "ms_meer_ai_academy_logo.png"


TOTAL = 13
QUIZ_COUNT = 12
PASS_MARK = 3          # out of 5 questions per module quiz
SESSION_DAYS = 30


def pretty_date(value, full=True):
    """'16-12-2026' -> '16 December 2026' (or '16 Dec 2026')."""
    try:
        return datetime.datetime.strptime(value, "%d-%m-%Y").strftime("%d %B %Y" if full else "%d %b %Y")
    except (ValueError, TypeError):
        return value or ""


def strong(password):
    return len(password) >= 8 and bool(re.search(r"[A-Za-z]", password)) and bool(re.search(r"\d", password))


def is_admin(student):
    admins = [str(e).strip().lower() for e in st.secrets.get("ADMIN_EMAILS", [])]
    return str(student.get("email", "")).lower() in admins


def today():
    """Pakistan time (UTC+5)."""
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5))).date()


@st.cache_resource
def db():
    if not firebase_admin._apps:
        cred = credentials.Certificate(dict(st.secrets["firebase_service_account"]))
        firebase_admin.initialize_app(cred)
    return firestore.client()


def api(action, **data):
    """Call Firebase Authentication. Returns (result, error_message)."""
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:{action}"
    try:
        r = requests.post(url, params={"key": st.secrets["FIREBASE_WEB_API_KEY"]},
                          json=data, timeout=20)
    except requests.RequestException:
        return None, t("err_net")
    if r.ok:
        return r.json(), None
    code = r.json().get("error", {}).get("message", "ERROR").split(" ")[0]
    if action == "sendOobCode" and data.get("requestType") == "PASSWORD_RESET" and code == "EMAIL_NOT_FOUND":
        return {}, None  # do not reveal which emails are registered
    known = ("EMAIL_EXISTS", "INVALID_LOGIN_CREDENTIALS", "EMAIL_NOT_FOUND", "INVALID_EMAIL",
             "TOO_MANY_ATTEMPTS_TRY_LATER", "USER_DISABLED")
    return None, t("err_" + code) if code in known else t("err_other", code=code)


def next_number(transaction, name, prefix):
    ref = db().collection("counters").document(name)
    snap = ref.get(transaction=transaction)
    value = (snap.to_dict() or {}).get("value", 0) + 1
    transaction.set(ref, {"value": value})
    return f"{prefix}-{today().year}-{value:04d}"


@firestore.transactional
def create_profile(transaction, uid, data):
    data["admission_no"] = next_number(transaction, "admissions", "MSM")
    transaction.set(db().collection("students").document(uid), data)
    return data["admission_no"]


@firestore.transactional
def create_certificate(transaction, uid, name):
    ref = db().collection("students").document(uid)
    student = ref.get(transaction=transaction).to_dict()
    if student.get("certificate"):
        return student["certificate"]
    number = next_number(transaction, "certificates", "MSM-CERT")
    cert = {"number": number, "name": name,
            "date": student.get("completed_on") or today().strftime("%d-%m-%Y")}
    transaction.set(db().collection("certificates").document(number),
                    {**cert, "uid": uid, "admission_no": student["admission_no"]})
    transaction.update(ref, {"certificate": cert})
    return cert


def splash():
    if st.session_state.get("splash_done"):
        return
    logo = base64.b64encode(LOGO.read_bytes()).decode()
    box = st.empty()
    box.markdown(f"""<style>
    .splash{{position:fixed;inset:0;z-index:999999;background:#0b1220;display:flex;
    flex-direction:column;align-items:center;justify-content:center;gap:24px}}
    .splash img{{width:min(60vw,260px)}}
    .ring{{width:42px;height:42px;border:4px solid #34445d;border-top-color:#f5c96a;
    border-radius:50%;animation:spin 1s linear infinite}}
    @keyframes spin{{to{{transform:rotate(360deg)}}}}
    </style><div class="splash"><img src="data:image/png;base64,{logo}" alt="MS Meer AI Academy">
    <div class="ring"></div></div>""", unsafe_allow_html=True)
    time.sleep(2.5)
    box.empty()
    st.session_state.splash_done = True


def photo_data(file):
    """Small thumbnail stored in Firestore (no paid Storage needed)."""
    if not file:
        return ""
    img = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    img.thumbnail((200, 200))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=80)
    return base64.b64encode(out.getvalue()).decode()


def qr_image(text, size):
    """QR code as a white-background PIL image (segno; OpenCV only as a local fallback)."""
    try:
        import segno
        rows = segno.make(text, error="m", micro=False).matrix
        n = len(rows)
        img = Image.new("L", (n + 2, n + 2), 255)
        for y, row in enumerate(rows):
            for x, bit in enumerate(row):
                if bit:
                    img.putpixel((x + 1, y + 1), 0)
    except ImportError:
        import cv2
        from PIL import Image as _I
        img = _I.fromarray(cv2.QRCodeEncoder.create().encode(text))
    return img.convert("RGB").resize((size, size), Image.NEAREST)


def verify_text(value, kind="verify"):
    """Link inside QR codes: kind 'verify' = student card, 'cert' = certificate."""
    url = str(st.secrets.get("APP_URL", "")).rstrip("/")
    return f"{url}/?{kind}={value}" if url else value


def draw_icon(d, kind, cx, cy):
    """Gold rounded badge (44 px) with a simple dark glyph."""
    gold, ink = "#d9b25a", "#2a1d05"
    d.rounded_rectangle((cx - 22, cy - 22, cx + 22, cy + 22), 12, fill=gold)
    if kind == "person":
        d.ellipse((cx - 6, cy - 14, cx + 6, cy - 2), fill=ink)
        d.pieslice((cx - 12, cy + 1, cx + 12, cy + 25), 180, 360, fill=ink)
    elif kind == "idcard":
        d.rounded_rectangle((cx - 14, cy - 10, cx + 14, cy + 10), 3, outline=ink, width=3)
        d.ellipse((cx - 9, cy - 5, cx - 3, cy + 1), fill=ink)
        d.line((cx + 1, cy - 3, cx + 9, cy - 3), fill=ink, width=3)
        d.line((cx + 1, cy + 3, cx + 9, cy + 3), fill=ink, width=3)
    elif kind == "pin":
        d.ellipse((cx - 9, cy - 14, cx + 9, cy + 4), fill=ink)
        d.polygon([(cx - 8, cy - 1), (cx + 8, cy - 1), (cx, cy + 14)], fill=ink)
        d.ellipse((cx - 3, cy - 8, cx + 3, cy - 2), fill=gold)
    elif kind == "globe":
        d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), outline=ink, width=3)
        d.ellipse((cx - 5, cy - 12, cx + 5, cy + 12), outline=ink, width=2)
        d.line((cx - 12, cy, cx + 12, cy), fill=ink, width=2)
    elif kind == "book":
        d.polygon([(cx - 14, cy - 9), (cx, cy - 5), (cx, cy + 11), (cx - 14, cy + 7)], fill=ink)
        d.polygon([(cx + 14, cy - 9), (cx, cy - 5), (cx, cy + 11), (cx + 14, cy + 7)], fill=ink)
        d.line((cx, cy - 5, cx, cy + 11), fill=gold, width=2)
    elif kind == "check":
        d.ellipse((cx - 13, cy - 13, cx + 13, cy + 13), outline=ink, width=3)
        d.line((cx - 6, cy, cx - 2, cy + 5, cx + 7, cy - 5), fill=ink, width=3)
    elif kind == "calendar":
        d.rounded_rectangle((cx - 13, cy - 10, cx + 13, cy + 13), 3, outline=ink, width=3)
        d.rectangle((cx - 13, cy - 10, cx + 13, cy - 3), fill=ink)
        d.line((cx - 6, cy - 14, cx - 6, cy - 8), fill=ink, width=3)
        d.line((cx + 6, cy - 14, cx + 6, cy - 8), fill=ink, width=3)
        d.rectangle((cx - 7, cy + 2, cx - 3, cy + 6), fill=ink)
        d.rectangle((cx + 2, cy + 2, cx + 6, cy + 6), fill=ink)
    elif kind == "chart":
        for i, h in enumerate((8, 15, 22)):
            d.rectangle((cx - 14 + i * 10, cy + 13 - h, cx - 8 + i * 10, cy + 13), fill=ink)
    elif kind == "award":
        d.polygon([(cx - 9, cy + 3), (cx - 13, cy + 16), (cx - 6, cy + 12), (cx, cy + 16), (cx + 2, cy + 3)], fill=ink)
        d.polygon([(cx + 9, cy + 3), (cx + 13, cy + 16), (cx + 6, cy + 12), (cx, cy + 16), (cx - 2, cy + 3)], fill=ink)
        d.ellipse((cx - 11, cy - 15, cx + 11, cy + 7), fill=ink)
        d.ellipse((cx - 6, cy - 10, cx + 6, cy + 2), fill=gold)


def card_png(student, completed=0, certified=False):
    """Luxury landscape student ID card (1600 x 1000)."""
    W, H = 1600, 1000
    gold, ivory, panel = "#d9b25a", "#eef2f8", "#0f1b33"
    fr = lambda size: ImageFont.truetype(str(LOGO.parent / "CrimsonText-Regular.ttf"), size)
    fb = lambda size: ImageFont.truetype(str(LOGO.parent / "CrimsonText-SemiBold.ttf"), size)
    glow = Image.radial_gradient("L").resize((W, H))
    img = Image.composite(Image.new("RGB", (W, H), "#02040a"), Image.new("RGB", (W, H), "#13264a"), glow)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((14, 14, W - 14, H - 14), 40, outline=gold, width=6)
    d.rounded_rectangle((32, 32, W - 32, H - 32), 30, outline="#7a5c20", width=2)

    def fit(value, font, limit, size):
        while size > 18 and d.textlength(value, font=font(size)) > limit:
            size -= 2
        return font(size)

    # header: logo, name, tagline, pill, batch seal
    logo = Image.open(LOGO).convert("RGB").resize((170, 170))
    lm = Image.new("L", (170, 170), 0)
    ImageDraw.Draw(lm).ellipse((1, 1, 169, 169), fill=255)
    img.paste(logo, (70, 62), lm)
    d.ellipse((68, 60, 242, 234), outline=gold, width=5)
    d.text((W // 2, 112), "MS MEER AI ACADEMY", font=fb(92), fill=gold, anchor="mm")
    d.line((380, 188, 500, 188), fill=gold, width=3)
    d.line((1100, 188, 1220, 188), fill=gold, width=3)
    d.text((W // 2, 188), "L E A R N   •   P R A C T I C E   •   G R O W", font=fr(30), fill=ivory, anchor="mm")
    d.rounded_rectangle((480, 232, 1120, 298), 33, outline=gold, width=4)
    d.text((W // 2, 265), "OFFICIAL  STUDENT  ID  CARD", font=fb(36), fill=gold, anchor="mm")
    year = str(student.get("admission_date", "") or "")[-4:] or str(today().year)
    cx, cy = 1440, 140
    d.ellipse((cx - 92, cy - 92, cx + 92, cy + 92), fill=gold)
    d.ellipse((cx - 78, cy - 78, cx + 78, cy + 78), outline="#5a4210", width=3)
    d.text((cx, cy - 38), "BATCH", font=fb(28), fill="#2a1d05", anchor="mm")
    d.text((cx, cy + 12), year, font=fb(62), fill="#2a1d05", anchor="mm")
    for dx in (-24, 0, 24):
        d.polygon([(cx + dx, cy + 46), (cx + dx + 7, cy + 56), (cx + dx, cy + 66), (cx + dx - 7, cy + 56)], fill="#2a1d05")

    # photo with verified strip
    box = (60, 340, 420, 770)
    pw, ph = box[2] - box[0], box[3] - box[1]
    if student.get("photo"):
        pic = Image.open(io.BytesIO(base64.b64decode(student["photo"]))).convert("RGB")
        pic = ImageOps.fit(pic, (pw, ph))
    else:
        pic = Image.new("RGB", (pw, ph), "#17305a")
        ImageDraw.Draw(pic).text((pw // 2, ph // 2), student["full_name"][:1].upper(),
                                 font=fb(190), fill=gold, anchor="mm")
    pm = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(pm).rounded_rectangle((0, 0, pw - 1, ph - 1), 40, fill=255)
    img.paste(pic, box[:2], pm)
    d.rounded_rectangle(box, 40, outline=gold, width=5)
    d.rounded_rectangle((60, 740, 420, 850), 26, fill="#02040a", outline=gold, width=4)
    d.text((240, 780), "VERIFIED STUDENT PORTAL", font=fb(27), fill=ivory, anchor="mm")
    d.text((240, 820), "MS MEER AI ACADEMY", font=fb(25), fill=gold, anchor="mm")

    # information panel
    d.rounded_rectangle((460, 340, 1130, 850), 30, fill=panel, outline=gold, width=4)
    location = ", ".join(x for x in (student.get("province"), student.get("country")) if x)
    rows = [("person", "STUDENT NAME", student["full_name"], ivory),
            ("idcard", "ADMISSION NO", student["admission_no"], ivory),
            ("person", "FATHER NAME", student["father_name"], ivory),
            ("pin", "CITY", student.get("city", ""), ivory),
            ("globe", "PROVINCE / COUNTRY", location, ivory),
            ("book", "COURSE", "AI Using Python", ivory),
            ("check", "STATUS", "Active Student", "#4ade80")]
    y = 362
    for i, (icon, label, value, color) in enumerate(rows):
        yc = y + 33
        draw_icon(d, icon, 508, yc)
        d.text((546, yc), label, font=fr(22), fill=gold, anchor="lm")
        d.text((812, yc), value, font=fit(value, fb, 295, 36), fill=color, anchor="lm")
        if i < len(rows) - 1:
            d.line((488, y + 67, 1100, y + 67), fill="#243556", width=2)
        y += 70

    # QR code
    d.rounded_rectangle((1170, 340, 1540, 650), 30, fill="white", outline=gold, width=5)
    img.paste(qr_image(verify_text(student["admission_no"]), 290), (1210, 350))
    d.rounded_rectangle((1170, 672, 1540, 736), 32, fill=gold)
    d.text((1355, 704), "SCAN TO VERIFY", font=fb(32), fill="#2a1d05", anchor="mm")
    d.text((1355, 780), "Powered by", font=fr(24), fill=ivory, anchor="mm")
    d.text((1355, 818), "MS Meer AI Academy", font=fb(32), fill=gold, anchor="mm")

    # bottom stats bar
    d.rounded_rectangle((48, 884, W - 48, 966), 28, fill="#060b16", outline="#7a5c20", width=3)
    stats = [("calendar", "ISSUED DATE", pretty_date(student.get("admission_date", ""), False) or "—"),
             ("chart", "COURSE PROGRESS", f"{round(completed / TOTAL * 100)}%"),
             ("book", "LESSONS COMPLETED", f"{completed} / {TOTAL}"),
             ("award", "CERTIFICATE STATUS", "Issued" if certified else "Locked")]
    for i, (icon, label, value) in enumerate(stats):
        x = 90 + i * 380
        draw_icon(d, icon, x + 24, 925)
        d.text((x + 66, 908), label, font=fr(22), fill=gold, anchor="lm")
        d.text((x + 66, 945), value, font=fb(38), fill="#4ade80" if value == "Issued" else ivory, anchor="lm")
        if i:
            d.line((x - 32, 900, x - 32, 950), fill="#7a5c20", width=2)
    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()


def show_card(student, key):
    png = card_png(student, len(set(student.get("completed13", []))), bool(student.get("certificate")))
    st.image(png, width=760)
    st.download_button(t("card_dl"), png, file_name=f"{student['admission_no']}-card.png",
                       mime="image/png", key=key)


def signup_form():
    st.subheader(t("create_title"))
    data = {
        "full_name": st.text_input(t("full_name"), help=t("name_help")).strip(),
        "father_name": st.text_input(t("father_name")).strip(),
        "gender": st.selectbox(t("gender"), ["Male", "Female"], format_func=lambda v: t(v.lower())),
        "education": st.text_input(t("education")).strip(),
        "phone": st.text_input(t("phone")).strip(),
    }
    data["country"] = st.selectbox(t("country"), COUNTRIES)
    if data["country"] in PROVINCES:
        data["province"] = st.selectbox(t("province"), PROVINCES[data["country"]],
                                        key=f"prov_{data['country']}")
    else:
        data["province"] = st.text_input(t("province"), key="prov_other").strip()
    data["city"] = st.text_input(t("city")).strip()
    data["device"] = st.selectbox(t("device"), ["Mobile", "Laptop", "Computer", "Tablet"])
    data["heard_from"] = st.text_input(t("heard")).strip()
    data["email"] = st.text_input(t("email"), key="su_email").strip().lower()
    password = st.text_input(t("password"), type="password", help=t("password_help"), key="su_pw")
    photo = st.file_uploader(t("photo"), type=["jpg", "jpeg", "png"])
    submit = st.button(t("create_btn"), type="primary", use_container_width=True)
    st.caption(t("verify_note"))
    if not submit:
        return
    if not all(str(v).strip() for k, v in data.items() if k != "heard_from"):
        return st.error(t("fill_all"))
    if not strong(password):
        return st.error(t("weak_pw"))
    if not photo:
        return st.error(t("photo_req"))
    if photo.size > 5 * 1024 * 1024:
        return st.error(t("photo_big"))
    try:
        data["photo"] = photo_data(photo)
    except Exception:
        return st.error(t("bad_photo"))
    user, error = api("signUp", email=data["email"], password=password, returnSecureToken=True)
    if error:
        return st.error(error)
    try:
        data.update(completed13=[], admission_date=today().strftime("%d-%m-%Y"),
                    created_at=firestore.SERVER_TIMESTAMP)
        number = create_profile(db().transaction(), user["localId"], data)
    except Exception:
        api("delete", idToken=user["idToken"])
        return st.error(t("save_fail"))
    _, error = api("sendOobCode", requestType="VERIFY_EMAIL", idToken=user["idToken"])
    st.success(f"{t('created')} **{number}**")
    st.warning(t("verify_fail")) if error else st.info(t("verify_sent"))
    card = {**data, "admission_no": number}
    card.pop("created_at", None)
    st.subheader(t("card"))
    show_card(card, "card_signup")


def login_form():
    with st.form("login"):
        email = st.text_input(t("email")).strip().lower()
        password = st.text_input(t("login_pw"), type="password")
        submit = st.form_submit_button(t("login_btn"), type="primary", use_container_width=True)
    if submit:
        user, error = api("signInWithPassword", email=email, password=password,
                          returnSecureToken=True)
        if error:
            return st.error(error)
        info, error = api("lookup", idToken=user["idToken"])
        if error:
            return st.error(error)
        if not info["users"][0].get("emailVerified"):
            st.session_state.pending = user["idToken"]
        elif not db().collection("students").document(user["localId"]).get().exists:
            return st.error(t("no_record"))
        else:
            st.session_state.pop("pending", None)
            st.session_state.uid = user["localId"]
            st.session_state.pop("no_restore", None)
            start_session(user["localId"])
            st.rerun()
    if st.session_state.get("pending"):
        st.warning(t("verify_first"))
        if st.button(t("resend")):
            _, error = api("sendOobCode", requestType="VERIFY_EMAIL",
                           idToken=st.session_state.pending)
            st.error(error) if error else st.success(t("resent"))


def forgot_form():
    with st.form("forgot"):
        email = st.text_input(t("reg_email")).strip().lower()
        submit = st.form_submit_button(t("send_reset"), use_container_width=True)
    if submit:
        _, error = api("sendOobCode", requestType="PASSWORD_RESET", email=email)
        if error:
            st.error(error)
        else:
            st.success(t("reset_ok"))


def require_login():
    """Theme, splash, then login/signup. Returns (uid, student) once signed in."""
    theme_css()
    splash()
    cookie_sync()
    uid = st.session_state.get("uid") or restore_session()
    if uid:
        record = db().collection("students").document(uid).get()
        if record.exists:
            st.session_state.uid = uid
            return uid, record.to_dict()
        st.session_state.pop("uid", None)
    _, middle, _ = st.columns([1, 2, 1])
    with middle:
        language_switch()
        st.image(str(LOGO), width=140)
        st.title("MS Meer AI Academy")
        login, signup, forgot = st.tabs([t("login"), t("signup"), t("forgot")])
        with login:
            login_form()
        with signup:
            signup_form()
        with forgot:
            forgot_form()
        channel_buttons()
    st.stop()


def verify_certificate(number):
    theme_css()
    language_switch()
    st.image(str(LOGO), width=120)
    st.title(t("verify_title"))
    snap = db().collection("certificates").document(number[:40]).get()
    if not snap.exists:
        return st.error(t("verify_none"))
    c = snap.to_dict()
    st.success(t("cert_valid"))
    st.write(f"**{t('full_name')}:** {c['name']}")
    st.write(f"**Certificate No:** {c['number']}")
    st.write(f"**{t('completion_date')}:** {pretty_date(c['date'])}")
    st.write(f"**{t('adm_no')}:** {c.get('admission_no', '')}")


def verify_page(admission_no):
    """Public page opened by the card's QR code. Shows no private contact details."""
    from google.cloud.firestore_v1.base_query import FieldFilter
    theme_css()
    language_switch()
    st.image(str(LOGO), width=120)
    st.title(t("verify_title"))
    query = db().collection("students").where(filter=FieldFilter("admission_no", "==", admission_no[:30])).limit(1)
    docs = list(query.stream())
    if not docs:
        return st.error(t("verify_none"))
    s = docs[0].to_dict()
    st.success(t("verify_ok"))
    st.write(f"**{t('full_name')}:** {s['full_name']}")
    st.write(f"**{t('adm_no')}:** {s['admission_no']}")
    st.write(f"**{t('adm_date')}:** {pretty_date(s.get('admission_date', ''))}")
    st.write(f"**{t('cert_status')}:** {(s.get('certificate') or {}).get('number', 'Locked')}")


def quizzes_passed(student):
    return sum(1 for k, v in (student.get("quiz") or {}).items() if int(k) <= QUIZ_COUNT and v >= PASS_MARK)


def requirements_met(student):
    return len(set(student.get("completed13", []))) >= TOTAL and quizzes_passed(student) >= QUIZ_COUNT


def check_completion(uid):
    """The day the last requirement (13 lessons + 12 quizzes) is met becomes the completion date."""
    ref = db().collection("students").document(uid)
    s = ref.get().to_dict() or {}
    if requirements_met(s) and not s.get("completed_on") and not s.get("certificate"):
        ref.update({"completed_on": today().strftime("%d-%m-%Y")})


def save_progress(uid, completed):
    db().collection("students").document(uid).update({"completed13": completed})
    check_completion(uid)


def save_quiz(uid, module_number, score):
    db().collection("students").document(uid).update({f"quiz.{module_number}": score})
    check_completion(uid)


def save_note(uid, lesson, text):
    db().collection("students").document(uid).update({f"notes13.{lesson}": text})


def save_exercise(uid, lesson):
    db().collection("students").document(uid).update({"exercises13": firestore.ArrayUnion([lesson])})


# ---- stay logged in after refresh (random token in a cookie; only its hash is stored) ----
_COOKIE_JS = """
export default function ({ data }) {
  const secure = location.protocol === "https:" ? "; Secure" : "";
  if (data.op === "set")
    document.cookie = `msm_session=${data.token}; max-age=${data.days * 86400}; path=/; SameSite=Lax${secure}`;
  else document.cookie = "msm_session=; max-age=0; path=/";
}
"""
_cookie_component = None


def cookie_sync():
    """Writes or clears the session cookie once, after login or logout."""
    global _cookie_component
    op = st.session_state.pop("cookie_op", None)
    if not op:
        return
    if _cookie_component is None:
        _cookie_component = st.components.v2.component("msm_cookie", html="<span></span>", js=_COOKIE_JS)
    _cookie_component(data={"op": op[0], "token": op[1], "days": SESSION_DAYS}, key=f"cookie_{op[0]}_{time.time_ns()}")


def start_session(uid):
    token = secrets.token_urlsafe(32)
    expires = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=SESSION_DAYS)
    db().collection("sessions").document(hashlib.sha256(token.encode()).hexdigest()).set(
        {"uid": uid, "expires": expires})
    st.session_state.cookie_op = ("set", token)


def restore_session():
    token = st.context.cookies.get("msm_session")
    if not token or st.session_state.get("no_restore"):
        return None
    snap = db().collection("sessions").document(hashlib.sha256(token.encode()).hexdigest()).get()
    data = snap.to_dict() if snap.exists else None
    if not data or data["expires"] < datetime.datetime.now(datetime.timezone.utc):
        return None
    return data["uid"]


def end_session():
    token = st.context.cookies.get("msm_session")
    if token:
        db().collection("sessions").document(hashlib.sha256(token.encode()).hexdigest()).delete()
    st.session_state.clear()
    st.session_state.splash_done = True
    st.session_state.no_restore = True
    st.session_state.cookie_op = ("clear", "")


_VIDEO_JS = """
export default function ({ parentElement, data, setTriggerValue }) {
  const box = parentElement.querySelector("#yt");
  const bar = parentElement.querySelector("#bar");
  const label = parentElement.querySelector("#pct");
  const watched = new Set();
  let last = -1, player = null, sent = false;

  function ready(cb) {
    if (window.YT && window.YT.Player) return cb();
    (window.__ytq = window.__ytq || []).push(cb);
    if (!window.__ytLoading) {
      window.__ytLoading = true;
      const s = document.createElement("script");
      s.src = "https://www.youtube.com/iframe_api";
      document.head.appendChild(s);
      window.onYouTubeIframeAPIReady = () => window.__ytq.splice(0).forEach((f) => f());
    }
  }
  ready(() => {
    player = new YT.Player(box, { videoId: data.id,
      playerVars: { rel: 0, modestbranding: 1, playsinline: 1 } });
  });

  const timer = setInterval(() => {
    if (!player || !player.getPlayerState) return;
    const dur = player.getDuration();
    if (!dur) return;
    if (player.getPlayerState() === 1) {
      const now = Math.floor(player.getCurrentTime());
      // a second counts only when playback moved forward normally (no skipping)
      if (last >= 0 && now - last >= 0 && now - last <= 2) {
        for (let s = last; s <= now; s++) watched.add(s);
      } else if (last < 0) watched.add(now);
      last = now;
    } else { last = -1; }
    const pct = Math.min(100, Math.round((watched.size / dur) * 100));
    bar.style.width = pct + "%";
    label.textContent = pct + "%";
    const state = player.getPlayerState();
    if (!sent && pct >= 95 && (state === 0 || dur - player.getCurrentTime() < 3)) {
      sent = true;
      setTriggerValue("completed", data.id);
    }
  }, 500);
  return () => clearInterval(timer);
}
"""

_VIDEO_HTML = """<div class="wrap"><div class="frame"><div id="yt"></div></div>
<div class="track"><div id="bar"></div></div><div id="pct">0%</div></div>"""

_VIDEO_CSS = """
.wrap {max-width:900px;}
.frame {position:relative; padding-top:56.25%; border:2px solid #c9972f; border-radius:14px; overflow:hidden; background:#000;}
.frame iframe, .frame #yt {position:absolute; inset:0; width:100%; height:100%;}
.track {height:8px; background:#1b2a47; border-radius:6px; margin-top:12px; overflow:hidden;}
#bar {height:100%; width:0; background:linear-gradient(90deg,#b8862b,#f7e3a1); transition:width .4s;}
#pct {color:#d9b25a; font-size:13px; margin-top:4px;}
"""

_video_component = None


def video_player(video_id, key):
    """YouTube player that reports back only after the full video was watched."""
    global _video_component
    if _video_component is None:
        _video_component = st.components.v2.component(
            "msm_video", html=_VIDEO_HTML, css=_VIDEO_CSS, js=_VIDEO_JS)
    return _video_component(data={"id": video_id}, key=key, on_completed_change=lambda: None)


def certificate_png(cert, admission_no, admission_date):
    W, H = 2000, 1414
    fonts = LOGO.parent
    regular, bold = "CrimsonText-Regular.ttf", "CrimsonText-SemiBold.ttf"
    script = "texgyrechorus-mediumitalic.otf"

    def font(name, size):
        return ImageFont.truetype(str(fonts / name), size)

    # Gold foil gradient and a deep navy background with a soft centre glow
    stops = ["#8a6420", "#f7e3a1", "#c99a3b", "#fff1bd", "#a87b28"]
    strip = Image.new("RGB", (len(stops), 1))
    for i, color in enumerate(stops):
        strip.putpixel((i, 0), ImageColor.getrgb(color))
    gold = strip.resize((W, H), Image.BILINEAR)
    glow = Image.radial_gradient("L").resize((W, H))
    img = Image.composite(Image.new("RGB", (W, H), "#050b18"),
                          Image.new("RGB", (W, H), "#142a4d"), glow)
    mask = Image.new("L", (W, H), 0)   # everything drawn here becomes gold
    m = ImageDraw.Draw(mask)

    m.rectangle((40, 40, W - 40, H - 40), outline=255, width=12)
    m.rectangle((68, 68, W - 68, H - 68), outline=255, width=3)
    for x, sx in ((68, 1), (W - 68, -1)):
        for y, sy in ((68, 1), (H - 68, -1)):
            for gap in (26, 44):
                m.line([(x + sx * gap, y + sy * 190), (x + sx * gap, y + sy * gap),
                        (x + sx * 190, y + sy * gap)], fill=255, width=4)
            cx, cy = x + sx * 80, y + sy * 80
            m.polygon([(cx, cy - 18), (cx + 18, cy), (cx, cy + 18), (cx - 18, cy)], fill=255)

    def text(x, y, value, name, size, limit=1600):
        while size > 20 and m.textlength(value, font=font(name, size)) > limit:
            size -= 4
        m.text((x, y), value, font=font(name, size), fill=255, anchor="mm")

    batch_year = str(admission_date or "")[-4:] or str(today().year)
    for r in (104, 92):                      # batch seal, top left
        m.ellipse((470 - r, 230 - r, 470 + r, 230 + r), outline=255, width=4 if r == 104 else 2)
    text(470, 190, "BATCH", bold, 34)
    text(470, 250, batch_year, bold, 70)
    m.rounded_rectangle((1410, 110, 1650, 350), 24, outline=255, width=5)   # QR frame, top right
    text(1530, 368, "SCAN TO VERIFY", regular, 26)
    text(1000, 420, "MS MEER AI ACADEMY", bold, 80)
    text(1000, 520, "Certificate of Completion", script, 92)
    text(1000, 745, cert["name"], script, 150)
    m.line((520, 840, 1480, 840), fill=255, width=3)

    # Seal with rays
    cx, cy = 1000, 1138
    for i in range(48):
        a = math.tau * i / 48
        m.line((cx + 88 * math.cos(a), cy + 88 * math.sin(a),
                cx + 112 * math.cos(a), cy + 112 * math.sin(a)), fill=255, width=7)
    m.ellipse((cx - 82, cy - 82, cx + 82, cy + 82), outline=255, width=8)
    text(cx, cy - 14, str(TOTAL), bold, 66)
    text(cx, cy + 36, "TOPICS", bold, 28)

    for x, label in ((460, "Director"), (1540, "Instructor")):
        m.line((x - 210, 1180, x + 210, 1180), fill=255, width=3)
        text(x, 1215, label, regular, 36)
        sign = Image.open(LOGO.parent / f"signature_{label.lower()}.png")
        sign.thumbnail((320, 150), Image.LANCZOS)
        mask.paste(255, (x - sign.width // 2, 1172 - sign.height), sign)
    img.paste(gold, (0, 0), mask)

    d = ImageDraw.Draw(img)
    for value, y, size in (("This certificate is proudly presented to", 625, 40),
                           (f"for successfully completing all {TOTAL} lessons of", 895, 40),
                           ("AI Using Python", 955, 52),
                           (f"Certificate No: {cert['number']}     Completion Date: {pretty_date(cert['date'])}", 1284, 30),
                           (f"Admission No: {admission_no}     Admission Date: "
                            f"{pretty_date(admission_date)}     Batch: {str(admission_date)[-4:]}", 1322, 30)):
        d.text((1000, y), value, font=font(regular, size), fill="#e9edf5", anchor="mm")

    d.rounded_rectangle((1414, 114, 1646, 346), 20, fill="white")
    img.paste(qr_image(verify_text(cert["number"], "cert"), 200), (1430, 130))
    logo = Image.open(LOGO).convert("RGB").resize((240, 240))
    round_mask = Image.new("L", (240, 240), 0)
    ImageDraw.Draw(round_mask).ellipse((2, 2, 238, 238), fill=255)
    img.paste(logo, (880, 110), round_mask)
    d.ellipse((878, 108, 1122, 352), outline="#d9b25a", width=5)

    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()


def certificate_section(uid, student, total=TOTAL):
    st.subheader(t("cert"))
    cert = student.get("certificate")
    done = len(set(student.get("completed13", [])))
    left_quiz = QUIZ_COUNT - quizzes_passed(student)
    if not cert and (done < total or left_quiz > 0):
        return st.info(t("cert_left2", lessons=total - done, quizzes=left_quiz))
    if not cert:  # course finished: issue the certificate automatically
        cert = create_certificate(db().transaction(), uid, student["full_name"])
        student["certificate"] = cert
    # Certificate download sirf rating aur review ke baad
    review = db().collection("reviews").document(uid).get().to_dict() or {}
    if not review.get("rating") or not str(review.get("comment", "")).strip():
        import extras
        st.warning(t("err_review_first"))
        if extras.review_form(uid, student):
            st.rerun()
        return
    st.success(f"{t('cert_ok')}: {cert['number']}  •  {t('completion_date')}: {pretty_date(cert['date'])}")
    png = certificate_png(cert, student["admission_no"], student.get("admission_date", ""))
    st.image(png, width=760)
    pdf = io.BytesIO()
    Image.open(io.BytesIO(png)).convert("RGB").save(pdf, "PDF", resolution=200)
    c1, c2 = st.columns(2)
    c1.download_button(t("cert_dl"), png, file_name=f"{cert['number']}.png", mime="image/png")
    c2.download_button(t("cert_pdf"), pdf.getvalue(), file_name=f"{cert['number']}.pdf", mime="application/pdf")
