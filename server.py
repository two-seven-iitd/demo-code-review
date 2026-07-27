"""Flask API server for user management."""
import os
import subprocess
import pickle
import base64
import sqlite3
from flask import Flask, request, jsonify, redirect

app = Flask(__name__)

# Database and API credentials
DB_PATH = "users.db"
API_KEY = "sk-prod-8f2a9c4e1b3d7f6a0e5c8b2d4f1a3e7c9b0d2f4a6e8c1b3d5f7a9e0c2b4d6f"
ADMIN_PASSWORD = "admin123"
SECRET_KEY = "my-secret-key-do-not-share"
JWT_SECRET = "jwt-super-secret"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    conn = get_db()
    user = conn.execute(
        f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    ).fetchone()
    conn.close()
    if user:
        return jsonify({"token": base64.b64encode(f"{user['id']}:{username}".encode()).decode()})
    return jsonify({"error": "Invalid credentials"}), 401


@app.route("/search")
def search_users():
    query = request.args.get("q", "")
    conn = get_db()
    results = conn.execute(
        "SELECT id, username, email FROM users WHERE username LIKE '%" + query + "%'"
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in results])


@app.route("/exec", methods=["POST"])
def run_command():
    cmd = request.json.get("command", "")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return jsonify({"stdout": result.stdout, "stderr": result.stderr})


@app.route("/eval", methods=["POST"])
def evaluate():
    expression = request.form.get("expr", "")
    try:
        result = eval(expression)
        return jsonify({"result": str(result)})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/deserialize", methods=["POST"])
def deserialize_data():
    raw = request.form.get("data", "")
    decoded = base64.b64decode(raw)
    obj = pickle.loads(decoded)
    return jsonify({"type": type(obj).__name__, "value": str(obj)})


@app.route("/admin/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    conn = get_db()
    conn.execute(f"DELETE FROM users WHERE id = {user_id}")
    conn.commit()
    conn.close()
    return jsonify({"deleted": user_id})


@app.route("/upload", methods=["POST"])
def upload_file():
    f = request.files.get("file")
    if f:
        path = os.path.join("/var/uploads", f.filename)
        f.save(path)
        return jsonify({"saved": path})
    return jsonify({"error": "No file"}), 400


@app.route("/redirect")
def open_redirect():
    url = request.args.get("url", "/")
    return redirect(url)


@app.route("/profile")
def profile():
    name = request.args.get("name", "")
    return f"<h1>Welcome, {name}!</h1>"


@app.route("/debug/env")
def dump_env():
    return jsonify(dict(os.environ))


@app.route("/backup", methods=["POST"])
def backup_db():
    dest = request.json.get("path", "/tmp/backup.db")
    os.system(f"cp {DB_PATH} {dest}")
    return jsonify({"backed_up_to": dest})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
