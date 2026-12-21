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
app.config.update(SECRET_KEY=os.getenv('SECRET_KEY') if os.getenv('SECRET_KEY') not in (None, '', 'replace-with-random-secret') else secrets.token_hex(32), MAX_CONTENT_LENGTH=8*1024*1024, SESSION_COOKIE_SECURE=os.getenv('COOKIE_SECURE')=='1', SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', UPLOADS=ROOT/'uploads')

from db import db, close, query, write
app.teardown_appcontext(close)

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
    counts=[query(q,(uid(),), one=True)['total'] for q in ['SELECT count(*) AS total FROM tasks WHERE user_id=%s AND completed=0','SELECT count(*) AS total FROM tasks WHERE user_id=%s AND completed=1','SELECT count(*) AS total FROM posts WHERE user_id=%s','SELECT count(*) AS total FROM notes WHERE user_id=%s']]
    return render_template('dashboard.html',counts=counts)
def valid_task(title):
    try:
        if request.form['due']: date.fromisoformat(request.form['due'])
        if not 1<=len(title)<=200 or request.form['category'] not in ('Academic','Personal','Deadline'): raise ValueError()
        return True
    except ValueError:
        flash('Enter a valid title, category and date.'); return False

@app.route('/tasks',methods=['GET','POST'])
@login_required
def tasks():
    if request.method=='POST':
        title=request.form['title'].strip()
        if valid_task(title): write('INSERT INTO tasks(user_id,title,category,due) VALUES(%s,%s,%s,%s)',(uid(),title,request.form['category'],request.form['due'] or None))
        return redirect(url_for('tasks'))
    return render_template('tasks.html',tasks=query('SELECT * FROM tasks WHERE user_id=%s ORDER BY completed,id DESC',(uid(),)))
@app.route('/tasks/<int:id>/edit',methods=['GET','POST'])
@login_required
def edit_task(id):
    task=owned('tasks',id)
    if request.method=='POST':
        if valid_task(request.form['title'].strip()): write('UPDATE tasks SET title=%s,category=%s,due=%s WHERE id=%s',(request.form['title'].strip(),request.form['category'],request.form['due'] or None,id))
        return redirect(url_for('tasks'))
    return render_template('edit_task.html',task=task)
@app.post('/tasks/<int:id>/<action>')
@login_required
def task_action(id,action):
    owned('tasks',id)
    if action=='toggle': write('UPDATE tasks SET completed=1-completed WHERE id=%s',(id,))
    elif action=='delete': write('DELETE FROM tasks WHERE id=%s',(id,))
    else: abort(404)
    return redirect(url_for('tasks'))
@app.route('/blogs',methods=['GET','POST'])
@login_required
def blogs():
    if request.method=='POST':
        if 1<=len(request.form['title'].strip())<=200 and 1<=len(request.form['body'].strip())<=20000: write('INSERT INTO posts(user_id,title,body) VALUES(%s,%s,%s)',(uid(),request.form['title'].strip(),request.form['body'].strip()))
        else: flash('Enter a title (1–200 characters) and body (1–20,000 characters).')
        return redirect(url_for('blogs'))
    return render_template('blogs.html',posts=query('SELECT posts.*,users.name FROM posts JOIN users ON users.id=posts.user_id ORDER BY posts.id DESC'))
@app.get('/blogs/<int:id>')
@login_required
def blog_detail(id):
    post=query('SELECT posts.*,users.name FROM posts JOIN users ON users.id=posts.user_id WHERE posts.id=%s',(id,), one=True)
    if not post: abort(404)
    comments=query('SELECT comments.*,users.name FROM comments JOIN users ON users.id=comments.user_id WHERE post_id=%s',(id,))
    likes=query('SELECT user_id FROM likes WHERE post_id=%s',(id,))
    return render_template('blog_detail.html',post=post,comments=comments,likes=len(likes),liked=any(x['user_id']==uid() for x in likes))
@app.route('/blogs/<int:id>/edit', methods=['GET','POST'])
@login_required
def edit_blog(id):
    post = owned('posts', id)
    if request.method == 'POST':
        title = request.form.get('title','').strip()
        body = request.form.get('body','').strip()
        if 1 <= len(title) <= 200 and 1 <= len(body) <= 20000:
            write('UPDATE posts SET title=%s,body=%s WHERE id=%s AND user_id=%s',(title,body,id,uid()))
            flash('Post updated.')
            return redirect(url_for('blog_detail',id=id))
        flash('Enter a valid title and body.')
        post.update(title=title,body=body)
    return render_template('edit_blog.html',post=post)

@app.post('/blogs/<int:id>/<action>')
@login_required
def blog_action(id,action):
    if not query('SELECT id FROM posts WHERE id=%s',(id,), one=True): abort(404)
    if action=='comment' and 1<=len(request.form['body'].strip())<=2000: write('INSERT INTO comments(post_id,user_id,body) VALUES(%s,%s,%s)',(id,uid(),request.form['body'].strip()))
    elif action=='comment': flash('Enter a comment of 1–2,000 characters.')
    elif action=='like':
        if query('SELECT 1 FROM likes WHERE post_id=%s AND user_id=%s',(id,uid()), one=True): write('DELETE FROM likes WHERE post_id=%s AND user_id=%s',(id,uid()))
        else: write('INSERT IGNORE INTO likes VALUES(%s,%s)',(id,uid()))
    elif action=='delete':
        owned('posts',id); write('DELETE FROM posts WHERE id=%s',(id,)); return redirect(url_for('blogs'))
    else: abort(404)
    return redirect(url_for('blog_detail',id=id))
@app.route('/notes',methods=['GET','POST'])
@login_required
def notes():
    if request.method=='POST':
        file=request.files.get('image'); title=request.form['title'].strip()
        saved = None
        try:
            if not file or not 1<=len(title)<=200 or len(request.form['subject'])>120: raise ValueError()
            with Image.open(file.stream) as im:
                if im.format not in ('PNG','JPEG','WEBP') or im.width*im.height>20000000: raise ValueError()
                filename=uuid.uuid4().hex+'.png'
                saved=Path(app.config['UPLOADS'])/filename
                im.convert('RGB').save(saved)
            write('INSERT INTO notes(user_id,title,subject,filename) VALUES(%s,%s,%s,%s)',(uid(),title,request.form['subject'],filename))
        except (ValueError,OSError,Image.DecompressionBombError):
            if saved: saved.unlink(missing_ok=True)
            flash('Upload a valid PNG, JPEG or WebP image under 8 MB.')
        except mysql.connector.Error:
            if saved: saved.unlink(missing_ok=True)
            raise
        return redirect(url_for('notes'))
    return render_template('notes.html',notes=query('SELECT * FROM notes WHERE user_id=%s ORDER BY id DESC',(uid(),)))
@app.get('/notes/<int:id>/image')
@login_required
def note_image(id):
    note=owned('notes',id); return send_from_directory(app.config['UPLOADS'],note['filename'],as_attachment=request.args.get('download')=='1')
@app.post('/notes/<int:id>/delete')
@login_required
def delete_note(id):
    note=owned('notes',id); write('DELETE FROM notes WHERE id=%s',(id,)); (Path(app.config['UPLOADS'])/note['filename']).unlink(missing_ok=True); return redirect(url_for('notes'))
@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(405)
@app.errorhandler(413)
def http_error(error):
    messages = {400:'Invalid request. Refresh the page and try again.',404:'Page or item not found.',405:'This action is not allowed.',413:'Upload exceeds the 8 MB request limit.'}
    return render_template('errors.html',code=error.code,message=messages[error.code]),error.code

@app.errorhandler(mysql.connector.Error)
def database_error(error):
    app.logger.error('Database operation failed: %s',type(error).__name__)
    return render_template('errors.html',code=503,message='Database unavailable. Check MySQL and your configuration.'),503

if __name__=='__main__': app.run(host='0.0.0.0',port=5000)
