from flask import Blueprint, request

from ..auth import (
    get_current_user,
    hash_password,
    login_required,
    revoke_all_tokens,
    verify_password,
)

from ..database import get_db

from ..utils import (
    error,
    ok,
    serialize_user,
    validate_email,
    validate_password,
)

users_bp = Blueprint("users", __name__, url_prefix="/api/users")


@users_bp.get("/me")
@login_required
def get_profile():
    """Get authenticated user profile."""
    user = get_current_user()
    return ok({"user": serialize_user(user)})


@users_bp.patch("/me")
@login_required
def update_profile():
    """Update authenticated user profile."""
    user = get_current_user()
    body = request.get_json(silent=True) or {}

    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()

    if not name and not email:
        return error("Provide at least one field to update.", 422)

    updates = []
    params = []

    if name:
        updates.append("name = ?")
        params.append(name)

    if email:
        validation_error = validate_email(email)
        if validation_error:
            return error(validation_error, 422)

        with get_db() as conn:
            existing = conn.execute(
                "SELECT id FROM users WHERE email = ? AND id != ?",
                (email, user["id"]),
            ).fetchone()

        if existing:
            return error("Email already exists.", 409)

        updates.append("email = ?")
        params.append(email)

    params.append(user["id"])

    with get_db() as conn:
        conn.execute(
            f"UPDATE users SET {', '.join(updates)} WHERE id = ?",
            tuple(params),
        )
        conn.commit()

        updated_user = conn.execute(
            "SELECT * FROM users WHERE id = ?",
            (user["id"],),
        ).fetchone()

    return ok(
        {"user": serialize_user(updated_user)},
        "Profile updated successfully.",
    )


@users_bp.patch("/me/password")
@login_required
def change_password():
    """Change authenticated user password."""
    user = get_current_user()
    body = request.get_json(silent=True) or {}

    current_password = body.get("current_password") or ""
    new_password = body.get("new_password") or ""
    confirm_password = body.get("confirm_password") or ""

    if not user["password_hash"]:
        return error(
            "Password change is unavailable for Google-only accounts.",
            400,
        )

    if not verify_password(current_password, user["password_hash"]):
        return error("Current password is incorrect.", 401)

    password_error = validate_password(new_password)
    if password_error:
        return error(password_error, 422)

    if new_password != confirm_password:
        return error("Passwords do not match.", 422)

    with get_db() as conn:
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (hash_password(new_password), user["id"]),
        )
        conn.commit()

    revoke_all_tokens(user["id"])

    return ok(
        message="Password updated successfully. Please log in again."
    )


@users_bp.delete("/me")
@login_required
def delete_account():
    """Delete authenticated user account."""
    user = get_current_user()
    body = request.get_json(silent=True) or {}

    if body.get("confirm") != "DELETE":
        return error(
            'Send {"confirm":"DELETE"} to confirm account deletion.',
            422,
        )

    with get_db() as conn:
        conn.execute(
            "DELETE FROM bookings WHERE user_id = ?",
            (user["id"],),
        )
        conn.execute(
            "DELETE FROM sessions WHERE user_id = ?",
            (user["id"],),
        )
        conn.execute(
            "DELETE FROM users WHERE id = ?",
            (user["id"],),
        )
        conn.commit()

    return ok(message="Account deleted successfully.")