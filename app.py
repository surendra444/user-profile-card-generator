from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)
DATABASE = "notes.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/add_note", methods=["POST"])
def add_note():
    data = request.get_json(silent=True) or {}
    note = data.get("note", "").strip()

    if not note:
        return jsonify({"error": "Note cannot be empty"}), 400

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO notes (content) VALUES (?)", (note,)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Note saved successfully"}), 201


@app.route("/get_notes", methods=["GET"])
def get_notes():
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT id, content FROM notes ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return jsonify([
        {"id": row["id"], "content": row["content"]}
        for row in rows
    ])


if __name__ == "__main__":
    init_db()
    app.run(debug=True)