import os
import mysql.connector
from flask import g

def db():
    if 'db' not in g:
        g.db = mysql.connector.connect(host=os.getenv('DB_HOST','127.0.0.1'), port=int(os.getenv('DB_PORT','3306')), user=os.getenv('DB_USER','studyspace'), password=os.getenv('DB_PASSWORD',''), database=os.getenv('DB_NAME','studyspace'), autocommit=True)
    return g.db

def close(error):
    connection = g.pop('db', None)
    if connection is not None: connection.close()

def query(sql, args=(), one=False):
    with db().cursor(dictionary=True, buffered=True) as cursor:
        cursor.execute(sql, args)
        return cursor.fetchone() if one else cursor.fetchall()

def write(sql,args=()):
    with db().cursor() as cursor:
        cursor.execute(sql,args)
