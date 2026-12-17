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
