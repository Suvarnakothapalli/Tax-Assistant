"""Authentication REST endpoints: register, login, logout, current user."""

from __future__ import annotations

import re

from flask import Blueprint, g, jsonify, request

from database.db import get_db
from database.models import create_user, get_profile, get_user_by_email
from services.auth_service import create_access_token, hash_password, require_auth, verify_password

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if len(name) < 2:
        return jsonify({"error": "Full name must be at least 2 characters."}), 400
    if not EMAIL_RE.match(email):
        return jsonify({"error": "Please provide a valid email address."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    db = get_db()
    if get_user_by_email(db, email):
        return jsonify({"error": "An account with this email already exists."}), 409

    pw_hash = hash_password(password)
    user = create_user(db, name=name, email=email, password_hash=pw_hash, is_demo=False)
    token = create_access_token(user["id"], user["email"])
    profile = get_profile(db, user["id"])
    return jsonify({"token": token, "user": user, "profile": profile}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    db = get_db()
    user_record = get_user_by_email(db, email)
    if not user_record or not verify_password(user_record["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    token = create_access_token(user_record["id"], user_record["email"])
    user = {
        "id": user_record["id"],
        "name": user_record["name"],
        "email": user_record["email"],
        "is_demo": user_record["is_demo"],
        "created_at": user_record["created_at"],
    }
    profile = get_profile(db, user["id"])
    return jsonify({"token": token, "user": user, "profile": profile}), 200


@auth_bp.post("/logout")
@require_auth
def logout():
    # Stateless JWT logout acknowledgment; frontend clears token cleanly.
    return jsonify({"message": "Logged out successfully."}), 200


@auth_bp.get("/me")
@require_auth
def me():
    profile = get_profile(get_db(), g.current_user["id"])
    return jsonify({"user": g.current_user, "profile": profile}), 200
