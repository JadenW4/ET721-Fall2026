from flask import Flask, render_template, request, redirect, url_for, session, abort
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import secrets
import os
from pathlib import Path

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')
DB = Path(__file__).with_name('database.db')

with sqlite3.connect(DB) as db:
    db.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL)')

@app.before_request
def protect_forms():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_hex(32)
    if request.method == 'POST' and not secrets.compare_digest(request.form.get('csrf', ''), session['csrf']):
        abort(400)

@app.route('/', methods=['GET', 'POST'])
def login():
    error = ''
    if request.method == 'POST':
        username = request.form.get('username', '').strip().lower()
        password = request.form.get('password', '')
        with sqlite3.connect(DB) as db:
            user = db.execute('SELECT id, username, password FROM users WHERE username = ?', (username,)).fetchone()
        if user and check_password_hash(user[2], password):
            session.clear()
            session['username'] = user[1]
            return redirect(url_for('welcome'))
        error = 'Incorrect username or password.'
    return render_template('login.html', error=error)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    error = ''
    if request.method == 'POST':
        username = request.form.get('username', '').strip().lower()
        password = request.form.get('password', '')
        if not username or len(username) > 50 or not 8 <= len(password) <= 128:
            error = 'Enter a username and a password of 8–128 characters.'
        else:
            try:
                with sqlite3.connect(DB) as db:
                    db.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, generate_password_hash(password)))
                return redirect(url_for('login', registered=1))
            except sqlite3.IntegrityError:
                error = 'Username already exists.'
    return render_template('signup.html', error=error)

@app.route('/welcome')
def welcome():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('welcome.html')

@app.post('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
