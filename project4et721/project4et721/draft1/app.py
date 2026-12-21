import os, secrets, uuid
import mysql.connector
from mysql.connector import IntegrityError
from dotenv import load_dotenv
from datetime import date

from pathlib import Path
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, g, abort, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from PIL import Image
app = Flask(__name__)
ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
app.config.update(SECRET_KEY=os.getenv('SECRET_KEY') or secrets.token_hex(32), MAX_CONTENT_LENGTH=8*1024*1024, SESSION_COOKIE_SECURE=os.getenv('COOKIE_SECURE')=='1', SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', UPLOADS=ROOT/'uploads')

def db():
    if 'db' not in g:
        g.db = mysql.connector.connect(host=os.getenv('DB_HOST','127.0.0.1'), port=int(os.getenv('DB_PORT','3307')), user=os.getenv('DB_USER','studyspace_draft'), password=os.getenv('DB_PASSWORD',''), database=os.getenv('DB_NAME','studyspace_draft'), autocommit=True)
    return g.db

@app.teardown_appcontext
def close(error):
    if 'db' in g: g.db.close()

def query(sql, args=(), one=False):
    with db().cursor(dictionary=True, buffered=True) as cursor:
        cursor.execute(sql, args)
        return cursor.fetchone() if one else cursor.fetchall()

Path(app.config['UPLOADS']).mkdir(exist_ok=True)

@app.before_request
def csrf():
    session.setdefault('csrf', secrets.token_hex(24))
    if request.method=='POST' and not secrets.compare_digest(request.form.get('csrf',''),session['csrf']): abort(400)
def login_required(fn):
    @wraps(fn)
    def wrapped(*a,**kw):
        if not session.get('uid'): return redirect(url_for('login'))
        return fn(*a,**kw)
    return wrapped
def uid(): return session['uid']
def write(sql,args=()):
    with db().cursor() as cursor:
        cursor.execute(sql,args)
def owned(table,id):
    row=query(f'SELECT * FROM {table} WHERE id=%s AND user_id=%s',(id,uid()), one=True)
    if not row: abort(404)
    return row
@app.route('/signup',methods=['GET','POST'])
def signup():
    if request.method=='POST':
        name=request.form['name'].strip(); email=request.form['email'].strip().lower(); password=request.form['password']
        if not name or len(name)>120 or '@' not in email or len(email)>254 or not 8<=len(password)<=128: flash('Enter a name, valid email and password of at least 8 characters.')
        else:
            try:
                write('INSERT INTO users(name,email,password) VALUES(%s,%s,%s)',(name,email,generate_password_hash(password))); flash('Account created. Sign in.'); return redirect(url_for('login'))
            except IntegrityError: flash('Email already registered.')
    return render_template('auth.html',signup=True)
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        user=query('SELECT * FROM users WHERE email=%s',(request.form['email'].strip().lower(),), one=True)
        if user and check_password_hash(user['password'],request.form['password']):
            session.clear(); session.update(uid=user['id'],name=user['name']); return redirect(url_for('dashboard'))
        flash('Incorrect email or password.')
    return render_template('auth.html',signup=False)
@app.post('/logout')
def logout(): session.clear(); return redirect(url_for('login'))
@app.get('/')
@login_required
def dashboard():
    return render_template('welcome.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
