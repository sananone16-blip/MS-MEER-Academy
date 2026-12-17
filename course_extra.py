"""Terms acceptance, 10 quizzes and 10 projects."""
import streamlit as st
from icons import ic

import auth
import security
import uploads
from i18n import tr, language_switch

UNLOCK = [3, 7, 10, 14, 17, 21, 24, 28, 31, 35]  # days needed for quiz/project 1..10
PASS = 7  # out of 10

# title; then question | correct | wrong | wrong
_QUIZ = """# Python basics
What is pip used for?|Installing packages|Writing comments|Closing Python
Which file extension is Python?|.py|.pt|.python
Which prints text?|print()|write()|say()
Python is a?|programming language|database|browser
Who created Python?|Guido van Rossum|Bill Gates|Elon Musk
Which runs a Python file?|python app.py|run.exe app|open py
A module is?|reusable code|a video|an error
Which imports a module?|import|include|using
Is Python case sensitive?|Yes|No|Only in loops
print(2 + 3) shows?|5|23|2 + 3
# Comments and variables
How do you start a comment?|#|//|--
Type of "10"?|str|int|float
Which is a valid variable name?|my_age|2age|my-age
print("a", "b") shows?|a b|ab|a,b
New line character?|\\n|\\t|/n
Type of 5?|int|str|float
Type of True?|bool|int|str
After x is set to 5, then to 9, x is?|9|5|14
Which joins strings?|+|-|/
Which shows a variable's type?|type()|kind()|class_of()
# Operators and input
What is 2 ** 3?|8|6|9
What does input() return?|str|int|float
What is int("4") + 1?|5|41|an error
10 % 3 is?|1|3|0
7 // 2 is?|3|3.5|4
8 / 2 is?|4.0|4|2
Equality check?|== (double equals)|= (single equals)|!=
str(5) + "1" is?|51|6|an error
float("2") is?|2.0|2|"2"
3 + 4 * 2 is?|11|14|9
# Strings and conditions
"Python"[0] is?|P|y|n
"ab".upper() gives?|AB|Ab|ab
Which means "else if"?|elif|elseif|else then
len("code") is?|4|3|5
"hello"[1:3] is?|el|he|ell
"ab" * 2 is?|abab|ab2|aabb
"A".lower() is?|a|A|an error
Can a string be changed in place?|No|Yes|Only the first letter
Which runs when the if is false?|else|then|end
5 > 3 and 2 > 4 is?|False|True|None
# Match and loops
range(2, 5) gives?|2, 3, 4|2, 3, 4, 5|3, 4, 5
Which statement ends a loop?|break|stop|exit loop
Which keyword is used with match?|case|when|switch
A while loop runs while the condition is?|True|False|None
continue does what?|skips to next turn|ends the loop|ends the program
range(3) starts at?|0|1|3
Default case in match?|case _|case else|default
for ch in "ab" runs how many times?|2|1|3
range(0, 10, 5) gives?|0, 5|0, 5, 10|5, 10
else after elif is?|optional|required|not allowed
# Functions and lists
Which sends a value back?|return|send|back
Which adds to a list?|append()|add()|push()
[5, 6, 7][-1] is?|7|5|an error
Which defines a function?|def|fun|define
Function without return gives?|None|0|False
What can a parameter have?|a default value|a file type|a colour
len([1, 2, 3]) is?|3|2|6
First list index?|0|1|-1
Which sorts a list?|sort()|order()|arrange()
Are lists changeable?|Yes|No|Only numbers
# Tuples and f-strings
A tuple is?|unchangeable|changeable|a number
f"{1+1}" gives?|2|1+1|{1+1}
Which method counts items in a tuple?|count()|total()|size()
Tuples use?|( )|[ ]|< >
One item tuple?|(1,)|(1)|[1]
(1, 2)[0] is?|1|2|0
index() returns?|position|count|length
f-string starts with?|f|s|$
Docstring is written in?|triple quotes|# only|brackets
Docstring is read using?|__doc__|__help|doc()
# Recursion and sets
Recursion means a function calls?|itself|pip|the user
{1, 1, 2} has how many items?|2|3|1
Set method for common items?|intersection()|union()|append()
Recursion needs a?|base case|list|module
factorial(3) is?|6|3|9
Endless recursion raises?|RecursionError|ValueError|KeyError
Empty set is made with?|set()|{}|[]
Are sets ordered by index?|No|Yes|Only strings
union() gives?|all unique items|common items|no items
Which adds to a set?|add()|append()|insert()
# Dictionaries
Dictionary uses?|keys and values|only indexes|only text
Safe way to read a key?|get()|find()|read()
Which removes a key?|pop()|cut()|erase()
In {"a": 1}, the value of key "a" is?|1|a|0
keys() returns?|keys|values|pairs
items() returns?|key-value pairs|only keys|a count
Missing d["x"] raises?|KeyError|IndexError|NameError
Are dictionary keys unique?|Yes|No|Sometimes
Which merges dictionaries?|update()|append()|add()
get() on a missing key gives?|None|0|an error
# Errors
Which catches an error?|except|catch|error
Which block always runs?|finally|else|except
1 / 0 raises?|ZeroDivisionError|TypeError|ValueError
int("abc") raises?|ValueError|KeyError|NameError
Risky code goes in?|try|except|finally
Unknown variable raises?|NameError|TypeError|KeyError
Which creates an error yourself?|raise|throw|error
List index too big raises?|IndexError|KeyError|ValueError
else after try runs when?|no error occurs|always|an error occurs
"a" + 1 raises?|TypeError|ValueError|IndexError"""

QUIZZES = []
for line in _QUIZ.splitlines():
    if line.startswith("# "):
        QUIZZES.append((line[2:], []))
    else:
        QUIZZES[-1][1].append(line.split("|"))

PROJECTS = [
    ("Introduction Card", "Print your name, city and goal in a neat box."),
    ("Age Calculator", "Ask for the birth year and print the age."),
    ("Calculator", "Ask for two numbers and an operator, then show the result."),
    ("Time Greeting", "Greet the user according to the current hour."),
    ("Number Guessing Game", "Use a loop until the user guesses a secret number."),
    ("Shopping List", "Add, remove and show items using functions."),
    ("Quiz Game", "Ask 5 questions and show the score."),
    ("Secret Code", "Encode and decode a word using string slicing."),
    ("Student Marks Book", "Store marks in a dictionary and find the topper."),
    ("Library Manager", "Add, issue and return books, with error handling."),
]

TERMS = """**Terms of use**
- Use your real name. It is printed on your ID card and certificate.
- Keep your password private and do your own exam, quizzes and projects.
- Videos are embedded from YouTube (CodeWithHarry) and belong to their creator.

**Privacy**
- We save your signup details (name, father name, gender, education, phone, location, device, email, photo)
  and your progress, scores, projects and reviews.
- The academy admin can see these records.
- Other students can see your name, rating and comment if you write a review.
- Anyone who scans your ID card or certificate QR code can see your name, admission number,
  dates and certificate status.
- YouTube has its own privacy policy for the videos.
- Contact the academy to ask for your data to be corrected or deleted."""


TERMS_UR = """**استعمال کی شرائط**
- اپنا اصل نام استعمال کریں۔ یہی نام آپ کے آئی ڈی کارڈ اور سرٹیفکیٹ پر چھپے گا۔
- پاس ورڈ خفیہ رکھیں اور امتحان، کوئز اور پراجیکٹ خود کریں۔
- ویڈیوز یوٹیوب (CodeWithHarry) سے دکھائی جاتی ہیں اور ان کے مالک کی ملکیت ہیں۔

**رازداری**
- ہم آپ کی رجسٹریشن معلومات (نام، والد کا نام، جنس، تعلیم، فون، مقام، ڈیوائس، ای میل، تصویر)، پیش رفت، سکور، پراجیکٹ اور رائے محفوظ کرتے ہیں۔
- اکیڈمی کا ایڈمن یہ ریکارڈ دیکھ سکتا ہے۔
- رائے لکھنے پر دوسرے طلبہ آپ کا نام، ریٹنگ اور تبصرہ دیکھ سکتے ہیں۔
- آئی ڈی کارڈ یا سرٹیفکیٹ کا QR کوڈ سکین کرنے والا آپ کا نام، ایڈمیشن نمبر، تاریخیں اور سرٹیفکیٹ کی صورتحال دیکھ سکتا ہے۔
- ویڈیوز پر یوٹیوب کی اپنی پرائیویسی پالیسی لاگو ہوتی ہے۔
- ڈیٹا درست یا حذف کروانے کے لیے اکیڈمی سے رابطہ کریں۔"""


def _save(uid, data):
    auth.db().collection("students").document(uid).update(data)


def require_terms(uid, student):
    """Stop the app until the student accepts the terms (asked once)."""
    if student.get("terms_accepted"):
        return
    language_switch()
    st.title(tr("Terms & Privacy", "شرائط اور رازداری"))
    st.markdown(tr(TERMS, TERMS_UR))
    agree = st.checkbox(tr("I have read and I accept the Terms and Privacy Policy", "میں نے شرائط اور پرائیویسی پالیسی پڑھ لی ہیں اور قبول کرتا/کرتی ہوں"))
    if st.button(tr("Continue", "جاری رکھیں"), type="primary", disabled=not agree):
        _save(uid, {"terms_accepted": auth.today().strftime("%d-%m-%Y")})
        st.rerun()
    if st.button(tr("Logout", "لاگ آؤٹ")):
        auth.end_session()
        st.rerun()
    st.stop()


def _pick(label, names, done_days, key):
    n = st.selectbox(label, range(10), key=key,
                     format_func=lambda i: f"{i + 1}. {names[i]}" + ("" if done_days >= UNLOCK[i] else f" ({tr('locked', 'بند')})"))
    if done_days < UNLOCK[n]:
        st.warning(tr(f"Complete Day {UNLOCK[n]} to unlock.", f"کھولنے کے لیے دن {UNLOCK[n]} مکمل کریں۔"))
        return None
    return n


def quiz_page(uid, student, done):
    st.header(tr(ic("quiz") + " " + "Quizzes", ic("quiz") + " " + "کوئز"))
    n = _pick(tr("Quiz", "کوئز"), [q[0] for q in QUIZZES], len(done), "quiz_pick")
    if n is None:
        return
    best = (student.get("quiz35") or {}).get(str(n))
    if best is not None:
        st.info(tr(f"Best score: {best}/10", f"بہترین سکور: {best}/10"))
    with st.form(f"quiz{n}"):
        answers = []
        for i, (question, *options) in enumerate(QUIZZES[n][1]):
            shift = (n + i) % 3
            answers.append(st.radio(question, options[shift:] + options[:shift], index=None, key=f"z{n}_{i}"))
        if st.form_submit_button(tr("Submit quiz", "کوئز جمع کریں")):
            score = sum(a == q[1] for a, q in zip(answers, QUIZZES[n][1]))
            _save(uid, {f"quiz35.{n}": max(score, best or 0)})
            if score >= PASS:
                st.success(tr(f"Passed: {score}/10", f"کامیاب: {score}/10"))
            else:
                st.error(tr(f"{score}/10. You need {PASS}. Please try again.", f"{score}/10۔ کامیابی کے لیے {PASS} درکار ہیں۔ دوبارہ کوشش کریں۔"))


def project_page(uid, student, done):
    st.header(tr(ic("code") + " " + "Projects", ic("code") + " " + "پراجیکٹس"))
    n = _pick(tr("Project", "پراجیکٹ"), [p[0] for p in PROJECTS], len(done), "project_pick")
    if n is None:
        return
    st.write(PROJECTS[n][1])
    saved = (student.get("projects35") or {}).get(str(n), "")
    file = st.file_uploader(tr("Upload your .py file (optional)", "اپنی .py فائل اپ لوڈ کریں (اختیاری)"),
                            type=["py", "txt"], key=f"pfile{n}")
    code_from_file = ""
    if file is not None:
        code_from_file, problem = uploads.read_code_file(file)
        if problem:
            st.error(problem)
            file = None
        else:
            st.code(code_from_file, language="python")
    code = st.text_area(tr("Or paste your code", "یا اپنا کوڈ یہاں لکھیں"), saved, height=250, max_chars=5000, key=f"p{n}")
    st.caption(tr("If a file is uploaded, the file is submitted instead of the text box.",
                  "اگر فائل اپ لوڈ ہو تو ٹیکسٹ باکس کی بجائے فائل جمع ہوگی۔"))
    if st.button(tr("Submit project", "پراجیکٹ جمع کریں"), type="primary"):
        code = code_from_file if file is not None else code
        if not code.strip():
            st.error(tr("Write your code first.", "پہلے اپنا کوڈ لکھیں۔"))
            return
        code, problem = security.clean(code, 5000, multiline=True, code=True, label=tr("Code", "کوڈ"))
        if problem:
            st.error(problem)
            return
        _save(uid, {f"projects35.{n}": code})
        st.success(tr("Project saved", "پراجیکٹ محفوظ ہو گیا"))
    st.subheader(tr("Output screenshot (optional)", "آؤٹ پٹ کا اسکرین شاٹ (اختیاری)"))
    uploads.picture_box(uid, "project_shots", n,
                        tr("Upload a screenshot of your program output (JPG or PNG)",
                           "اپنے پروگرام کے آؤٹ پٹ کا اسکرین شاٹ اپ لوڈ کریں (JPG یا PNG)"), f"pshot{n}")


def pending(student):
    """What is still needed (besides days and final exam) for the certificate."""
    passed = sum(score >= PASS for score in (student.get("quiz35") or {}).values())
    projects = len(student.get("projects35") or {})
    return [text for ok, text in ((passed >= 10, tr(f"Quizzes passed: {passed}/10", f"کامیاب کوئز: {passed}/10")),
                                  (projects >= 10, tr(f"Projects submitted: {projects}/10", f"جمع شدہ پراجیکٹ: {projects}/10"))) if not ok]
