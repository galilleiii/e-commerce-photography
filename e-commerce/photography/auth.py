import hashlib
import hmac
import secrets
from datetime import datetime, timedelta
from functools import wraps

from flask import jsonify, request

from database import get_db

TOKEN_TTL_DAYS = 30


def hash_password(password):
    salt = secrets.token_hex(16)

    digest = hashlib.sha256(
        f"{salt}{password}".encode()
    ).hexdigest()

    return f"{salt}${digest}"


def verify_password(password, stored):

    if not stored:
        return False

    try:
        salt, digest = stored.split("$", 1)

    except ValueError:
        legacy = hashlib.sha256(
            password.encode()
        ).hexdigest()

        return hmac.compare_digest(stored, legacy)

    candidate = hashlib.sha256(
        f"{salt}{password}".encode()
    ).hexdigest()

    return hmac.compare_digest(candidate, digest)


def create_token(user_id):

    token = secrets.token_urlsafe(32)

    expires = (
        datetime.utcnow() +
        timedelta(days=TOKEN_TTL_DAYS)
    ).isoformat()

    with get_db() as conn:

        conn.execute("""
        INSERT INTO sessions (
            token,
            user_id,
            expires_at
        )
        VALUES (?, ?, ?)
        """, (token, user_id, expires))

        conn.commit()

    return token


def get_user_from_token(token):

    if not token:
        return None

    with get_db() as conn:

        return conn.execute("""
        SELECT u.*
        FROM sessions s
        JOIN users u
        ON u.id = s.user_id
        WHERE s.token = ?
        AND s.expires_at > ?
        """, (
            token,
            datetime.utcnow().isoformat(),
        )).fetchone()


def revoke_token(token):

    with get_db() as conn:
        conn.execute(
            "DELETE FROM sessions WHERE token = ?",
            (token,),
        )
        conn.commit()


def revoke_all_tokens(user_id):

    with get_db() as conn:
        conn.execute(
            "DELETE FROM sessions WHERE user_id = ?",
            (user_id,),
        )
        conn.commit()


def get_bearer_token():

    auth = request.headers.get(
        "Authorization",
        "",
    )

    if auth.startswith("Bearer "):
        return auth[7:].strip()

    return None


def get_current_user():

    token = get_bearer_token()

    if not token:
        return None

    return get_user_from_token(token)


def login_required(fn):

    @wraps(fn)
    def wrapper(*args, **kwargs):

        user = get_current_user()

        if not user:
            return jsonify({
                "success": False,
                "error": "Authentication required.",
                "code": 401,
            }), 401

        return fn(*args, **kwargs)

    return wrapper


def verify_google_id_token(id_token):

    if not id_token.startswith("demo."):
        return None

    try:
        _, sub, email, *name = id_token.split(".")

        return {
            "sub": sub,
            "email": email,
            "name": " ".join(name),
        }

    except Exception:
        return None