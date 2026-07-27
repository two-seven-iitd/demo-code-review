"""Simple Flask API for user management."""
from flask import Flask, request, jsonify
import sqlite3
import logging

app = Flask(__name__)
logger = logging.getLogger(__name__)

DB_PATH = "app.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/users", methods=["GET"])
def list_users():
    db = get_db()
    users = db.execute("SELECT id, name, email FROM users").fetchall()
    db.close()
    return jsonify([dict(u) for u in users])


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    db.close()
    if not user:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(user))


@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()
    name = data.get("name", "")
    email = data.get("email", "")
    db = get_db()
    db.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))
    db.commit()
    db.close()
    return jsonify({"status": "created"}), 201


if __name__ == "__main__":
    app.run(debug=False, port=5000)
