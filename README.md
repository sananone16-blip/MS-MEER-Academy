# MS Meer AI Academy

## Firebase setup (console.firebase.google.com)
1. Project kholein. Authentication > Sign-in method > Email/Password enable karein.
2. Firestore Database > Create database (production mode). Rules band hi rehne dein; app server se access karti hai.
3. Project settings > General se Web API Key lein.
4. Project settings > Service accounts > Generate new private key.
5. `.streamlit/secrets.toml.example` ko `secrets.toml` naam se copy karke values bharein.
   Streamlit Cloud par yehi text App settings > Secrets mein paste karein.

## Run
    pip install -r requirements.txt
    streamlit run app.py

Lesson examples apne computer par chalane ke liye: `pip install -r requirements-lessons.txt`

## Features
- Signup (country/province, required photo), email verification, login (stays logged in 30 days), forgot password
- Admission number + student ID card with QR; lessons with exercises; full-video completion
- 12 quizzes (pass mark 3/5). Certificate is issued automatically after all 13 video lessons and all 12 quizzes
- Certificate with QR (PNG + PDF), Urdu/English, profile edit and password change
- Admin panel for emails listed in `ADMIN_EMAILS` (Streamlit Secrets)
