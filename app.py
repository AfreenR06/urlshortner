from flask import Flask, request, redirect, render_template, jsonify
import sqlite3
import string
import random

app = Flask(__name__)

#DATABASE SETUP 
def init_db():
    conn = sqlite3.connect('urls.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            long_url TEXT NOT NULL,
            short_code TEXT UNIQUE NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

#GENERATE SHORT CODE
def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

#HOME PAGE
@app.route('/')
def home():
    return render_template('index.html')

#CREATE SHORT URL
@app.route('/shorten', methods=['POST'])
def shorten():
    long_url = request.form['url']

    conn = sqlite3.connect('urls.db')
    cursor = conn.cursor()

    # Generate unique code
    short_code = generate_code()
    cursor.execute("SELECT * FROM urls WHERE short_code=?", (short_code,))
    while cursor.fetchone():
        short_code = generate_code()

    cursor.execute(
        "INSERT INTO urls (long_url, short_code) VALUES (?, ?)",
        (long_url, short_code)
    )
    conn.commit()
    conn.close()

    short_url = request.host_url + short_code
    return render_template('index.html', short_url=short_url)

# ---------- REDIRECT ----------
@app.route('/<short_code>')
def redirect_url(short_code):
    conn = sqlite3.connect('urls.db')
    cursor = conn.cursor()

    cursor.execute("SELECT long_url FROM urls WHERE short_code=?", (short_code,))
    result = cursor.fetchone()
    conn.close()

    if result:
        return redirect(result[0])
    return "URL not found", 404

# ---------- API ENDPOINT ----------
@app.route('/api/shorten', methods=['POST'])
def api_shorten():
    data = request.get_json()
    long_url = data.get("url")

    conn = sqlite3.connect('urls.db')
    cursor = conn.cursor()

    short_code = generate_code()
    cursor.execute("INSERT INTO urls (long_url, short_code) VALUES (?, ?)",
                   (long_url, short_code))
    conn.commit()
    conn.close()

    return jsonify({
        "short_url": request.host_url + short_code
    })

# ---------- RUN ----------
if __name__ == '__main__':
    app.run(debug=True) 