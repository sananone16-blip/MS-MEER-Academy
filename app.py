import streamlit as st
from pathlib import Path
from PIL import Image
import auth
from i18n import t, language_switch, channel_buttons
import extras

LOGO_PATH = Path(__file__).parent / "ms_meer_ai_academy_logo.png"
st.set_page_config(page_title="MS Meer AI Academy", page_icon=Image.open(LOGO_PATH), layout="wide")
if st.query_params.get("cert"):
    auth.verify_certificate(str(st.query_params["cert"]).strip())
    st.stop()
if st.query_params.get("verify"):
    auth.verify_page(str(st.query_params["verify"]).strip())
    st.stop()
uid, student = auth.require_login()

# 13 lessons, one video each: (title, YouTube id, example shown in the Code tab)
COURSE = [
    ("Chapter 0", "s5MJpRBQLgo", "Introduction to Python"),
    ("Chapter 01", "k8XeZg1oDyY", "Variables"),
    ("Chapter 02", "5lDKZio6njw", "If-Else"),
    ("Chapter 03", "GJV61hQH5LQ", "String Methods"),
    ("Chapter 04", "IJzmIEHmDsc", "List"),
    ("Chapter 05", "WN0E2hjtcFg", "Dictionary"),
    ("Chapter 06", "eIWhfEhek60", "For Loop"),
    ("Project 01", "mJLI-99RhbM", "While Loop"),
    ("Chapter 07", "EplHEeWhocs", "Functions"),
    ("Project 02", "hb2BkcZ1Yk0", "Return"),
    ("Chapter 08", "KB8-3u0iZhU", "File Read"),
    ("Chapter 09", "NsCpRy68l1c", "Inheritance"),
    ("Beginner to Advance Job Ready Python", "Cke405mH1-Y", "Exception Handling"),
]
QUIZ_NAMES = ['Python Basics', 'Data Structures & Functions', 'OOP, Files & Modules', 'NumPy, Pandas & Visualization', 'AI & Machine Learning Basics', 'Scikit-Learn & ML Projects', 'NLP & Chatbots', 'Computer Vision & OpenCV', 'Deep Learning & Neural Networks', 'Generative AI & LLMs', 'Practical AI Projects', 'Final Projects, Freelancing & Portfolio']

EXAMPLES = {
"Print": 'print("Hello, MS Meer AI Academy!")',
"Variables": 'student_name = "Sanan"\\nlesson_count = 13\\nprint(student_name, lesson_count)',
"Data Types": 'name = "Sanan"\\nage = 17\\nscore = 92.5\\nis_learning = True\\nprint(type(name), type(age), type(score), type(is_learning))',
"Input": 'name = input("Enter your name: ")\\nprint("Welcome,", name)',
"Operators": 'a, b = 12, 5\\nprint("Addition:", a + b)\\nprint("Division:", a / b)\\nprint("Remainder:", a % b)',
"If-Else": 'marks = 75\\nif marks >= 50:\\n    print("Passed")\\nelse:\\n    print("Try again")',
"Elif": 'marks = 82\\nif marks >= 90:\\n    grade = "A+"\\nelif marks >= 80:\\n    grade = "A"\\nelse:\\n    grade = "B or below"\\nprint(grade)',
"While Loop": 'count = 1\\nwhile count <= 5:\\n    print(count)\\n    count += 1',
"For Loop": 'for topic in ["Python", "Pandas", "AI"]:\\n    print(topic)',
"Break": 'for number in range(1, 10):\\n    if number == 5:\\n        break\\n    print(number)',
"Continue": 'for number in range(1, 6):\\n    if number == 3:\\n        continue\\n    print(number)',
"List": 'courses = ["Python", "AI", "Data Science"]\\nprint(courses[0])\\ncourses.append("NLP")\\nprint(courses)',
"Tuple": 'coordinates = (10, 20)\\nprint(coordinates[0])',
"Set": 'unique_scores = {80, 90, 80, 70}\\nprint(unique_scores)',
"Dictionary": 'student = {"name": "Sanan", "course": "AI Using Python"}\\nprint(student["name"])',
"String": 'message = "Learn Python step by step"\\nprint(message.upper())\\nprint(len(message))',
"String Slicing": 'word = "Artificial Intelligence"\\nprint(word[0:10])\\nprint(word[::-1])',
"Functions": 'def greet(name):\\n    return f"Welcome, {name}!"\\nprint(greet("Sanan"))',
"Lambda": 'square = lambda number: number ** 2\\nprint(square(6))',
"Recursion": 'def countdown(n):\\n    if n == 0:\\n        print("Done")\\n    else:\\n        print(n)\\n        countdown(n - 1)\\ncountdown(3)',
"Class": 'class Student:\\n    def introduce(self):\\n        print("I am learning Python")\\n\\nstudent = Student()\\nstudent.introduce()',
"Constructor": 'class Student:\\n    def __init__(self, name):\\n        self.name = name\\n\\nstudent = Student("Sanan")\\nprint(student.name)',
"File Write": 'with open("academy_notes.txt", "w", encoding="utf-8") as file:\\n    file.write("My first Python note")\\nprint("File saved")',
"Try-Except": 'try:\\n    number = int("abc")\\nexcept ValueError:\\n    print("Please provide a valid number")',
"Math Module": 'import math\\nprint(math.sqrt(81))\\nprint(math.pi)',
"Random Module": 'import random\\nprint(random.randint(1, 10))',
"DateTime": 'from datetime import datetime\\nprint(datetime.now().strftime("%Y-%m-%d %H:%M"))',
"NumPy Array": 'import numpy as np\\nvalues = np.array([10, 20, 30])\\nprint(values)\\nprint(values.mean())',
"Array Operations": 'import numpy as np\\na = np.array([1, 2, 3])\\nb = np.array([4, 5, 6])\\nprint(a + b)\\nprint(a * 2)',
"Series": 'import pandas as pd\\nmarks = pd.Series([78, 85, 91], index=["Ali", "Sara", "Sanan"])\\nprint(marks)',
"DataFrame": 'import pandas as pd\\ndata = {"Name": ["Ali", "Sara"], "Marks": [80, 92]}\\ndf = pd.DataFrame(data)\\nprint(df)',
"Read CSV": 'import pandas as pd\\ndf = pd.read_csv("students.csv")\\nprint(df.head())',
"Filtering Data": 'import pandas as pd\\ndf = pd.DataFrame({"name": ["Ali", "Sara", "Sanan"], "marks": [45, 88, 76]})\\nprint(df[df["marks"] >= 50])',
"GroupBy": 'import pandas as pd\\ndf = pd.DataFrame({"class": ["A", "A", "B"], "marks": [70, 90, 80]})\\nprint(df.groupby("class")["marks"].mean())',
"Line Chart": 'import matplotlib.pyplot as plt\\nmonths = ["Jan", "Feb", "Mar"]\\nvisitors = [20, 35, 50]\\nplt.plot(months, visitors, marker="o")\\nplt.title("Monthly Visitors")\\nplt.show()',
"Bar Chart": 'import matplotlib.pyplot as plt\\nlabels = ["Python", "AI", "NLP"]\\nvalues = [10, 7, 5]\\nplt.bar(labels, values)\\nplt.title("Learning Progress")\\nplt.show()',
"Train-Test Split": 'from sklearn.model_selection import train_test_split\\nX = [[1], [2], [3], [4], [5]]\\ny = [2, 4, 6, 8, 10]\\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)\\nprint(X_train, X_test)',
"Linear Regression": 'from sklearn.linear_model import LinearRegression\\nX = [[1], [2], [3], [4]]\\ny = [2, 4, 6, 8]\\nmodel = LinearRegression().fit(X, y)\\nprint(model.predict([[5]]))',
"Logistic Regression": 'from sklearn.linear_model import LogisticRegression\\nX = [[1], [2], [3], [4], [5], [6]]\\ny = [0, 0, 0, 1, 1, 1]\\nmodel = LogisticRegression().fit(X, y)\\nprint(model.predict([[5]]))',
"Decision Tree": 'from sklearn.tree import DecisionTreeClassifier\\nX = [[1], [2], [3], [4]]\\ny = [0, 0, 1, 1]\\nmodel = DecisionTreeClassifier(random_state=0).fit(X, y)\\nprint(model.predict([[3]]))',
"Random Forest": 'from sklearn.ensemble import RandomForestClassifier\\nX = [[1], [2], [3], [4], [5], [6]]\\ny = [0, 0, 0, 1, 1, 1]\\nmodel = RandomForestClassifier(n_estimators=50, random_state=0).fit(X, y)\\nprint(model.predict([[5]]))',
"K-Means Clustering": 'from sklearn.cluster import KMeans\\nX = [[1, 2], [1, 3], [8, 8], [9, 8]]\\nmodel = KMeans(n_clusters=2, random_state=0, n_init=10).fit(X)\\nprint(model.labels_)',
"Model Accuracy": 'from sklearn.metrics import accuracy_score\\nactual = [0, 1, 1, 0]\\npredicted = [0, 1, 0, 0]\\nprint(accuracy_score(actual, predicted))',
"Tokenization": 'text = "Python makes AI learning practical"\\ntokens = text.lower().split()\\nprint(tokens)',
"Removing Stopwords": 'text = "python is useful for building ai projects"\\nstopwords = {"is", "for"}\\nwords = [w for w in text.split() if w not in stopwords]\\nprint(words)',
"Sentiment Analysis": 'from textblob import TextBlob\\nreview = TextBlob("I really enjoy learning Python")\\nprint(review.sentiment)',
"Rule-Based Chatbot": 'message = input("You: ").lower()\\nif "hello" in message:\\n    print("Bot: Hello! How can I help?")\\nelse:\\n    print("Bot: I am a simple learning chatbot.")',
"Read an Image": 'import cv2\\nimage = cv2.imread("sample.jpg")\\nif image is None:\\n    print("Image not found: check the file path")\\nelse:\\n    print("Image dimensions:", image.shape)',
"Grayscale Conversion": 'import cv2\\nimage = cv2.imread("sample.jpg")\\nif image is not None:\\n    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)\\n    cv2.imwrite("gray.jpg", gray)',
"Edge Detection": 'import cv2\\nimage = cv2.imread("sample.jpg", cv2.IMREAD_GRAYSCALE)\\nif image is not None:\\n    edges = cv2.Canny(image, 100, 200)\\n    cv2.imwrite("edges.jpg", edges)',
"ANN with Keras": 'from tensorflow import keras\\nfrom tensorflow.keras import layers\\nmodel = keras.Sequential([layers.Input(shape=(4,)), layers.Dense(8, activation="relu"), layers.Dense(1, activation="sigmoid")])\\nmodel.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])\\nmodel.summary()',
"Prompt Engineering Basics": 'task = "Explain Python lists to a beginner"\\ncontext = "Use simple language and one short example."\\nprompt = f"{task}. {context}"\\nprint(prompt)',
"API Key Safety": 'import os\\n# Set OPENAI_API_KEY in your environment; never paste real keys into public code.\\napi_key = os.getenv("OPENAI_API_KEY")\\nprint("API key configured:", bool(api_key))',
"Spam Detector Project": 'from sklearn.feature_extraction.text import CountVectorizer\\nfrom sklearn.naive_bayes import MultinomialNB\\ntexts = ["win a free prize", "meeting at 3 pm", "claim your reward", "project meeting tomorrow"]\\nlabels = ["spam", "ham", "spam", "ham"]\\nvectorizer = CountVectorizer()\\nX = vectorizer.fit_transform(texts)\\nmodel = MultinomialNB().fit(X, labels)\\nprint(model.predict(vectorizer.transform(["free reward now"])))',
"Save a Keras Model": 'model.save("my_neural_network.keras")\\nprint("Model saved")',
"Create a GitHub Repository": '# After creating a repository on GitHub, run these commands in your project folder:\\n# git init\\n# git add .\\n# git commit -m "First AI project"\\n# git remote add origin YOUR_REPOSITORY_URL\\n# git push -u origin main',
}

EXAMPLES['Introduction to Python'] = 'print("Python is a simple, powerful language")'
EXAMPLES['Install Python'] = 'import sys\nprint("Python version:", sys.version)'
EXAMPLES['Nested If'] = 'age, has_id = 20, True\nif age >= 18:\n    if has_id:\n        print("Entry allowed")\n    else:\n        print("Bring your ID")'
EXAMPLES['Pass'] = 'for i in range(3):\n    if i == 1:\n        pass  # do nothing\n    print(i)'
EXAMPLES['Comments'] = '# This is a comment\nprint("Comments are ignored")  # inline comment'
EXAMPLES['List Methods'] = 'nums = [3, 1, 2]\nnums.append(4)\nnums.sort()\nprint(nums, nums.pop())'
EXAMPLES['Dictionary Methods'] = 's = {"name": "Ali", "marks": 80}\nprint(list(s.keys()), list(s.values()))\nprint(s.get("city", "Unknown"))'
EXAMPLES['String Methods'] = 'text = "  hello python  "\nprint(text.strip().title())\nprint(text.replace("python", "AI"))'
EXAMPLES['Indexing'] = 'word = "Python"\nprint(word[0], word[-1])'
EXAMPLES['Arguments'] = 'def greet(name, greeting="Hello"):\n    print(greeting, name)\ngreet("Ali")\ngreet(greeting="Salam", name="Sara")'
EXAMPLES['Return'] = 'def add(a, b):\n    return a + b\nprint(add(2, 3))'
EXAMPLES['Scope'] = 'x = "global"\ndef show():\n    x = "local"\n    print(x)\nshow()\nprint(x)'
EXAMPLES['Object'] = 'class Car:\n    color = "red"\nmy_car = Car()\nprint(my_car.color)'
EXAMPLES['Inheritance'] = 'class Animal:\n    def eat(self):\n        print("Eating")\nclass Dog(Animal):\n    pass\nDog().eat()'
EXAMPLES['Polymorphism'] = 'for item in ["abc", [1, 2]]:\n    print(len(item))'
EXAMPLES['Encapsulation'] = 'class Account:\n    def __init__(self):\n        self.__balance = 0\n    def deposit(self, amount):\n        self.__balance += amount\n        return self.__balance\nprint(Account().deposit(100))'
EXAMPLES['File Open'] = 'with open("demo.txt", "w") as f:\n    print("Opened:", f.name)'
EXAMPLES['File Read'] = 'with open("demo.txt", "w") as f:\n    f.write("Hello")\nwith open("demo.txt") as f:\n    print(f.read())'
EXAMPLES['Exception Handling'] = 'try:\n    print(10 / 0)\nexcept ZeroDivisionError:\n    print("Cannot divide by zero")\nfinally:\n    print("Done")'
EXAMPLES['Modules'] = 'import statistics\nprint(statistics.mean([1, 2, 3]))'
EXAMPLES['Import'] = 'from math import sqrt as root\nprint(root(16))'


all_lessons = [{"number": n, "title": title, "video": vid,
                "code": EXAMPLES[key].replace("\\n", "\n")}
               for n, (title, vid, key) in enumerate(COURSE, 1)]
TOTAL = len(all_lessons)

logo_col, title_col = st.columns([1, 4], vertical_alignment="center")
with logo_col:
    st.image(str(LOGO_PATH), width=150)
with title_col:
    st.markdown(f"""<div class="hero"><h1>MS Meer AI Academy</h1><p>{t("tagline")}</p></div>""",
                unsafe_allow_html=True)

st.session_state.completed = list(student.get("completed13", []))

with st.sidebar:
    if student.get("photo"):
        st.image("data:image/jpeg;base64," + student["photo"], width=90)
    st.write(f"**{student['full_name']}**")
    st.write(f"{t('adm_no')}: {student['admission_no']}")
    st.write(f"{t('adm_date')}: {student.get('admission_date', '')}")
    language_switch()
    channel_buttons()
    if st.button(t("logout")):
        auth.end_session()
        st.rerun()
    pages = {"course": t("nav_course"), "quiz": t("nav_quiz"), "profile": t("nav_profile"), "review": t("nav_review")}
    if auth.is_admin(student):
        pages["admin"] = t("nav_admin")
    page = st.radio("menu", list(pages), format_func=pages.get, label_visibility="collapsed")
    selected = None
    if page == "course":
        st.title(t("menu"))
        labels = [f'{x["number"]:02d}. {x["title"]}' for x in all_lessons]
        choice = st.selectbox(t("lesson"), labels)
        selected = all_lessons[labels.index(choice)]


if page == "quiz":
    extras.quiz_page(uid, student, QUIZ_NAMES)
    st.stop()
if page == "review":
    extras.review_page(uid, student)
    st.stop()
if page == "profile":
    extras.profile_page(uid, student)
    st.stop()
if page == "admin" and auth.is_admin(student):
    extras.admin_page()
    st.stop()

c1, c2 = st.columns(2)
c1.metric(t("lessons"), TOTAL)
c2.metric(t("completed"), f"{len(st.session_state.completed)} / {TOTAL}")
st.progress(min(len(st.session_state.completed) / TOTAL, 1.0))

auth.certificate_section(uid, student, TOTAL)
with st.expander(t("card")):
    auth.show_card(student, "card_profile")

if selected:
    st.header(f'{t("lesson_h")} {selected["number"]:02d}: {selected["title"]}')
    st.write(t("read_run"))
    n = selected["number"]
    video_id = selected["video"]
    video_tab, code_tab, practice_tab, notes_tab = st.tabs(
        [t("tab_video"), t("tab_code"), t("tab_practice"), t("tab_notes")])
    with video_tab:
        st.caption(t("watch_rule"))
        result = auth.video_player(video_id, key=f"video_{video_id}")
        st.caption("Video by Saumya Singh")
        if result.completed == video_id and n not in st.session_state.completed:
            st.session_state.completed.append(n)
            auth.save_progress(uid, st.session_state.completed)
            st.rerun()
        if n in st.session_state.completed:
            st.success(t("watched_ok"))
    with code_tab:
        st.code(selected["code"], language="python")
        st.download_button(t("download_code"), selected["code"],
            file_name=f'lesson_{n:03d}.py', mime="text/x-python")
    with practice_tab:
        exercise_done = n in student.get("exercises13", [])
        st.subheader(":material/fitness_center: " + t("exercise"))
        for i, task in enumerate(extras.exercise_tasks(selected["title"], 0 if n <= 3 else 1 if n <= 11 else 2), 1):
            st.write(f"**{i}.** {task}")
        st.caption(t("ex_hint"))
        note = st.text_area(t("practice_notes"), (student.get("notes13") or {}).get(str(n), ""),
                            key=f'notes_{n}', max_chars=5000)
        if st.button(t("save"), key=f'save_note_{n}'):
            auth.save_note(uid, n, note)
            st.success(t("saved"))
        if exercise_done:
            st.success(t("ex_done"))
        elif st.button(t("ex_mark")):
            auth.save_exercise(uid, n)
            st.rerun()
        if n in st.session_state.completed:
            st.success(t("done"))
            if st.button(t("undo")):
                st.session_state.completed.remove(n)
                auth.save_progress(uid, st.session_state.completed)
                st.rerun()
    with notes_tab:
        st.write(t("notes1"))
        st.write(t("notes2"))

st.divider()
for x in all_lessons:
    st.write(f'{"✓" if x["number"] in st.session_state.completed else "•"} {x["number"]:02d}. {x["title"]}')

st.caption(t("footer"))
