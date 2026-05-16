from flask import Blueprint, request

from auth import get_current_user, login_required
from database import get_db
from utils import (
    error,
    not_found,
    ok,
    serialize_booking,
    validate_date,
    validate_time,
)

bookings_bp = Blueprint(
    "bookings",
    __name__,
    url_prefix="/api/bookings",
)


# =============================================================================
# CREATE BOOKING
# =============================================================================

@bookings_bp.post("")
@login_required
def create_booking():
    """Create booking."""

    user = get_current_user()

    if not user:
        return error("Unauthorized.", 401)

    body = request.get_json(silent=True) or {}

    package_id = body.get("package_id")
    event_date = (body.get("event_date") or "").strip()
    event_time = (body.get("event_time") or "").strip()
    event_location = (body.get("event_location") or "").strip()
    event_details = (body.get("event_details") or "").strip()
    guest_count = body.get("guest_count", 0)

    if not package_id:
        return error("package_id is required.", 422)

    date_error = validate_date(event_date)
    if date_error:
        return error(date_error, 422)

    time_error = validate_time(event_time)
    if time_error:
        return error(time_error, 422)

    if not event_location:
        return error("Event location is required.", 422)

    try:
        guest_count = int(guest_count)
    except (TypeError, ValueError):
        return error("guest_count must be a number.", 422)

    with get_db() as conn:

        package = conn.execute(
            "SELECT * FROM packages WHERE id = ?",
            (package_id,),
        ).fetchone()

        if not package:
            return not_found("Package")

        cursor = conn.execute(
            """
            INSERT INTO bookings (
                user_id,
                package_id,
                event_date,
                event_time,
                event_location,
                event_details,
                guest_count,
                total_amount
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user["id"],
                package_id,
                event_date,
                event_time,
                event_location,
                event_details,
                guest_count,
                package["price"],
            ),
        )

        conn.commit()

        booking = conn.execute(
            """
            SELECT *
            FROM bookings
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

    return ok(
        {
            "booking": serialize_booking(booking),
        },
        "Booking created successfully.",
        201,
    )


# =============================================================================
# LIST MY BOOKINGS
# =============================================================================

@bookings_bp.get("")
@login_required
def list_my_bookings():
    """List current user's bookings."""

    user = get_current_user()

    if not user:
        return error("Unauthorized.", 401)

    with get_db() as conn:

        rows = conn.execute(
            """
            SELECT
                b.*,
                p.name AS pkg_name,
                p.category,
                p.emoji
            FROM bookings b
            JOIN packages p ON p.id = b.package_id
            WHERE b.user_id = ?
            ORDER BY b.created_at DESC
            """,
            (user["id"],),
        ).fetchall()

    bookings = [serialize_booking(row) for row in rows]

    return ok(
        {
            "bookings": bookings,
            "total": len(bookings),
        }
    )


# =============================================================================
# GET SINGLE BOOKING
# =============================================================================

@bookings_bp.get("/<int:booking_id>")
@login_required
def get_booking(booking_id: int):
    """Get booking details."""

    user = get_current_user()

    if not user:
        return error("Unauthorized.", 401)

    with get_db() as conn:

        booking = conn.execute(
            """
            SELECT *
            FROM bookings
            WHERE id = ? AND user_id = ?
            """,
            (
                booking_id,
                user["id"],
            ),
        ).fetchone()

    if not booking:
        return not_found("Booking")

    return ok(
        {
            "booking": serialize_booking(booking),
        }
    )


# =============================================================================
# CANCEL BOOKING
# =============================================================================

@bookings_bp.patch("/<int:booking_id>/cancel")
@login_required
def cancel_booking(booking_id: int):
    """Cancel booking."""

    user = get_current_user()

    if not user:
        return error("Unauthorized.", 401)

    with get_db() as conn:

        booking = conn.execute(
            """
            SELECT *
            FROM bookings
            WHERE id = ? AND user_id = ?
            """,
            (
                booking_id,
                user["id"],
            ),
        ).fetchone()

        if not booking:
            return not_found("Booking")

        if booking["status"] == "cancelled":
            return error("Booking is already cancelled.", 400)

        conn.execute(
            """
            UPDATE bookings
            SET status = 'cancelled'
            WHERE id = ?
            """,
            (booking_id,),
        )

        conn.commit()

    return ok(message="Booking cancelled successfully.")