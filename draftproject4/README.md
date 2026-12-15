# StudySpace – Draft 1
ET721 Student Learning Management App | Jaden Wiltshire

This first draft implements registration, sign-in, a protected welcome page and logout using Flask and SQLite. Tasks, blogs and notes are planned for later drafts.

## Run in GitHub Codespaces
Open the folder containing app.py, then run:

```bash
pip install -r requirements.txt
python app.py
```
Open port 5000 in the browser. Register a username and password (at least eight characters), then sign in. The database is created automatically. No default account is provided.

## Files
- app.py: Flask routes, sessions, password hashing and SQLite queries.
- templates/base.html: shared page layout.
- templates/login.html: sign-in form.
- templates/signup.html: registration form.
- templates/welcome.html: protected welcome page.
- static/style.css: blue and white styling.
- requirements.txt: Python dependency.
- database.db: generated on first run; stores usernames and password hashes.

## Routes
- GET/POST /: show login and verify credentials.
- GET/POST /signup: register an account.
- GET /welcome: show welcome page only when signed in.
- POST /logout: end session.

This is a classroom development draft, not a production deployment. Sessions reset on server restart unless SECRET_KEY is configured. Public deployment would need HTTPS, secure cookies, login rate limiting and a production server.
