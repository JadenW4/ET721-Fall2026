"""Initialize missing tables on an existing configured MySQL database."""
from pathlib import Path
from app import app
from db import db

with app.app_context():
    with db().cursor() as cursor:
        for statement in (Path(__file__).parent / 'setup_db.sql').read_text().split(';'):
            statement = statement.strip()
            if statement and not statement.upper().startswith(('CREATE DATABASE','USE ')):
                cursor.execute(statement)
        cursor.execute('SHOW TABLES')
        print('Tables:', ', '.join(row[0] for row in cursor.fetchall()))
