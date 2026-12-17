import streamlit as st
from icons import uri

TEXT = {
    "en": {
        "tagline": "AI Using Python • Complete 35-day learning path • Learn, Practice, Grow",
        "login": "Login", "signup": "Sign up", "forgot": "Forgot password",
        "create_title": "Create your account",
        "full_name": "Full name", "father_name": "Father's name", "gender": "Gender",
        "male": "Male", "female": "Female", "education": "Education level",
        "phone": "WhatsApp / phone", "country": "Country", "province": "Province / State",
        "city": "City", "device": "Device", "heard": "How did you hear about us? (optional)",
        "email": "Email address", "password": "Create a strong password",
        "password_help": "At least 8 characters, letters and numbers",
        "photo": "Profile picture (required)", "create_btn": "Create student account",
        "verify_note": "A verification email will be sent after registration.",
        "fill_all": "Please fill in all required fields.",
        "weak_pw": "Password needs 8+ characters with letters and numbers.",
        "bad_photo": "Could not read the picture. Please choose another.",
        "save_fail": "Could not save your data. Please try again.",
        "created": "Account created! Your Admission Number:",
        "verify_sent": "Open the link in your email (or spam folder) to verify, then log in.",
        "verify_fail": "Verification email could not be sent. Log in to resend it.",
        "login_pw": "Password", "login_btn": "Login",
        "verify_first": "Please verify your email first.", "resend": "Resend verification email",
        "resent": "Email sent.", "no_record": "Student record not found. Contact the academy.",
        "reg_email": "Registered email", "send_reset": "Send reset link",
        "reset_ok": "If the account exists, a reset link has been emailed.",
        "logout": "Logout", "adm_no": "Admission No", "adm_date": "Admission Date",
        "menu": "Course Menu", "search": "Search lessons", "module": "Select module",
        "lesson": "Select lesson", "none": "No lessons found.",
        "modules": "Modules", "lessons": "Lessons", "completed": "Completed",
        "lesson_h": "Lesson", "read_run": "Read the example, run it in Python, and change values to practise.",
        "tab_video": "Video", "tab_code": "Python Code", "tab_practice": "Practice", "tab_notes": "Notes",
        "download_code": "Download lesson code", "practice_about": "Create a small practice example about",
        "practice_notes": "Your practice notes", "mark": "Mark as completed",
        "done": "Lesson completed!", "undo": "Undo completion",
        "watch_rule": "Watch the full video to complete this lesson. Skipping ahead does not count.",
        "watched_ok": "Full video watched. Lesson completed!",
        "no_video": "No video for this lesson yet.",
        "all_modules": "All 12 Modules", "lessons16": "16 lessons",
        "notes1": "Some advanced examples need extra packages, datasets, or local files.",
        "notes2": "Never publish passwords or private API keys in code.",
        "footer": "© MS Meer AI Academy • Educational learning website.",
        "cert": "Certificate", "cert_left": "Complete {n} more lessons to get your certificate.",
        "cert_name": "Name on certificate (English)", "cert_reg": "Register certificate",
        "cert_ok": "Certificate registered", "cert_dl": "Download certificate",
        "card": "Student Card", "card_dl": "Download student card",
        "language": "Language",
    },
    "ur": {
        "tagline": "پائتھن کے ساتھ اے آئی • مکمل 35 دن • سیکھیں، مشق کریں، آگے بڑھیں",
        "login": "لاگ اِن", "signup": "رجسٹر کریں", "forgot": "پاس ورڈ بھول گئے",
        "create_title": "اپنا اکاؤنٹ بنائیں",
        "full_name": "پورا نام", "father_name": "والد کا نام", "gender": "جنس",
        "male": "مرد", "female": "خاتون", "education": "تعلیمی قابلیت",
        "phone": "واٹس ایپ / فون", "country": "ملک", "province": "صوبہ / ریاست",
        "city": "شہر", "device": "ڈیوائس", "heard": "آپ نے ہمارے بارے میں کیسے سنا؟ (اختیاری)",
        "email": "ای میل ایڈریس", "password": "مضبوط پاس ورڈ بنائیں",
        "password_help": "کم از کم 8 حروف، حروف اور اعداد کے ساتھ",
        "photo": "پروفائل تصویر (ضروری)", "create_btn": "سٹوڈنٹ اکاؤنٹ بنائیں",
        "verify_note": "رجسٹریشن کے بعد تصدیقی ای میل بھیجی جائے گی۔",
        "fill_all": "براہِ کرم تمام ضروری خانے پُر کریں۔",
        "weak_pw": "پاس ورڈ میں کم از کم 8 حروف، حروف اور اعداد ہوں۔",
        "bad_photo": "تصویر پڑھی نہیں جا سکی۔ دوسری تصویر چنیں۔",
        "save_fail": "ڈیٹا محفوظ نہیں ہوا۔ دوبارہ کوشش کریں۔",
        "created": "اکاؤنٹ بن گیا! آپ کا ایڈمیشن نمبر:",
        "verify_sent": "ای میل (یا اسپام) میں لنک کھول کر تصدیق کریں، پھر لاگ اِن کریں۔",
        "verify_fail": "تصدیقی ای میل نہیں جا سکی۔ لاگ اِن کر کے دوبارہ بھیجیں۔",
        "login_pw": "پاس ورڈ", "login_btn": "لاگ اِن",
        "verify_first": "پہلے اپنی ای میل کی تصدیق کریں۔", "resend": "تصدیقی ای میل دوبارہ بھیجیں",
        "resent": "ای میل بھیج دی گئی۔", "no_record": "سٹوڈنٹ ریکارڈ نہیں ملا۔ اکیڈمی سے رابطہ کریں۔",
        "reg_email": "رجسٹرڈ ای میل", "send_reset": "ری سیٹ لنک بھیجیں",
        "reset_ok": "اگر اکاؤنٹ موجود ہے تو ری سیٹ لنک ای میل کر دیا گیا ہے۔",
        "logout": "لاگ آؤٹ", "adm_no": "ایڈمیشن نمبر", "adm_date": "ایڈمیشن کی تاریخ",
        "menu": "کورس مینو", "search": "اسباق تلاش کریں", "module": "ماڈیول منتخب کریں",
        "lesson": "سبق منتخب کریں", "none": "کوئی سبق نہیں ملا۔",
        "modules": "ماڈیولز", "lessons": "اسباق", "completed": "مکمل",
        "lesson_h": "سبق", "read_run": "مثال پڑھیں، پائتھن میں چلائیں اور مشق کے لیے ویلیوز بدلیں۔",
        "tab_video": "ویڈیو", "tab_code": "پائتھن کوڈ", "tab_practice": "مشق", "tab_notes": "نوٹس",
        "download_code": "سبق کا کوڈ ڈاؤن لوڈ کریں", "practice_about": "اس موضوع پر چھوٹی مشق بنائیں:",
        "practice_notes": "آپ کے مشق نوٹس", "mark": "مکمل کا نشان لگائیں",
        "done": "سبق مکمل ہو گیا!", "undo": "مکمل کا نشان ہٹائیں",
        "watch_rule": "سبق مکمل کرنے کے لیے پوری ویڈیو دیکھیں۔ آگے سکرول کرنے سے گنتی نہیں ہوگی۔",
        "watched_ok": "پوری ویڈیو دیکھ لی گئی۔ سبق مکمل!",
        "no_video": "اس سبق کی ویڈیو ابھی موجود نہیں۔",
        "all_modules": "تمام 12 ماڈیولز", "lessons16": "16 اسباق",
        "notes1": "کچھ ایڈوانس مثالوں کے لیے اضافی پیکجز یا ڈیٹا سیٹ درکار ہوتے ہیں۔",
        "notes2": "پاس ورڈ یا نجی API کیز کبھی کوڈ میں شائع نہ کریں۔",
        "footer": "© ایم ایس میر اے آئی اکیڈمی • تعلیمی ویب سائٹ۔",
        "cert": "سرٹیفکیٹ", "cert_left": "سرٹیفکیٹ کے لیے مزید {n} اسباق مکمل کریں۔",
        "cert_name": "سرٹیفکیٹ پر نام (انگلش میں)", "cert_reg": "سرٹیفکیٹ رجسٹر کریں",
        "cert_ok": "سرٹیفکیٹ رجسٹر ہو گیا", "cert_dl": "سرٹیفکیٹ ڈاؤن لوڈ کریں",
        "card": "سٹوڈنٹ کارڈ", "card_dl": "سٹوڈنٹ کارڈ ڈاؤن لوڈ کریں",
        "language": "زبان",
    },
}

COUNTRIES = ["Pakistan", "India", "Bangladesh", "Afghanistan", "Saudi Arabia", "United Arab Emirates",
             "Qatar", "Oman", "Kuwait", "Bahrain", "United Kingdom", "United States", "Canada",
             "Australia", "Germany", "Turkey", "Malaysia", "Other"]
PROVINCES = {"Pakistan": ["Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan",
                          "Islamabad Capital Territory", "Gilgit-Baltistan", "Azad Jammu & Kashmir"]}


def lang():
    return st.session_state.get("lang", "en")


def t(key, **kw):
    return TEXT[lang()][key].format(**kw)


def _set_lang():
    st.session_state.lang = "en" if st.session_state.lang_radio == "English" else "ur"


def language_switch():
    """Language toggle; the choice survives login and logout."""
    st.session_state.setdefault("lang", "en")
    st.radio("Language", ["English", "اردو"], horizontal=True, label_visibility="collapsed",
             index=0 if lang() == "en" else 1, key="lang_radio", on_change=_set_lang)


def tr(en, ur):
    """English text in English mode, Urdu text in Urdu mode."""
    return ur if lang() == "ur" else en


YOUTUBE = "https://youtube.com/@codewithharry?si=uQs75Aitefppjw3Z"
WHATSAPP = "https://whatsapp.com/channel/0029VbEPkhwKLaHwvEze5m1r"


def social_buttons(where):
    with st.container(key=f"social_{where}"):
        st.link_button(tr("YouTube", "یوٹیوب"), YOUTUBE)
        st.link_button(tr("WhatsApp", "واٹس ایپ"), WHATSAPP)


def theme_css():
    st.markdown("""<style>
    @import url('https://fonts.googleapis.com/css2?family=Marcellus&family=Manrope:wght@400;600;700&family=Noto+Nastaliq+Urdu:wght@400;600;700&display=swap');
    :root {--ink:#07102a; --panel:#0e1b40; --gold:#d8b56a; --pearl:#f5f2ea; --mist:#b9c4dd;}
    .stApp {background:radial-gradient(ellipse at 50% -10%,#1b3274 0,#0b1736 45%,var(--ink) 100%) fixed; color:var(--pearl);}
    header[data-testid=stHeader] {background:transparent;}
    .stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea, .stApp button {font-family:'Manrope',sans-serif;}
    .stApp h1, .stApp h2, .stApp h3 {font-family:'Marcellus',serif !important; color:var(--pearl); font-weight:400;}
    .stApp h1 {color:#f0d79c; font-size:clamp(1.7rem,5vw,2.7rem);}
    .stApp h2 {border-bottom:1px solid #d8b56a66; padding-bottom:.5rem;}
    .stApp p, .stApp li, .stApp label, .stApp [data-testid=stMetricLabel] {color:var(--pearl);}
    .stApp [data-testid=stCaptionContainer] p {color:var(--mist);}
    .block-container {max-width:1100px; padding-top:2rem;}
    section[data-testid=stSidebar] {background:#081231; border-right:1px solid #d8b56a55;}
    [data-testid=stForm], [data-testid=stExpander], div[data-testid=stMetric] {background:#0e1b40cc;
      border:1px solid #d8b56a55; border-radius:6px; padding:1rem;}
    [data-testid=stMetricValue] {color:#f0d79c;}
    [data-testid=stAlert] p {color:var(--pearl);}
    .stButton button, .stDownloadButton button, [data-testid=stFormSubmitButton] button, .stLinkButton a {
      background:var(--panel); color:var(--pearl); border:1px solid var(--gold); border-radius:4px; font-weight:700; min-height:2.9rem;}
    .stButton button:hover, .stDownloadButton button:hover, .stLinkButton a:hover {background:#1b3274; border-color:#f0d79c;}
    .stApp button[data-testid*=primary], .stDownloadButton button {
      background:linear-gradient(100deg,#b98f3e,#f3dca2 50%,#c59c4b) !important; border:none;}
    .stApp button[data-testid*=primary] *, .stDownloadButton button * {color:#0b1430 !important;}
    .stApp button:disabled {opacity:.45;}
    .stApp button:focus-visible, .stApp a:focus-visible {outline:2px solid #fff; outline-offset:2px;}
    .stApp [class*=st-key-social] a[href*=youtube] {background:#a8161d; border-color:#ff8a8f;}
    .stApp [class*=st-key-social] a[href*=whatsapp] {background:#0b6b43; border-color:#63e3a7;}
    .stApp [class*=st-key-social] a * {color:#fff;}
    .stTabs [data-baseweb=tab-list] {overflow-x:auto;}
    .stTabs [aria-selected=true] p {color:#f0d79c;}
    .stProgress>div>div>div>div {background:linear-gradient(90deg,#b98f3e,#f3dca2);}
    /* Readable whichever Streamlit theme is active: white boxes, navy text */
    .stApp :is([data-testid=stTextInput],[data-testid=stTextArea],[data-testid=stNumberInput],[data-testid=stSelectbox]) > div:not([data-testid=stWidgetLabel]):not(label),
    .stApp :is([data-testid=stTextInput],[data-testid=stTextArea],[data-testid=stNumberInput],[data-testid=stSelectbox]) > div:not([data-testid=stWidgetLabel]):not(label) * {
      background-color:#fff !important; color:#0b1736 !important; -webkit-text-fill-color:#0b1736 !important;}
    [role=listbox], [role=listbox] * {background-color:#fff !important; color:#0b1736 !important;}
    .stApp [data-testid=stAlert] > div, .stApp [data-testid=stAlertContainer] {background:#14275c !important; border:1px solid #d8b56a;}
    .stApp [data-testid=stAlert] * {color:#fff !important;}
    .stApp [data-testid=stFileUploader] section {background:#0e1b40 !important;}
    .stApp [data-testid=stFileUploader] section * {color:#f5f2ea !important;}
    .stApp button[data-testid*=primary] *, .stDownloadButton button * {color:#0b1430 !important; -webkit-text-fill-color:#0b1430; font-weight:700;}
    .stApp [class*=st-key-social] a * {color:#fff !important; font-weight:700;}
    .stApp [class*=st-key-social] {flex-direction:row !important; justify-content:center; flex-wrap:wrap; gap:1.5rem;}
    .stApp [class*=st-key-social] > div {width:auto !important; flex:0 0 auto !important;}
    .stApp [class*=st-key-social] a {width:104px !important; height:104px; border-radius:50% !important; padding:0;
      display:flex; align-items:center; justify-content:center; box-shadow:0 6px 18px #0007;}
    .stApp [class*=st-key-social] a div, .stApp [class*=st-key-social] a span {flex-direction:column; margin:0;}
    .stApp [class*=st-key-social] a p {font-size:.82rem; line-height:1.4;}
    </style>""", unsafe_allow_html=True)
    logos = "".join(f'.stApp [class*=st-key-social] a[href*={n}]::before {{content:"";width:40px;height:40px;'
                    f'background:url({uri(n)}) center/contain no-repeat;}}' for n in ("youtube", "whatsapp"))
    st.markdown(f"<style>{logos}.stApp [class*=st-key-social] a {{flex-direction:column;gap:4px}}"
                f".stDownloadButton button::before {{content:'';width:18px;height:18px;margin-right:8px;"
                f"background:url({uri('download_dark')}) center/contain no-repeat}}</style>", unsafe_allow_html=True)
    if lang() == "ur":
        st.markdown("""<style>
        .stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea, .stApp button,
        .stApp h1, .stApp h2, .stApp h3 {font-family:'Noto Nastaliq Urdu',serif !important; line-height:2.2;}
        .stApp [data-testid=stMarkdownContainer], .stApp label, .stApp input, .stApp textarea {direction:rtl; text-align:right;}
        .stApp pre, .stApp code, .stApp input[type=password], .stApp pre * {direction:ltr; text-align:left; font-family:monospace !important;}
        </style>""", unsafe_allow_html=True)

TEXT["en"]["name_help"] = "Write in English letters. It is printed on your student card and certificate."
TEXT["ur"]["name_help"] = "انگلش حروف میں لکھیں۔ یہی نام سٹوڈنٹ کارڈ اور سرٹیفکیٹ پر چھپے گا۔"

TEXT["en"].update(verify_title="Student verification", verify_ok="Verified student of MS Meer AI Academy",
                  verify_none="No student found with this admission number.", progress="Course progress",
                  cert_status="Certificate status")
TEXT["ur"].update(verify_title="سٹوڈنٹ کی تصدیق", verify_ok="ایم ایس میر اے آئی اکیڈمی کا تصدیق شدہ سٹوڈنٹ",
                  verify_none="اس ایڈمیشن نمبر کا کوئی سٹوڈنٹ نہیں ملا۔", progress="کورس کی پیش رفت",
                  cert_status="سرٹیفکیٹ کی صورتحال")

TEXT["en"].update(photo_req="Please upload your profile picture. It is required for the student card.",
                  cert_valid="Valid certificate issued by MS Meer AI Academy",
                  completion_date="Completion date", cert_auto="Certificate issued automatically on completion.")
TEXT["ur"].update(photo_req="براہِ کرم اپنی پروفائل تصویر اپ لوڈ کریں۔ سٹوڈنٹ کارڈ کے لیے یہ ضروری ہے۔",
                  cert_valid="ایم ایس میر اے آئی اکیڈمی کا درست سرٹیفکیٹ",
                  completion_date="تکمیل کی تاریخ", cert_auto="کورس مکمل ہوتے ہی سرٹیفکیٹ خود جاری ہو جاتا ہے۔")

TEXT["en"].update(photo="Profile picture (required)", photo_req="Please upload your profile picture. It is printed on your student card.",
                  photo_big="Picture is too large. Please use a picture under 5 MB.",
                  cert_pdf="Download certificate (PDF)", cert_verify_ok="Verified certificate of MS Meer AI Academy",
                  completed_on="Completion date")
TEXT["ur"].update(photo="پروفائل تصویر (ضروری)", photo_req="براہِ کرم اپنی پروفائل تصویر اپ لوڈ کریں۔ یہ آپ کے سٹوڈنٹ کارڈ پر چھپے گی۔",
                  photo_big="تصویر بہت بڑی ہے۔ 5 MB سے چھوٹی تصویر استعمال کریں۔",
                  cert_pdf="سرٹیفکیٹ ڈاؤن لوڈ کریں (PDF)", cert_verify_ok="ایم ایس میر اے آئی اکیڈمی کا تصدیق شدہ سرٹیفکیٹ",
                  completed_on="تکمیل کی تاریخ")

TEXT["en"].update(
    nav_course="Course", nav_quiz="Quizzes", nav_profile="Profile", nav_admin="Admin",
    exercise="Exercise", ex_hint="Hint: start from the example in the Code tab and change one thing at a time.",
    ex_mark="Mark exercise as done", ex_done="Exercise completed ", ex_needed="Finish the exercise first, then you can complete this lesson.",
    quiz_title="Module Quizzes", quiz_pick="Choose module quiz", quiz_submit="Submit answers",
    quiz_all="Please answer every question.", quiz_pass="Passed! Score: {s}/{n}", quiz_fail="Not passed yet. Score: {s}/{n}. Study the module and try again.",
    quiz_new="Try again with new order", quiz_pass_mark="Pass mark: {p}/{n}", quizzes_passed="Quizzes passed: {a}/{b}",
    cert_left2="Certificate needs: {lessons} more lessons and {quizzes} more module quizzes.",
    profile_title="My Profile", locked_fields="Name and admission number cannot be changed. Contact the academy if there is a mistake.",
    save="Save changes", saved="Saved.", photo_change="Change profile picture (optional)", change_pw="Change password",
    current_pw="Current password", new_pw="New password", pw_changed="Password changed.", pw_wrong="Current password is wrong.",
    admin_title="Admin panel", admin_total="Total students", admin_search="Search students", admin_csv="Download CSV",
    cert_left="Complete all lessons and quizzes to get your certificate.")
TEXT["ur"].update(
    nav_course="کورس", nav_quiz="کوئز", nav_profile="پروفائل", nav_admin="ایڈمن",
    exercise="مشق", ex_hint="اشارہ: Code ٹیب کی مثال سے شروع کریں اور ایک وقت میں ایک چیز بدلیں۔",
    ex_mark="مشق مکمل کا نشان لگائیں", ex_done="مشق مکمل ", ex_needed="پہلے مشق مکمل کریں، پھر سبق مکمل کر سکیں گے۔",
    quiz_title="ماڈیول کوئز", quiz_pick="ماڈیول کوئز چنیں", quiz_submit="جوابات جمع کرائیں",
    quiz_all="براہِ کرم ہر سوال کا جواب دیں۔", quiz_pass="کامیاب! سکور: {s}/{n}", quiz_fail="ابھی کامیاب نہیں۔ سکور: {s}/{n}۔ ماڈیول دوبارہ پڑھیں اور کوشش کریں۔",
    quiz_new="نئی ترتیب کے ساتھ دوبارہ کوشش", quiz_pass_mark="پاس مارکس: {p}/{n}", quizzes_passed="کامیاب کوئز: {a}/{b}",
    cert_left2="سرٹیفکیٹ کے لیے مزید {lessons} اسباق اور {quizzes} ماڈیول کوئز درکار ہیں۔",
    profile_title="میری پروفائل", locked_fields="نام اور ایڈمیشن نمبر تبدیل نہیں ہو سکتے۔ غلطی ہو تو اکیڈمی سے رابطہ کریں۔",
    save="تبدیلیاں محفوظ کریں", saved="محفوظ ہو گیا۔", photo_change="پروفائل تصویر بدلیں (اختیاری)", change_pw="پاس ورڈ تبدیل کریں",
    current_pw="موجودہ پاس ورڈ", new_pw="نیا پاس ورڈ", pw_changed="پاس ورڈ تبدیل ہو گیا۔", pw_wrong="موجودہ پاس ورڈ غلط ہے۔",
    admin_title="ایڈمن پینل", admin_total="کل سٹوڈنٹس", admin_search="سٹوڈنٹس تلاش کریں", admin_csv="CSV ڈاؤن لوڈ کریں",
    cert_left="سرٹیفکیٹ کے لیے تمام اسباق اور کوئز مکمل کریں۔")

TEXT["en"].update(covers="This video covers lessons: {l}", bonus_video="Bonus project video (optional)")
TEXT["ur"].update(covers="یہ ویڈیو ان اسباق کو شامل کرتی ہے: {l}", bonus_video="اضافی پراجیکٹ ویڈیو (اختیاری)")


TEXT["en"].update(nav_review="Rate & Review", rating="Your rating", comment="Your review",
                  review_private="All students can see your name, rating and review. Your email and ID stay private.")
TEXT["ur"].update(nav_review="ریٹنگ اور رائے", rating="آپ کی ریٹنگ", comment="آپ کی رائے",
                  review_private="آپ کا نام، ریٹنگ اور رائے تمام طلبہ دیکھ سکتے ہیں۔ آپ کی ای میل اور آئی ڈی نجی رہیں گی۔")
