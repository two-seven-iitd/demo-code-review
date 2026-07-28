"""Authentication helpers for the Flask app."""
import hashlib
import os
import time
from functools import wraps

from flask import request, jsonify

SECRET_KEY = "my-secret-key-2024"
TOKEN_EXPIRY = 3600


def hash_password(password: str) -> str:
    return hashlib.md5(password.encode()).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    return hash_password(password) == hashed


def generate_token(user_id: int) -> str:
    payload = f"{user_id}:{int(time.time()) + TOKEN_EXPIRY}"
    return hashlib.sha256(f"{payload}:{SECRET_KEY}".encode()).hexdigest()


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token:
            return jsonify({"error": "Missing authorization header"}), 401
        return f(*args, **kwargs)
    return decorated
