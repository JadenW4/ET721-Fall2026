import os
import sqlite3
from pathlib import Path
from uuid import uuid4
from flask import Flask, render_template, request, jsonify, url_for
from werkzeug.utils import secure_filename
from PIL import Image, UnidentifiedImageError

app = Flask(__name__)
BASE = Path(__file__).resolve().parent
app.config['UPLOAD_FOLDER'] = BASE / 'static' / 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['DATABASE'] = BASE / 'images.db'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
FORMATS = {'png': 'PNG', 'jpg': 'JPEG', 'jpeg': 'JPEG', 'gif': 'GIF'}
app.config['UPLOAD_FOLDER'].mkdir(parents=True, exist_ok=True)


def get_db_connection():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db_connection() as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS images (id INTEGER PRIMARY KEY, filename TEXT UNIQUE NOT NULL, original_name TEXT NOT NULL)')


init_db()


@app.route('/')
def index():
    return render_template('index.html')


@app.get('/images')
def images():
    with get_db_connection() as conn:
        rows = conn.execute('SELECT * FROM images ORDER BY id DESC').fetchall()
    return jsonify([{'id': row['id'], 'name': row['original_name'], 'url': url_for('static', filename='uploads/' + row['filename'])} for row in rows])


@app.post('/upload')
def upload():
    image = request.files.get('image')
    if not image or not image.filename:
        return jsonify(message='Please select an image.'), 400
    name = secure_filename(image.filename)
    extension = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
    if extension not in ALLOWED_EXTENSIONS:
        return jsonify(message='Choose a PNG, JPG, JPEG or GIF image.'), 400
    try:
        with Image.open(image.stream) as picture:
            if picture.format != FORMATS[extension]:
                return jsonify(message='Image format does not match its extension.'), 400
            picture.verify()
        image.stream.seek(0)
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, SyntaxError):
        return jsonify(message='Invalid image file.'), 400
    filename = f'{uuid4().hex}.{extension}'
    path = app.config['UPLOAD_FOLDER'] / filename
    try:
        image.save(path)
        with get_db_connection() as conn:
            conn.execute('INSERT INTO images (filename, original_name) VALUES (?, ?)', (filename, name))
    except (OSError, sqlite3.Error):
        path.unlink(missing_ok=True)
        return jsonify(message='Unable to save image.'), 500
    return jsonify(message='Image uploaded successfully.'), 201


@app.delete('/delete/<int:image_id>')
def delete(image_id):
    with get_db_connection() as conn:
        row = conn.execute('SELECT filename FROM images WHERE id = ?', (image_id,)).fetchone()
        if row is None:
            return jsonify(message='Image not found.'), 404
        try:
            (app.config['UPLOAD_FOLDER'] / row['filename']).unlink(missing_ok=True)
            conn.execute('DELETE FROM images WHERE id = ?', (image_id,))
        except OSError:
            return jsonify(message='Unable to delete image.'), 500
    return jsonify(message='Image deleted successfully.')


@app.errorhandler(413)
def too_large(error):
    return jsonify(message='Upload exceeds the 16 MB request limit.'), 413


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
