"""Security helpers: secrets check, input validation and login rate limit."""
import datetime
import hashlib
import re

import streamlit as st
from firebase_admin import firestore

from i18n import tr

MAX_FAILS = 5        # wrong passwords allowed
BLOCK_MINUTES = 10   # block time after that


# ---------------------------------------------------------------- secrets
def secret(name, default=None):
    """Read one value from Streamlit Secrets (never from code)."""
    try:
        return st.secrets[name]
    except Exception:
        return default


def require_secrets(names):
    """Stop the app with a clear message if a required secret is missing (values are never shown)."""
    missing = [n for n in names if not secret(n)]
    if missing:
        st.error(tr("Setup incomplete. Missing Streamlit Secrets: ", "سیٹ اپ مکمل نہیں۔ Streamlit Secrets میں یہ موجود نہیں: ")
                 + ", ".join(missing))
        st.stop()


# ---------------------------------------------------------------- input validation
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069]")
_SCRIPTY = re.compile(r"<\s*/?\s*(script|iframe|object|embed|svg|img|style|link|meta|form|input|body|html)\b"
                      r"|javascript\s*:|vbscript\s*:|data\s*:\s*text/html|\bon[a-z]{3,}\s*=\s*[\"'`]", re.I)
# Python code is only ever shown with st.code (which escapes it), so for code we refuse real HTML tags only:
# "online = 'yes'" or "if x < input('n')" are normal Python and must not be rejected.
_SCRIPTY_CODE = re.compile(r"<\s*/?(script|iframe|object|embed)\b|javascript\s*:|vbscript\s*:|data\s*:\s*text/html", re.I)
_EMAIL = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$")


def clean(value, max_len, *, multiline=False, code=False, required=True, label=None):
    """Returns (clean_text, error_or_None).

    - removes hidden control characters
    - limits the length
    - refuses script / HTML tags (plain fields refuse every < and >;
      code=True allows < and > because Python code uses them, but still refuses script-like input)
    """
    label = label or tr("This field", "یہ خانہ")
    text = _CONTROL.sub("", str(value or "")).replace("\r\n", "\n").replace("\r", "\n")
    text = text.strip() if multiline else " ".join(text.split())
    if not multiline and "\n" in text:
        text = " ".join(text.split())
    if not text:
        return "", (tr(f"{label} is required.", f"{label} ضروری ہے۔") if required else None)
    if len(text) > max_len:
        return text[:max_len], tr(f"{label} is too long (maximum {max_len} characters).",
                                  f"{label} بہت لمبا ہے (زیادہ سے زیادہ {max_len} حروف)۔")
    if (_SCRIPTY_CODE if code else _SCRIPTY).search(text) or (not code and ("<" in text or ">" in text)):
        return "", tr(f"{label} contains characters that are not allowed.", f"{label} میں غیر مجاز حروف ہیں۔")
    return text, None


def person_name(value, label):
    text, error = clean(value, 60, label=label)
    if error:
        return text, error
    letters = sum(ch.isalpha() for ch in text)
    if letters < 2 or any(not (ch.isalpha() or ch in " .'-") for ch in text):
        return "", tr(f"{label} may contain only letters, spaces and . ' -",
                      f"{label} میں صرف حروف، خالی جگہ اور . ' - شامل ہو سکتے ہیں۔")
    return text, None


def phone(value, label=None):
    label = label or tr("Phone", "فون")
    text, error = clean(value, 20, label=label)
    if error:
        return text, error
    digits = re.sub(r"\D", "", text)
    if not re.fullmatch(r"\+?[0-9][0-9 \-]*", text) or not 7 <= len(digits) <= 15:
        return "", tr(f"{label} must have 7 to 15 digits.", f"{label} میں 7 سے 15 ہندسے ہونے چاہییں۔")
    return text, None


def email(value):
    text, error = clean(value, 254, label=tr("Email", "ای میل"))
    text = text.lower()
    if error:
        return text, error
    if not _EMAIL.match(text):
        return "", tr("The email address is not valid.", "ای میل ایڈریس درست نہیں ہے۔")
    return text, None


def password_ok(value):
    """Length limit only (strength is checked by auth.strong). Password is never changed or logged."""
    if len(value or "") > 128:
        return tr("Password is too long (maximum 128 characters).", "پاس ورڈ بہت لمبا ہے (زیادہ سے زیادہ 128 حروف)۔")
    return None


def validate_signup(data, password):
    """Returns (clean_data, error). Every text field is checked before anything is saved."""
    out, rules = dict(data), (
        ("full_name", lambda v: person_name(v, tr("Full name", "پورا نام"))),
        ("father_name", lambda v: person_name(v, tr("Father's name", "والد کا نام"))),
        ("education", lambda v: clean(v, 60, label=tr("Education", "تعلیم"))),
        ("phone", phone),
        ("country", lambda v: clean(v, 60, label=tr("Country", "ملک"))),
        ("province", lambda v: clean(v, 60, label=tr("Province", "صوبہ"))),
        ("city", lambda v: clean(v, 60, label=tr("City", "شہر"))),
        ("heard_from", lambda v: clean(v, 100, required=False, label=tr("Heard from", "کہاں سے معلوم ہوا"))),
        ("email", email),
    )
    for key, check in rules:
        out[key], error = check(data.get(key, ""))
        if error:
            return out, error
    if out.get("gender") not in ("Male", "Female"):
        return out, tr("Choose a valid gender.", "درست جنس چنیں۔")
    if out.get("device") not in ("Mobile", "Laptop", "Computer", "Tablet"):
        return out, tr("Choose a valid device.", "درست ڈیوائس چنیں۔")
    return out, password_ok(password)


# ---------------------------------------------------------------- login rate limit
# Stored in Firestore (collection "login_attempts", document = SHA-256 of the email), so a page refresh
# or a new browser tab does not reset the counter.
def _ref(db, email_address):
    key = hashlib.sha256(str(email_address).strip().lower().encode()).hexdigest()
    return db.collection("login_attempts").document(key)


def _now():
    return datetime.datetime.now(datetime.timezone.utc)


def blocked_seconds(db, email_address):
    """Seconds left in the block, or 0 if login is allowed."""
    snap = _ref(db, email_address).get()
    until = (snap.to_dict() or {}).get("locked_until") if snap.exists else None
    if until and until > _now():
        return int((until - _now()).total_seconds()) + 1
    return 0


def register_failure(db, email_address):
    """Count one wrong password. Returns True if this failure started a block."""
    ref = _ref(db, email_address)

    @firestore.transactional
    def run(transaction):
        data = ref.get(transaction=transaction).to_dict() or {}
        now = _now()
        fails = data.get("fails", 0)
        if data.get("updated") and now - data["updated"] > datetime.timedelta(minutes=BLOCK_MINUTES):
            fails = 0  # old mistakes expire
        fails += 1
        if fails >= MAX_FAILS:
            transaction.set(ref, {"fails": 0, "updated": now,
                                  "locked_until": now + datetime.timedelta(minutes=BLOCK_MINUTES)})
            return True
        transaction.set(ref, {"fails": fails, "updated": now})
        return False

    return run(db.transaction())


def register_success(db, email_address):
    _ref(db, email_address).delete()


def block_message(seconds):
    minutes = max(1, -(-seconds // 60))
    return tr(f"Too many wrong passwords. Login is blocked. Try again in {minutes} minute(s).",
              f"بہت زیادہ غلط پاس ورڈ۔ لاگ اِن بند ہے۔ {minutes} منٹ بعد دوبارہ کوشش کریں۔")
