from flask import Blueprint

from database import get_db
from utils import ok, serialize_testimonial  # type: ignore

testimonials_bp = Blueprint(
    "testimonials",
    __name__,
    url_prefix="/api/testimonials",
)


@testimonials_bp.get("")
def list_testimonials():
    """Get all testimonials."""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT *
            FROM testimonials
            ORDER BY id DESC
        """).fetchall()

    testimonials = [
        serialize_testimonial(row)
        for row in rows
    ]

    return ok({
        "testimonials": testimonials,
        "total": len(testimonials),
    })