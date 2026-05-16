import json
import re
from datetime import date, time

from flask import jsonify

EMAIL_RE = re.compile(
    r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
)


VALID_CATEGORIES = {
    "debut",
    "christening",
    "wedding",
    "birthday",
    "anniversary",
    "reunion",
    "solo",
}


def ok(data=None, message=None, status=200):

    body = {"success": True}

    if message:
        body["message"] = message

    if data is not None:
        body["data"] = data

    return jsonify(body), status


def error(message, status=400, details=None):

    body = {
        "success": False,
        "error": message,
        "code": status,
    }

    if details:
        body["details"] = details

    return jsonify(body), status

def serialize_booking(row):
    return {
        "id": row["id"],
        "user_id": row["user_id"],
        "package_id": row["package_id"],
        "event_date": row["event_date"],
        "event_time": row["event_time"],
        "event_location": row["event_location"],
        "event_details": row["event_details"],
        "guest_count": row["guest_count"],
        "status": row["status"],
        "total_amount": row["total_amount"],
        "created_at": row["created_at"],
    }
def serialize_user(row):

    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "created_at": row["created_at"],
    }


def not_found(resource="Resource"):
    return error(f"{resource} not found.", 404)


def serialize_package(row):

    try:
        features = json.loads(row["features"])

    except Exception:
        features = []

    return {
        "id": row["id"],
        "name": row["name"],
        "category": row["category"],
        "price": row["price"],
        "duration": row["duration"],
        "description": row["description"],
        "features": features,
        "emoji": row["emoji"],
        "is_popular": bool(row["is_popular"]),
    }


def validate_email(email):

    if not email:
        return "Email is required."

    if not EMAIL_RE.match(email):
        return "Invalid email address."

    return None


def validate_password(password):

    if not password:
        return "Password is required."

    if len(password) < 6:
        return "Password must be at least 6 characters."

    return None


def validate_date(value):

    try:
        d = date.fromisoformat(value)

    except Exception:
        return "Invalid date format."

    if d < date.today():
        return "Date must be in the future."

    return None


def validate_time(value):

    try:
        time.fromisoformat(value)

    except Exception:
        return "Invalid time format."

    return None


def collect_errors(**kwargs):

    return [
        value
        for value in kwargs.values()
        if value
    ]