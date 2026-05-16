from flask import Blueprint, request

from database import get_db
from auth import (
    create_token,
    get_bearer_token,
    get_current_user,
    hash_password,
    login_required,
    revoke_token,
    verify_google_id_token,
    verify_password,
)

from utils import (
    collect_errors,
    error,
    ok,
    serialize_user,
    validate_email,
    validate_password,
)

auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/api/auth",
)

# SIGNUP

@auth_bp.post("/signup")
def signup():

    body = request.get_json(silent=True) or {}

    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    confirm_password = body.get("confirm_password") or ""

    errors = collect_errors(
        name=None if name else "Name is required.",
        email=validate_email(email),
        password=validate_password(password),
    )

    if not isinstance(errors, dict):
        errors = {}

    error("msg", 422, errors)

    if errors:
        return error("Validation failed.", 422, errors)

    try:
        with get_db() as conn:

            existing_user = conn.execute(
                "SELECT id FROM users WHERE email = ?",
                (email,),
            ).fetchone()

            if existing_user:
                return error("Email already registered.", 409)

            password_hash = hash_password(password)

            cursor = conn.execute(
                """
                INSERT INTO users (name, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (name, email, password_hash),
            )

            conn.commit()

            user = conn.execute(
                "SELECT * FROM users WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()

    except Exception as e:
        return error(f"Failed to create account: {str(e)}", 500)

    token = create_token(user["id"])

    return ok(
        {
            "user": serialize_user(user),
            "token": token,
        },
        "Account created successfully.",
        201,
    )


# LOGIN

@auth_bp.post("/login")
def login():

    body = request.get_json(silent=True) or {}

    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""

    if not email or not password:
        return error("Email and password are required.", 422)

    try:
        with get_db() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,),
            ).fetchone()

    except Exception:
        return error("Database error.", 500)

    if not user:
        return error("Invalid email or password.", 401)

    password_hash = user["password_hash"]

    if not password_hash:
        return error("This account uses Google sign-in.", 401)

    if not verify_password(password, password_hash):
        return error("Invalid email or password.", 401)

    token = create_token(user["id"])

    return ok(
        {
            "user": serialize_user(user),
            "token": token,
        },
        f"Welcome back, {user['name']}!",
    )


# GOOGLE LOGIN

@auth_bp.post("/google")
def google_login():

    body = request.get_json(silent=True) or {}

    id_token = (body.get("id_token") or "").strip()

    if not id_token:
        return error("id_token is required.", 422)

    payload = verify_google_id_token(id_token)

    if not payload:
        return error("Invalid or expired Google token.", 401)

    google_sub = payload.get("sub")
    google_email = (payload.get("email") or "").lower()
    google_name = payload.get("name") or "Google User"

    if not google_sub or not google_email:
        return error("Invalid Google account data.", 401)

    try:
        with get_db() as conn:

            user = conn.execute(
                """
                SELECT *
                FROM users
                WHERE google_id = ?
                   OR email = ?
                """,
                (google_sub, google_email),
            ).fetchone()

            is_new_user = user is None

            if is_new_user:

                cursor = conn.execute(
                    """
                    INSERT INTO users (name, email, google_id)
                    VALUES (?, ?, ?)
                    """,
                    (google_name, google_email, google_sub),
                )

                conn.commit()

                user = conn.execute(
                    "SELECT * FROM users WHERE id = ?",
                    (cursor.lastrowid,),
                ).fetchone()

            elif not user["google_id"]:

                conn.execute(
                    """
                    UPDATE users
                    SET google_id = ?
                    WHERE id = ?
                    """,
                    (google_sub, user["id"]),
                )

                conn.commit()

                user = conn.execute(
                    "SELECT * FROM users WHERE id = ?",
                    (user["id"],),
                ).fetchone()

    except Exception:
        return error("Google authentication failed.", 500)

    token = create_token(user["id"])

    message = (
        "Account created via Google."
        if is_new_user
        else f"Welcome back, {user['name']}!"
    )

    return ok(
        {
            "user": serialize_user(user),
            "token": token,
        },
        message,
    )


# LOGOUT
@auth_bp.post("/logout")
@login_required
def logout():

    token = get_bearer_token()

    if token:
        revoke_token(token)

    return ok(message="Logged out successfully.")


# CURRENT USER

@auth_bp.get("/me")
@login_required
def me():

    user = get_current_user()

    if not user:
        return error("User not found.", 404)

    return ok(
        {
            "user": serialize_user(user),
        }
    )