"""
REST API for the Elektra Android app.

All endpoints are under /api/v1/.
Authentication: JWT Bearer token via Authorization header.

Endpoints:
    POST /api/v1/auth/login           — returns JWT token
    POST /api/v1/auth/register        — creates new user
    GET  /api/v1/charging-points      — list all charging points
    GET  /api/v1/charging-points/<id> — single point with reliability stats
    POST /api/v1/feedback             — submit feedback for a point
    POST /api/v1/checkins             — start a check-in
    PUT  /api/v1/checkins/<id>        — end a check-in
    GET  /api/v1/checkins             — list user's check-ins
    POST /api/v1/reports              — submit inconsistency report
    GET  /api/v1/reports              — list user's reports
"""

import os
import jwt
import json
import sqlite3
import pandas as pd
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import Blueprint, request, jsonify
from flask_cors import CORS

from src.auth.credential_store import authenticate_user, get_user_by_username
from src.utils.db_helpers import (
    get_db_path, insert_feedback, validate_problem_type,
    get_point_feedback_stats
)

# ── Blueprint ──────────────────────────────────────────────────────────────────
api = Blueprint("api", __name__, url_prefix="/api/v1")

JWT_SECRET = os.environ.get("JWT_SECRET", "elektra-dev-secret-change-in-prod")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = 24 * 7  # 7 days


# ── Auth helpers ───────────────────────────────────────────────────────────────
def create_token(username: str, role: str) -> str:
    payload = {
        "sub": username,
        "role": role,
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRY_HOURS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def jwt_required(f):
    """Decorator — requires valid JWT Bearer token."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401
        token = auth[len("Bearer "):]
        payload = decode_token(token)
        if payload is None:
            return jsonify({"error": "Token expired or invalid"}), 401
        request.jwt_payload = payload
        return f(*args, **kwargs)
    return decorated


# ── Auth endpoints ─────────────────────────────────────────────────────────────
@api.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    user = authenticate_user(username, password)
    if user is None:
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_token(user["username"], user.get("role", "user"))
    return jsonify({
        "token": token,
        "username": user["username"],
        "role": user.get("role", "user"),
        "expiresIn": JWT_EXPIRY_HOURS * 3600,
    })


@api.route("/auth/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400
    if len(username) < 3:
        return jsonify({"error": "Username must be at least 3 characters"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    if get_user_by_username(username):
        return jsonify({"error": "Username already exists"}), 409

    import bcrypt
    from src.auth.credential_store import load_credentials, save_credentials
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    users = load_credentials()
    users.append({"username": username, "password_hash": password_hash, "role": "user", "active": True})
    save_credentials(users)

    token = create_token(username, "user")
    return jsonify({"token": token, "username": username, "role": "user"}), 201


# ── Charging points ────────────────────────────────────────────────────────────
def _load_points_from_csv():
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    csv_path = os.path.join(PROJECT_ROOT, "data", "coordinate_bases", "mock_coords_berlin.csv")
    df = pd.read_csv(csv_path)

    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    points = []

    for idx, row in df.iterrows():
        point_id = int(idx) + 1  # matches auto-increment in DB

        cursor.execute(
            "SELECT working_count, problem_count, last_feedback FROM points WHERE id = ?",
            (point_id,)
        )
        db_row = cursor.fetchone()
        working = db_row[0] if db_row else 0
        problems = db_row[1] if db_row else 0
        last_feedback = db_row[2] if db_row else None

        total = working + problems
        reliability = round(working / total, 2) if total > 0 else None

        points.append({
            "id": str(point_id),
            "name": str(row.get("location_name", f"Point {point_id}")),
            "address": str(row.get("address", "")),
            "latitude": float(row["latitude"]),
            "longitude": float(row["longitude"]),
            "connectorTypes": [str(row.get("connector_type", "Unknown"))],
            "powerKw": str(row.get("potency", "N/D")),
            "isAvailable": str(row.get("availability", "")).lower() == "available",
            "reliabilityScore": reliability,
            "totalCheckins": working + problems,
            "lastCheckinAt": last_feedback,
        })

    conn.close()
    return points


@api.route("/charging-points", methods=["GET"])
@jwt_required
def charging_points():
    try:
        connector = request.args.get("connector_type")
        points = _load_points_from_csv()
        if connector:
            points = [p for p in points if connector in p["connectorTypes"]]
        return jsonify({"points": points, "total": len(points)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@api.route("/charging-points/<point_id>", methods=["GET"])
@jwt_required
def charging_point_detail(point_id):
    try:
        points = _load_points_from_csv()
        point = next((p for p in points if p["id"] == point_id), None)
        if point is None:
            return jsonify({"error": "Not found"}), 404
        return jsonify(point)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Feedback ───────────────────────────────────────────────────────────────────
@api.route("/feedback", methods=["POST"])
@jwt_required
def submit_feedback():
    data = request.get_json(silent=True) or {}
    point_id = data.get("pointId")
    point_name = data.get("pointName", "")
    feedback_type = data.get("feedbackType")   # "working" | "problem"
    problem_type = data.get("problemType")
    comment = data.get("comment", "")

    if not point_id or not feedback_type:
        return jsonify({"error": "pointId and feedbackType are required"}), 400

    try:
        point_id_int = int(point_id)
    except (ValueError, TypeError):
        return jsonify({"error": "pointId must be a number"}), 400

    if feedback_type not in ("working", "problem"):
        return jsonify({"error": "feedbackType must be 'working' or 'problem'"}), 400

    if feedback_type == "problem":
        if not problem_type:
            return jsonify({"error": "problemType is required when feedbackType is 'problem'"}), 400
        if not validate_problem_type(problem_type):
            return jsonify({"error": "Invalid problemType"}), 400
    else:
        problem_type = None

    username = request.jwt_payload["sub"]
    insert_feedback(point_id_int, username, feedback_type, problem_type)

    return jsonify({"success": True, "message": f"Feedback recorded for {point_name}"}), 201


# ── Check-ins ──────────────────────────────────────────────────────────────────
def _get_checkin_conn():
    conn = sqlite3.connect(get_db_path())
    conn.execute("""
        CREATE TABLE IF NOT EXISTS checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            point_id TEXT NOT NULL,
            point_name TEXT NOT NULL,
            point_address TEXT,
            started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            ended_at DATETIME,
            notes TEXT
        )
    """)
    conn.commit()
    return conn


@api.route("/checkins", methods=["POST"])
@jwt_required
def start_checkin():
    data = request.get_json(silent=True) or {}
    point_id = data.get("pointId")
    point_name = data.get("pointName", "")
    point_address = data.get("pointAddress", "")

    if not point_id:
        return jsonify({"error": "pointId is required"}), 400

    username = request.jwt_payload["sub"]
    conn = _get_checkin_conn()
    cursor = conn.cursor()

    # Only one active session per user
    cursor.execute(
        "SELECT id FROM checkins WHERE username = ? AND ended_at IS NULL", (username,)
    )
    if cursor.fetchone():
        conn.close()
        return jsonify({"error": "You already have an active check-in"}), 409

    cursor.execute(
        "INSERT INTO checkins (username, point_id, point_name, point_address) VALUES (?, ?, ?, ?)",
        (username, point_id, point_name, point_address)
    )
    conn.commit()
    checkin_id = cursor.lastrowid
    conn.close()

    return jsonify({"id": checkin_id, "pointId": point_id, "startedAt": datetime.now(timezone.utc).isoformat()}), 201


@api.route("/checkins/<int:checkin_id>", methods=["PUT"])
@jwt_required
def end_checkin(checkin_id):
    data = request.get_json(silent=True) or {}
    notes = data.get("notes", "")
    username = request.jwt_payload["sub"]

    conn = _get_checkin_conn()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE checkins SET ended_at = CURRENT_TIMESTAMP, notes = ? WHERE id = ? AND username = ?",
        (notes, checkin_id, username)
    )
    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Check-in not found or not yours"}), 404

    conn.commit()
    conn.close()
    return jsonify({"success": True, "endedAt": datetime.now(timezone.utc).isoformat()})


@api.route("/checkins", methods=["GET"])
@jwt_required
def list_checkins():
    username = request.jwt_payload["sub"]
    conn = _get_checkin_conn()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, point_id, point_name, point_address, started_at, ended_at, notes FROM checkins WHERE username = ? ORDER BY started_at DESC",
        (username,)
    )
    rows = cursor.fetchall()
    conn.close()

    checkins = [
        {"id": r[0], "pointId": r[1], "pointName": r[2], "pointAddress": r[3],
         "startedAt": r[4], "endedAt": r[5], "notes": r[6]}
        for r in rows
    ]
    return jsonify({"checkins": checkins, "total": len(checkins)})


# ── Reports ────────────────────────────────────────────────────────────────────
def _get_report_conn():
    conn = sqlite3.connect(get_db_path())
    conn.execute("""
        CREATE TABLE IF NOT EXISTS inconsistency_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            point_id TEXT NOT NULL,
            point_name TEXT NOT NULL,
            type TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'pending',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    return conn


@api.route("/reports", methods=["POST"])
@jwt_required
def submit_report():
    data = request.get_json(silent=True) or {}
    point_id = data.get("pointId")
    point_name = data.get("pointName", "")
    report_type = data.get("type")
    description = data.get("description", "")

    if not point_id or not report_type:
        return jsonify({"error": "pointId and type are required"}), 400

    username = request.jwt_payload["sub"]
    conn = _get_report_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO inconsistency_reports (username, point_id, point_name, type, description) VALUES (?, ?, ?, ?, ?)",
        (username, point_id, point_name, report_type, description)
    )
    conn.commit()
    report_id = cursor.lastrowid
    conn.close()

    return jsonify({"id": report_id, "status": "pending"}), 201


@api.route("/reports", methods=["GET"])
@jwt_required
def list_reports():
    username = request.jwt_payload["sub"]
    conn = _get_report_conn()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, point_id, point_name, type, description, status, created_at FROM inconsistency_reports WHERE username = ? ORDER BY created_at DESC",
        (username,)
    )
    rows = cursor.fetchall()
    conn.close()

    reports = [
        {"id": r[0], "pointId": r[1], "pointName": r[2], "type": r[3],
         "description": r[4], "status": r[5], "createdAt": r[6]}
        for r in rows
    ]
    return jsonify({"reports": reports, "total": len(reports)})
