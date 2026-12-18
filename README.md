# Python in Urdu - 35 Days Course (MS Meer AI Academy)

Run: `pip install -r requirements.txt` then `streamlit run app.py`.
Secrets: see `.streamlit/secrets.toml.example` (all keys live only in Streamlit Secrets).

## Security
- `firestore.rules`: paste in Firebase Console > Firestore Database > Rules > Publish.
- Login: 5 wrong passwords -> 10 minute block (stored in Firestore `login_attempts`).
- Admin page: only emails in `ADMIN_EMAILS`.

## AI Teacher
Under every open lesson. Uses `GEMINI_API_KEY` (and optional `GEMINI_MODEL`). Chat history is not saved.

## Video progress, uploads and admin report (v33)
- Video: the watched percent and the stop position are saved in `students/{uid}.video35.{day}` (every ~20 s, on pause, when the tab is hidden). The lesson resumes from that second.
- Handwriting task: the student uploads a JPG/PNG photo per day (stored in `students/{uid}/handwriting/{day}`). "Mark as Complete" needs 80% video + the photo.
- Projects: upload a `.py` file or paste code, plus an optional output screenshot (`students/{uid}/project_shots/{n}`).
- Admin > Student report: lessons, videos (percent, stop time), handwriting photos, quiz correct answers and projects of every student.
- `firestore.rules` needs no change (sub-collections are server-only through the catch-all rule).

## Student Reports page and data safety (v34)
- New sidebar page **Student Reports**: visible and usable only for emails listed in `ADMIN_EMAILS` (others get "Access Denied").
- Student data is stored in Firebase (Firestore), not in the website files. Updating/redeploying the code does not delete it. Keep the same Firebase project and the same secrets when you redeploy.
- The report page can download a JSON backup of students, certificates, reviews and counters.
- Student records are cached for 5 minutes per admin session (button "Refresh data") to save Firestore reads.

## Round AI Teacher button (v35)
- The AI Teacher is now a round gold **AI** button fixed in the bottom corner of every page; click it to open the chat. It is not shown on the Final Exam page.
- Left or right corner: change `FAB_SIDE = "right"` to `"left"` at the top of `ai_teacher.py`.

## Harder final exam (v36)
- `exam_bank.py`: 82 questions (code output, errors, lists, dicts, recursion, try/except...). Run `python3 exam_bank.py` after editing: it executes every code question and reports wrong answers.
- `exam.py`: each attempt = 25 random questions, 40 minutes, pass mark 20/25, 3 attempts per 24 h, 30 min wait after each attempt, options shuffled per attempt, a student only sees the score (not which answers were wrong).
- Leaving the exam tab/app more than 3 times cancels the attempt. Copy/right-click are disabled in the exam and the AI Teacher button is hidden on that page.
- Students who passed the old 15-question exam keep their pass (`LEGACY_COUNTS = True` in `exam.py`; set False to make everybody retake).
- Student Reports shows exam status, attempts, tab switches and every attempt (score, time taken).
- All the numbers (questions, minutes, pass mark, attempts) are constants at the top of `exam.py`.

## Final project (v37)
- New sidebar page **Final Project**, unlocked after the final exam is passed. The student builds an app of their own choice and submits: app name, description, the course topics used (at least 4), an explanation of the hardest part, how to run, optional link, code (paste, .py or .zip up to 700 KB), a photo of the handwritten plan and at least one screenshot of the running app.
- The teacher reviews it in **Student Reports > One student in detail > Final project**: read the code, download the zip, see the pictures, then Approve or Ask for changes with feedback. The table shows the status of every student and counts projects waiting for review.
- The certificate needs an approved final project. Students who already have a certificate are not affected. Settings at the top of `final_project.py`: `REQUIRED` (False = certificate does not need it), `NEEDS_APPROVAL` (False = submitting is enough).
- Data: `students/{uid}.final_project35` (status), `students/{uid}/final_project/main|zip`, `students/{uid}/final_project_shots/{1,2,3}`.
- The AI Teacher gives hints and explains errors on this page but is told never to write the whole app.

## Dashboard, fixes and tests (v38)
- New sidebar page **Dashboard**: lessons, quizzes, projects, exam, final project and certificate status on one screen, plus the next step to take (`dashboard.py`).
- Student Reports: checkbox to show only **final projects waiting for review**, and an admin button **Reset exam attempts** (clears the 24 h limit, the wait time and a running exam; the history stays).
- Fix: admins got a crash in the sidebar because the `bar_chart` icon does not exist (now `chart`).
- Fix: valid Python such as `online = "yes"` or `if x < input(...)` was refused when submitting projects. Code now only refuses real HTML tags (`<script>`, `<iframe>`...); other text fields are unchanged.
- Removed unused old video code from `auth.py`.
- Tests: `python3 tests/test_core.py` (or `pytest tests`) from the project folder.
