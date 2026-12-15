import base64, datetime, io, math, re, time
from pathlib import Path

import requests
import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore
from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps

LOGO = Path(__file__).parent / "assets" / "ms_meer_ai_academy_logo.png"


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
        return None, "Internet connection check karein aur dobara try karein."
    if r.ok:
        return r.json(), None
    code = r.json().get("error", {}).get("message", "ERROR").split(" ")[0]
    messages = {
        "EMAIL_EXISTS": "Is email se account pehle se bana hua hai. Login karein.",
        "INVALID_LOGIN_CREDENTIALS": "Email ya password ghalat hai.",
        "EMAIL_NOT_FOUND": "Is email ka account nahi mila.",
        "INVALID_EMAIL": "Email address sahi nahi hai.",
        "TOO_MANY_ATTEMPTS_TRY_LATER": "Bohat zyada koshishen. Kuch dair baad try karein.",
    }
    return None, messages.get(code, f"Firebase error: {code}")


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
    cert = {"number": number, "name": name, "date": today().strftime("%d-%m-%Y")}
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


def signup_form():
    st.subheader("Create your account")
    with st.form("signup"):
        data = {
            "full_name": st.text_input("Full name"),
            "father_name": st.text_input("Father's name"),
            "gender": st.selectbox("Gender", ["Male", "Female"], index=None),
            "education": st.text_input("Education level"),
            "phone": st.text_input("WhatsApp / phone"),
            "city": st.text_input("City"),
            "device": st.selectbox("Device", ["Mobile", "Laptop", "Computer", "Tablet"]),
            "heard_from": st.text_input("How did you hear about us? (optional)"),
            "email": st.text_input("Email address").strip().lower(),
        }
        password = st.text_input("Create a strong password", type="password",
                                 help="Kam az kam 8 characters, letters aur numbers")
        photo = st.file_uploader("Profile picture (optional)", type=["jpg", "jpeg", "png"])
        submit = st.form_submit_button("Create student account", type="primary",
                                       use_container_width=True)
    st.caption("A verification email will be sent after registration.")
    if not submit:
        return
    if not all(str(v or "").strip() for k, v in data.items() if k != "heard_from"):
        return st.error("Tamam zaroori fields fill karein.")
    if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return st.error("Password mein 8+ characters, letters aur numbers hon.")
    try:
        data["photo"] = photo_data(photo)
    except Exception:
        return st.error("Profile picture read nahi hui. Doosri picture chunein.")
    user, error = api("signUp", email=data["email"], password=password, returnSecureToken=True)
    if error:
        return st.error(error)
    try:
        data.update(completed=[], admission_date=today().strftime("%d-%m-%Y"), created_at=firestore.SERVER_TIMESTAMP)
        number = create_profile(db().transaction(), user["localId"], data)
    except Exception:
        api("delete", idToken=user["idToken"])
        return st.error("Data save nahi hua. Dobara try karein.")
    _, error = api("sendOobCode", requestType="VERIFY_EMAIL", idToken=user["idToken"])
    st.success(f"Account ban gaya! Aap ka Admission Number: **{number}**")
    if error:
        st.warning("Verification email nahi gayi. Login karke dobara bhejein.")
    else:
        st.info("Email (ya spam folder) mein link se verify karein, phir login karein.")


def login_form():
    with st.form("login"):
        email = st.text_input("Email address").strip().lower()
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login", type="primary", use_container_width=True)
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
            return st.error("Student record nahi mila. Academy se rabta karein.")
        else:
            st.session_state.pop("pending", None)
            st.session_state.uid = user["localId"]
            st.rerun()
    if st.session_state.get("pending"):
        st.warning("Pehle apni email verify karein.")
        if st.button("Verification email dobara bhejein"):
            _, error = api("sendOobCode", requestType="VERIFY_EMAIL",
                           idToken=st.session_state.pending)
            st.error(error) if error else st.success("Email bhej di gayi.")


def forgot_form():
    with st.form("forgot"):
        email = st.text_input("Registered email").strip().lower()
        submit = st.form_submit_button("Send reset link", use_container_width=True)
    if submit:
        _, error = api("sendOobCode", requestType="PASSWORD_RESET", email=email)
        if error and "account nahi" not in error:
            st.error(error)
        else:
            st.success("Agar account mojood hai to reset link email par bhej diya gaya hai.")


def require_login():
    """Show splash, then login/signup. Returns (uid, student) once signed in."""
    splash()
    uid = st.session_state.get("uid")
    if uid:
        return uid, db().collection("students").document(uid).get().to_dict()
    _, middle, _ = st.columns([1, 2, 1])
    with middle:
        st.image(str(LOGO), width=140)
        st.title("MS Meer AI Academy")
        login, signup, forgot = st.tabs(["Login", "Sign up", "Forgot password"])
        with login:
            login_form()
        with signup:
            signup_form()
        with forgot:
            forgot_form()
    st.stop()


def save_progress(uid, completed):
    db().collection("students").document(uid).update({"completed": completed})


def certificate_png(cert, admission_no, admission_date):
    W, H = 2000, 1414
    fonts = LOGO.parent / "fonts"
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
    text(cx, cy - 14, "192", bold, 66)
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
                           ("for successfully completing all 192 topics of", 895, 40),
                           ("AI Using Python", 955, 52),
                           (f"Certificate No: {cert['number']}     Issue Date: {cert['date']}", 1284, 30),
                           (f"Admission No: {admission_no}     Admission Date: "
                            f"{admission_date}", 1322, 30)):
        d.text((1000, y), value, font=font(regular, size), fill="#e9edf5", anchor="mm")

    logo = Image.open(LOGO).convert("RGB").resize((240, 240))
    round_mask = Image.new("L", (240, 240), 0)
    ImageDraw.Draw(round_mask).ellipse((2, 2, 238, 238), fill=255)
    img.paste(logo, (880, 110), round_mask)
    d.ellipse((878, 108, 1122, 352), outline="#d9b25a", width=5)

    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()


def certificate_section(uid, student, total):
    st.subheader("🎓 Certificate")
    cert = student.get("certificate")
    done = len(set(student.get("completed", [])))
    if not cert:
        if done < total:
            return st.info(f"Certificate ke liye baqi {total - done} lessons complete karein.")
        name = st.text_input("Certificate par naam (English mein)", student["full_name"])
        if st.button("Register certificate", type="primary") and name.strip():
            create_certificate(db().transaction(), uid, name.strip())
            st.rerun()
        return
    st.success(f"Certificate registered: {cert['number']}")
    st.download_button("Download certificate", certificate_png(cert, student["admission_no"],
                       student.get("admission_date", "")),
                       file_name=f"{cert['number']}.png", mime="image/png")
