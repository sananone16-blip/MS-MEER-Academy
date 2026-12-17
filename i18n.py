import streamlit as st

TEXT = {
    "en": {
        "tagline": "AI Using Python • Complete 13-lesson learning path • Learn, Practice, Grow",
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
        "tab_video": ":material/play_circle: Video", "tab_code": ":material/code: Python Code", "tab_practice": ":material/edit_note: Practice", "tab_notes": ":material/push_pin: Notes",
        "download_code": "Download lesson code", "practice_about": "Create a small practice example about",
        "practice_notes": "Your practice notes", "mark": ":material/check_circle: Mark as completed",
        "done": "Lesson completed!", "undo": "Undo completion",
        "watch_rule": "Watch the full video to complete this lesson. Skipping ahead does not count.",
        "watched_ok": "Full video watched. Lesson completed!",
        "no_video": "No video for this lesson yet.",
        "all_modules": "All 12 Modules", "lessons16": "16 lessons",
        "notes1": "Some advanced examples need extra packages, datasets, or local files.",
        "notes2": "Never publish passwords or private API keys in code.",
        "footer": "© MS Meer AI Academy • Educational learning website.",
        "cert": ":material/workspace_premium: Certificate", "cert_left": "Complete {n} more lessons to get your certificate.",
        "cert_name": "Name on certificate (English)", "cert_reg": "Register certificate",
        "cert_ok": "Certificate registered", "cert_dl": "Download certificate",
        "card": ":material/badge: Student Card", "card_dl": "Download student card",
        "language": "Language",
    },
    "ur": {
        "tagline": "پائتھن کے ساتھ اے آئی • مکمل 13 اسباق • سیکھیں، مشق کریں، آگے بڑھیں",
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
        "tab_video": ":material/play_circle: ویڈیو", "tab_code": ":material/code: پائتھن کوڈ", "tab_practice": ":material/edit_note: مشق", "tab_notes": ":material/push_pin: نوٹس",
        "download_code": "سبق کا کوڈ ڈاؤن لوڈ کریں", "practice_about": "اس موضوع پر چھوٹی مشق بنائیں:",
        "practice_notes": "آپ کے مشق نوٹس", "mark": ":material/check_circle: مکمل کا نشان لگائیں",
        "done": "سبق مکمل ہو گیا!", "undo": "مکمل کا نشان ہٹائیں",
        "watch_rule": "سبق مکمل کرنے کے لیے پوری ویڈیو دیکھیں۔ آگے سکرول کرنے سے گنتی نہیں ہوگی۔",
        "watched_ok": "پوری ویڈیو دیکھ لی گئی۔ سبق مکمل!",
        "no_video": "اس سبق کی ویڈیو ابھی موجود نہیں۔",
        "all_modules": "تمام 12 ماڈیولز", "lessons16": "16 اسباق",
        "notes1": "کچھ ایڈوانس مثالوں کے لیے اضافی پیکجز یا ڈیٹا سیٹ درکار ہوتے ہیں۔",
        "notes2": "پاس ورڈ یا نجی API کیز کبھی کوڈ میں شائع نہ کریں۔",
        "footer": "© ایم ایس میر اے آئی اکیڈمی • تعلیمی ویب سائٹ۔",
        "cert": ":material/workspace_premium: سرٹیفکیٹ", "cert_left": "سرٹیفکیٹ کے لیے مزید {n} اسباق مکمل کریں۔",
        "cert_name": "سرٹیفکیٹ پر نام (انگلش میں)", "cert_reg": "سرٹیفکیٹ رجسٹر کریں",
        "cert_ok": "سرٹیفکیٹ رجسٹر ہو گیا", "cert_dl": "سرٹیفکیٹ ڈاؤن لوڈ کریں",
        "card": ":material/badge: سٹوڈنٹ کارڈ", "card_dl": "سٹوڈنٹ کارڈ ڈاؤن لوڈ کریں",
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
    st.radio("🌐", ["English", "اردو"], horizontal=True, label_visibility="collapsed",
             index=0 if lang() == "en" else 1, key="lang_radio", on_change=_set_lang)


def theme_css():
    rtl = lang() == "ur"
    st.markdown("""<style>
    @import url('https://fonts.googleapis.com/css2?family=Marcellus&family=Manrope:wght@400;500;700&family=Noto+Nastaliq+Urdu:wght@400;600&display=swap');
    :root{--ink:#070b14;--panel:#0f1728;--gold:#d8b76a;--gold2:#f4e3b2;--ivory:#f5f1e8;--mist:#b9c0cf;--line:#d8b76a3d}
    html,body,.stApp{font-family:'Manrope',sans-serif}
    .stApp{background:radial-gradient(ellipse at 50% -10%,#1b2745 0,var(--ink) 60%) fixed;color:var(--ivory)}
    header[data-testid=stHeader]{background:transparent}
    h1,h2,h3{font-family:'Marcellus',serif!important;color:var(--gold2)!important;font-weight:400!important}
    .block-container{max-width:1180px;padding-top:2rem}
    section[data-testid=stSidebar]{background:#0a101e;border-right:1px solid var(--line)}
    .hero{padding:30px 34px;border:1px solid var(--line);border-top:3px solid var(--gold);border-radius:6px;background:linear-gradient(135deg,#16213a,#0b1120);box-shadow:0 18px 50px #0007}
    .hero h1{font-size:2.6rem;margin:0;padding:0}.hero p{color:var(--mist);margin:10px 0 0}
    [data-testid=stCaptionContainer]{color:var(--mist)}
    div[data-testid=stMetric],div[data-testid=stForm],div[data-testid=stExpander] details{background:var(--panel);border:1px solid var(--line);border-radius:8px}
    div[data-testid=stMetric]{padding:16px 20px}div[data-testid=stForm]{padding:22px}
    div[data-testid=stMetricValue]{color:var(--gold);font-family:'Marcellus',serif}
    .stButton button,.stDownloadButton button,.stFormSubmitButton button,.stLinkButton a{border:1px solid var(--gold);border-radius:4px;font-weight:700;background:transparent;color:var(--gold2)}
    .stButton button:hover,.stDownloadButton button:hover,.stLinkButton a:hover{background:#d8b76a1f;color:#fff;border-color:var(--gold2)}
    button[kind=primary],button[kind=primaryFormSubmit]{background:linear-gradient(100deg,#b8934a,#f1dca0,#b8934a)!important;color:#171106!important;border:0!important}
    button:focus-visible,a:focus-visible{outline:2px solid var(--gold2);outline-offset:2px}
    input,textarea,[data-baseweb=select]>div{background:#0b1222!important;color:var(--ivory)!important}
    .stTabs [data-baseweb=tab]{font-weight:700}
    .stTabs [data-baseweb=tab-list]{overflow-x:auto}
    .stProgress>div>div>div>div{background:linear-gradient(90deg,#b8934a,#f4e3b2)}
    [data-testid=stImage] img{max-width:100%;height:auto;border-radius:8px}
    @media(max-width:640px){.block-container{padding:3rem .8rem}.hero{padding:18px}.hero h1{font-size:1.7rem}}
    </style>""", unsafe_allow_html=True)
    if rtl:
        st.markdown("""<style>
        .stApp,.stMarkdown,label,input,textarea,h1,h2,h3{direction:rtl;text-align:right}
        .stApp,.stMarkdown p,label,input,textarea,button p,h1,h2,h3,.hero p{font-family:'Noto Nastaliq Urdu',serif!important;line-height:2.2!important}
        pre,code,.stCode{direction:ltr;text-align:left;font-family:monospace!important}
        </style>""", unsafe_allow_html=True)


# Apne channel ke links yahan likhein
YOUTUBE_URL = "https://youtube.com/@codewithharry?si=uQs75Aitefppjw3Z"
WHATSAPP_URL = "https://whatsapp.com/channel/0029VbEPkhwKLaHwvEze5m1r"


def channel_buttons():
    c1, c2 = st.columns(2)
    c1.link_button("YouTube", YOUTUBE_URL, icon=":material/smart_display:", use_container_width=True)
    c2.link_button("WhatsApp", WHATSAPP_URL, icon=":material/forum:", use_container_width=True)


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
    nav_course=":material/menu_book: Course", nav_quiz=":material/edit_note: Quizzes", nav_profile=":material/person: Profile", nav_admin=":material/admin_panel_settings: Admin",
    exercise="Exercise", ex_hint="Hint: start from the example in the Code tab and change one thing at a time.",
    ex_mark="Mark exercise as done", ex_done="Exercise completed :material/check_circle:", ex_needed="Finish the exercise first, then you can complete this lesson.",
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
    nav_course=":material/menu_book: کورس", nav_quiz=":material/edit_note: کوئز", nav_profile=":material/person: پروفائل", nav_admin=":material/admin_panel_settings: ایڈمن",
    exercise="مشق", ex_hint="اشارہ: Code ٹیب کی مثال سے شروع کریں اور ایک وقت میں ایک چیز بدلیں۔",
    ex_mark="مشق مکمل کا نشان لگائیں", ex_done="مشق مکمل :material/check_circle:", ex_needed="پہلے مشق مکمل کریں، پھر سبق مکمل کر سکیں گے۔",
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


TEXT["en"].update(nav_review=":material/star: Rate & Review", rating="Your rating", comment="Your review",
                  review_private="All students can see your name, rating and review. Your email and ID stay private.")
TEXT["ur"].update(nav_review=":material/star: ریٹنگ اور رائے", rating="آپ کی ریٹنگ", comment="آپ کی رائے",
                  review_private="آپ کا نام، ریٹنگ اور رائے تمام طلبہ دیکھ سکتے ہیں۔ آپ کی ای میل اور آئی ڈی نجی رہیں گی۔")

TEXT["en"].update(err_net='Please check your internet connection and try again.', err_EMAIL_EXISTS='An account with this email already exists. Please log in.', err_INVALID_LOGIN_CREDENTIALS='Incorrect email or password.', err_EMAIL_NOT_FOUND='No account was found for this email.', err_INVALID_EMAIL='Please enter a valid email address.', err_TOO_MANY_ATTEMPTS_TRY_LATER='Too many attempts. Please try again later.', err_USER_DISABLED='This account has been disabled. Contact the academy.', err_other='Something went wrong ({code}). Please try again.', err_review_need='Please choose a star rating and write your review.', err_review_first='Rate and review the course to unlock your certificate.', err_avg='Average rating')

TEXT["ur"].update(err_net='انٹرنیٹ کنکشن چیک کریں اور دوبارہ کوشش کریں۔', err_EMAIL_EXISTS='اس ای میل سے اکاؤنٹ پہلے سے موجود ہے۔ لاگ اِن کریں۔', err_INVALID_LOGIN_CREDENTIALS='ای میل یا پاس ورڈ غلط ہے۔', err_EMAIL_NOT_FOUND='اس ای میل کا کوئی اکاؤنٹ نہیں ملا۔', err_INVALID_EMAIL='درست ای میل ایڈریس لکھیں۔', err_TOO_MANY_ATTEMPTS_TRY_LATER='بہت زیادہ کوششیں ہو چکی ہیں۔ کچھ دیر بعد کوشش کریں۔', err_USER_DISABLED='یہ اکاؤنٹ بند کر دیا گیا ہے۔ اکیڈمی سے رابطہ کریں۔', err_other='کوئی خرابی پیش آئی ({code})۔ دوبارہ کوشش کریں۔', err_review_need='سٹار ریٹنگ منتخب کریں اور اپنی رائے لکھیں۔', err_review_first='سرٹیفکیٹ حاصل کرنے کے لیے پہلے کورس کو ریٹنگ اور رائے دیں۔', err_avg='اوسط ریٹنگ')
