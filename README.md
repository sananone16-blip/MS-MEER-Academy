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
