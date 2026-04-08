from flask import Flask, request, jsonify
from flask_cors import CORS
import re
import sqlite3

app = Flask(__name__)
CORS(app)

# ---------------- DATABASE SETUP ----------------
def init_db():
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- SIGNUP ----------------
@app.route('/signup', methods=['POST'])
def signup():
    data = request.json
    username = data['username']
    password = data['password']

    conn = sqlite3.connect("users.db")
    cur = conn.cursor()

    try:
        cur.execute("INSERT INTO users(username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return jsonify({"message": "Signup successful"})
    except:
        return jsonify({"message": "User already exists"})
    finally:
        conn.close()

# ---------------- LOGIN ----------------
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data['username']
    password = data['password']

    conn = sqlite3.connect("users.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = cur.fetchone()

    conn.close()

    if user:
        return jsonify({"message": "Login success"})
    else:
        return jsonify({"message": "Invalid credentials"})

# ---------------- SCAN RESUME ----------------
@app.route('/scan', methods=['POST'])
def scan():
    data = request.json
    text = data['text']

    emails = re.findall(r'\S+@\S+\.\S+', text)
    phones = re.findall(r'\d{10}', text)

    score = 100 - (len(emails)*15 + len(phones)*15)
    score = max(score, 0)

    return jsonify({
        "emails": emails,
        "phones": phones,
        "score": score
    })

# ---------------- RUN SERVER ----------------
import os
if __name__ == '__main__':
    app.run(host="0.0.0",port=int(os.environ.get("PORT",10000)))