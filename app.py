import streamlit as st
from pathlib import Path
from PIL import Image
import auth

LOGO_PATH = Path(__file__).parent / "assets" / "ms_meer_ai_academy_logo.png"
st.set_page_config(page_title="MS Meer AI Academy", page_icon=Image.open(LOGO_PATH), layout="wide")
uid, student = auth.require_login()

# 192 lessons arranged into 12 modules. Each lesson has a runnable learning example.
MODULES = [
("Module 1: Python Basics", [
"Introduction to Python","Install Python","Print","Variables","Data Types","Input","Operators","If-Else",
"Elif","Nested If","While Loop","For Loop","Break","Continue","Pass","Comments"]),
("Module 2: Data Structures & Functions", [
"List","List Methods","Tuple","Set","Dictionary","Dictionary Methods","String","String Slicing",
"String Methods","Indexing","Functions","Arguments","Return","Lambda","Scope","Recursion"]),
("Module 3: OOP, Files & Modules", [
"Class","Object","Constructor","Inheritance","Polymorphism","Encapsulation","File Open","File Read",
"File Write","Exception Handling","Try-Except","Modules","Import","Math Module","Random Module","DateTime"]),
("Module 4: NumPy, Pandas & Visualization", [
"NumPy Introduction","NumPy Array","Array Operations","Pandas Introduction","Series","DataFrame","Read CSV","Head and Tail",
"Filtering Data","GroupBy","Missing Values","Sorting","Merging DataFrames","Matplotlib Introduction","Line Chart","Bar Chart"]),
("Module 5: AI & Machine Learning Basics", [
"What is Artificial Intelligence?","Machine Learning vs Deep Learning","Data Collection","Data Cleaning","Train-Test Split",
"Linear Regression","Logistic Regression","Decision Tree","Random Forest","K-Nearest Neighbors","K-Means Clustering",
"Model Accuracy","Confusion Matrix","Overfitting","Underfitting","Saving a Model"]),
("Module 6: Scikit-Learn & ML Projects", [
"Scikit-Learn Introduction","Load a Dataset","Explore Dataset","Feature Selection","Feature Scaling","Label Encoding",
"One-Hot Encoding","Simple Linear Regression","Multiple Linear Regression","Regression Evaluation","Classification Basics",
"Train a Decision Tree","Train Random Forest","Cross Validation","Hyperparameter Tuning","Build an ML Pipeline"]),
("Module 7: NLP & Chatbots", [
"What is NLP?","Text Preprocessing","Tokenization","Sentence Tokenization","Word Tokenization","Removing Stopwords",
"Stemming","Lemmatization","Bag of Words","TF-IDF","Text Classification","Sentiment Analysis","Named Entity Recognition",
"Language Detection","Rule-Based Chatbot","Build a Simple FAQ Chatbot"]),
("Module 8: Computer Vision & OpenCV", [
"What is Computer Vision?","Install OpenCV","Read an Image","Display an Image","Image Properties","Resize an Image",
"Crop an Image","Color Spaces","Grayscale Conversion","Image Blur","Edge Detection","Thresholding","Image Contours",
"Webcam Basics","Face Detection Concepts","Save Processed Images"]),
("Module 9: Deep Learning & Neural Networks", [
"Deep Learning Introduction","Neural Network Concepts","Perceptron","Activation Functions","Forward Propagation",
"Loss Functions","Gradient Descent","Backpropagation Concepts","ANN with Keras","Prepare Image Data","CNN Concepts",
"Convolution Layer","Pooling Layer","Build a CNN","Evaluate a Neural Network","Save a Keras Model"]),
("Module 10: Generative AI & LLMs", [
"What is Generative AI?","Large Language Models","Prompt Engineering Basics","Write Clear Prompts","Zero-Shot Prompting",
"Few-Shot Prompting","Structured Output Prompts","Responsible AI","ChatGPT API Concepts","API Key Safety",
"Make an API Request","Understand API Responses","Embeddings","Vector Search Concepts","LangChain Introduction","Build an AI Study Helper"]),
("Module 11: Practical AI Projects", [
"Project Planning","House Price Dataset","Price Prediction Project","Prepare Project Data","Train a Price Model",
"Evaluate Price Predictions","Spam Detection Dataset","Text Vectorization","Spam Detector Project","Disease Prediction: Learning Demo",
"Image Classification Project","Customer Segmentation","Recommendation System Basics","Model Testing","Project Documentation","Deploy a Demo App"]),
("Module 12: Final Projects, Freelancing & Portfolio", [
"Choose a Capstone Project","Define Project Goals","Build a Data Pipeline","Build a Complete ML Workflow",
"Final Project: Price Prediction","Final Project: Spam Classifier","Final Project: Image Classifier","Final Project: FAQ Chatbot",
"Test and Debug Your Project","Create a GitHub Repository","Write a README File","Create a Project Portfolio",
"Prepare a Project Demo","Freelancing Profile Basics","Write a Project Proposal","Present Your AI Portfolio"])
]

EXAMPLES = {
"Print": 'print("Hello, MS Meer AI Academy!")',
"Variables": 'student_name = "Sanan"\\nlesson_count = 192\\nprint(student_name, lesson_count)',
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


def make_example(title, number):
    if title in EXAMPLES:
        return EXAMPLES[title].replace("\\n", "\n")
    safe_title = title.replace('"', "'")
    return (
        f'# Lesson {number}: {safe_title}\n'
        f'topic = "{safe_title}"\n'
        'print("Learning:", topic)\n'
        'print("Create a small example and experiment with it.")'
    )

all_lessons = []
for module_index, (module_name, titles) in enumerate(MODULES, start=1):
    for local_index, title in enumerate(titles, start=1):
        number = (module_index - 1) * 16 + local_index
        all_lessons.append({"number": number, "module": module_name,
                            "title": title, "code": make_example(title, number)})

st.markdown("""
<style>
.stApp {background:linear-gradient(135deg,#0b1220,#111d31); color:#f4f7fb;}
.block-container {padding-top:1.5rem; max-width:1400px;}
.hero {padding:22px; border:1px solid #34445d; border-radius:20px;
background:linear-gradient(120deg,#182b45,#111827);}
.hero h1 {color:#f5c96a; margin:0;}
.hero p {color:#d5deea; margin:8px 0 0;}
</style>
""", unsafe_allow_html=True)

logo_col, title_col = st.columns([1, 4], vertical_alignment="center")
with logo_col:
    st.image(str(LOGO_PATH), width=150)
with title_col:
    st.markdown("""<div class="hero"><h1>MS Meer AI Academy</h1>
    <p>AI Using Python • Complete 192-topic learning path • Learn, Practice, Grow</p></div>""",
    unsafe_allow_html=True)

st.session_state.completed = list(student.get("completed", []))

c1, c2, c3 = st.columns(3)
c1.metric("Modules", 12)
c2.metric("Lessons", 192)
c3.metric("Completed", f"{len(st.session_state.completed)} / 192")
st.progress(len(st.session_state.completed) / 192)

auth.certificate_section(uid, student, 192)

with st.sidebar:
    if student.get("photo"):
        st.image("data:image/jpeg;base64," + student["photo"], width=90)
    st.write(f"**{student['full_name']}**")
    st.write(f"Admission No: {student['admission_no']}")
    st.write(f"Admission Date: {student.get('admission_date', '')}")
    if st.button("Logout"):
        st.session_state.clear()
        st.session_state.splash_done = True
        st.rerun()
    st.title("📚 Course Menu")
    search = st.text_input("🔎 Search lessons")
    module_names = [m[0] for m in MODULES]
    selected_module = st.selectbox("Select module", module_names)
    candidates = ([x for x in all_lessons if search.lower() in x["title"].lower()]
                  if search.strip() else
                  [x for x in all_lessons if x["module"] == selected_module])
    if candidates:
        labels = [f'{x["number"]:03d}. {x["title"]}' for x in candidates]
        choice = st.selectbox("Select lesson", labels)
        selected = candidates[labels.index(choice)]
    else:
        st.warning("No lessons found.")
        selected = None

if selected:
    st.subheader(selected["module"])
    st.header(f'Lesson {selected["number"]:03d}: {selected["title"]}')
    st.write("Read the example, run it in Python, and change values to practise.")
    code_tab, practice_tab, notes_tab = st.tabs(["💻 Python Code", "📝 Practice", "📌 Notes"])
    with code_tab:
        st.code(selected["code"], language="python")
        st.download_button("Download lesson code", selected["code"],
            file_name=f'lesson_{selected["number"]:03d}.py', mime="text/x-python")
    with practice_tab:
        st.write(f'Create a small practice example about {selected["title"]}.')
        st.text_area("Your practice notes", key=f'notes_{selected["number"]}')
        n = selected["number"]
        if n not in st.session_state.completed:
            if st.button("✅ Mark as completed"):
                st.session_state.completed.append(n)
                auth.save_progress(uid, st.session_state.completed)
                st.rerun()
        else:
            st.success("Lesson completed!")
            if st.button("Undo completion"):
                st.session_state.completed.remove(n)
                auth.save_progress(uid, st.session_state.completed)
                st.rerun()
    with notes_tab:
        st.write("Some advanced examples need extra packages, datasets, or local files.")
        st.write("Never publish passwords or private API keys in code.")

st.divider()
st.subheader("All 12 Modules")
for module_index, (module_name, titles) in enumerate(MODULES, start=1):
    with st.expander(f"{module_name} — 16 lessons"):
        first = (module_index - 1) * 16 + 1
        for offset, title in enumerate(titles):
            number = first + offset
            st.write(f'{ "✓" if number in st.session_state.completed else "•" } {number:03d}. {title}')

st.caption("© MS Meer AI Academy • Educational learning website. Advanced projects may need datasets and further implementation.")
