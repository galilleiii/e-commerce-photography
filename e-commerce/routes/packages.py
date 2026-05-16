from flask import Blueprint, request
from database import get_db
from utils import (
    VALID_CATEGORIES,
    error,
    not_found,
    ok,
    serialize_package,
)

packages_bp = Blueprint(
    "packages",
    __name__,
    url_prefix="/api/packages",
)


@packages_bp.get("")
def list_packages():
    """List all photography packages."""
    category = (request.args.get("category") or "").strip().lower()
    popular = (request.args.get("popular") or "").strip().lower()

    if category and category not in VALID_CATEGORIES:
        return error(
            f"Invalid category. Valid categories: "
            f"{', '.join(sorted(VALID_CATEGORIES))}",
            400,
        )

    query = "SELECT * FROM packages WHERE 1=1"
    params = []

    if category:
        query += " AND LOWER(category) = ?"
        params.append(category)

    if popular == "true":
        query += " AND is_popular = 1"

    query += " ORDER BY price ASC"

    with get_db() as conn:
        rows = conn.execute(query, tuple(params)).fetchall()

    packages = [serialize_package(row) for row in rows]

    return ok({
        "packages": packages,
        "total": len(packages),
    })


@packages_bp.get("/categories")
def get_categories():
    """Get all package categories."""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT category, COUNT(*) AS total
            FROM packages
            GROUP BY category
            ORDER BY category
        """).fetchall()

    categories = [
        {
            "name": row["category"],
            "total": row["total"],
        }
        for row in rows
    ]

    return ok({"categories": categories})


@packages_bp.get("/<int:package_id>")
def get_package(package_id: int):
    """Get package by ID."""
    with get_db() as conn:
        package = conn.execute(
            "SELECT * FROM packages WHERE id = ?",
            (package_id,),
        ).fetchone()

    if not package:
        return not_found("Package")

    return ok({
        "package": serialize_package(package)
    })