from flask import Flask, render_template, request, jsonify

import sqlite3

import os

app = Flask(__name__)

def get_db():

    return sqlite3.connect("shift.db")

@app.route("/")

def index():

    return render_template("index.html")

@app.route("/events")

def events():

    conn = get_db()

    cur = conn.cursor()

    cur.execute("SELECT id, name, start, end FROM shifts")

    rows = cur.fetchall()

    conn.close()

    return jsonify([

        {

            "id": r[0],

            # 時間も含めて表示（安全版）

            "title": f"{r[1]} {r[2].split('T')[1][:5]}-{r[3].split('T')[1][:5]}",

            "start": r[2],

            "end": r[3]

        }

        for r in rows

    ])

@app.route("/add", methods=["POST"])

def add():

    data = request.json

    conn = get_db()

    cur = conn.cursor()

    cur.execute(

        "INSERT INTO shifts (name, start, end) VALUES (?, ?, ?)",

        (data["name"], data["start"], data["end"])

    )

    conn.commit()

    conn.close()

    return "OK"

@app.route("/delete", methods=["POST"])

def delete():

    data = request.json

    conn = get_db()

    cur = conn.cursor()

    cur.execute("DELETE FROM shifts WHERE id=?", (data["id"],))

    conn.commit()

    conn.close()

    return "OK"

if __name__ == "__main__":

    conn = sqlite3.connect("shift.db")

    cur = conn.cursor()

    cur.execute("""

    CREATE TABLE IF NOT EXISTS shifts (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT,

        start TEXT,

        end TEXT

    )

    """)

    conn.commit()

    conn.close()

    app.run(host="0.0.0.0", port=5000)
 