from flask import Flask, render_template, request, jsonify, session

import sqlite3

import os

app = Flask(__name__)

app.secret_key = "shift-secret-key"

ADMIN_PASSWORD = "shift2026"

SHIFT_OPEN = True

def get_db():

    return sqlite3.connect("shift.db")
def get_shift_open():

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT value FROM settings WHERE key='shift_open'"
    )

    row = cur.fetchone()

    conn.close()

    if row:
        return row[0] == "1"

    return True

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

    if not SHIFT_OPEN and not session.get("admin"):
        return "締切中", 403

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

    if not SHIFT_OPEN and not session.get("admin"):
        return "NG", 403

    data = request.json

    conn = get_db()
    cur = conn.cursor()

    cur.execute("DELETE FROM shifts WHERE id=?", (data["id"],))

    conn.commit()
    conn.close()

    return "OK"

@app.route("/admin_login", methods=["POST"])
def admin_login():
    data = request.json

    if data["password"] == ADMIN_PASSWORD:
        session["admin"] = True
        return jsonify({"success": True})

    return jsonify({"success": False})


@app.route("/admin_logout")
def admin_logout():
    session.pop("admin", None)
    return "OK"


@app.route("/is_admin")
def is_admin():
    return jsonify({
        "admin": session.get("admin", False)
    })
    
@app.route("/is_open")
def is_open():

    return jsonify({
        "open": SHIFT_OPEN
    })


@app.route("/toggle_shift", methods=["POST"])
def toggle_shift():

    global SHIFT_OPEN

    if not session.get("admin"):
        return "NG", 403

    SHIFT_OPEN = not SHIFT_OPEN
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "UPDATE settings SET value=? WHERE key='shift_open'",
        ("1" if SHIFT_OPEN else "0",)
    )

    conn.commit()
    conn.close()

    return jsonify({
            "open": SHIFT_OPEN
        })

@app.route("/update", methods=["POST"])
def update():

    if not SHIFT_OPEN and not session.get("admin"):
        return "NG", 403

    data = request.json

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        UPDATE shifts
        SET name=?, start=?, end=?
        WHERE id=?
    """, (
        data["name"],
        data["start"],
        data["end"],
        data["id"]
    ))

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

    cur.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )
    """)

    cur.execute("""
    INSERT OR IGNORE INTO settings
    (key, value)
    VALUES
    ('shift_open', '1')
    """)

    conn.commit()
    conn.close()
    SHIFT_OPEN = get_shift_open()
    app.run(host="0.0.0.0", port=5000)