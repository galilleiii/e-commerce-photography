import json
import os
import sqlite3

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "photography.db"
)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_db() as conn:

        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT,
            google_id TEXT UNIQUE,
            is_admin INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            expires_at TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS packages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            duration TEXT NOT NULL,
            description TEXT,
            features TEXT NOT NULL,
            is_popular INTEGER DEFAULT 0,
            emoji TEXT
        );

        CREATE TABLE IF NOT EXISTS testimonials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            event_type TEXT NOT NULL,
            rating INTEGER NOT NULL,
            message TEXT NOT NULL,
            avatar_initials TEXT
        );

        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            package_id INTEGER NOT NULL,
            event_date TEXT NOT NULL,
            event_time TEXT NOT NULL,
            event_location TEXT NOT NULL,
            event_details TEXT,
            guest_count INTEGER DEFAULT 0,
            status TEXT DEFAULT 'pending',
            total_amount REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY(package_id) REFERENCES packages(id)
        );
        """)

        seed_packages(conn)
        seed_testimonials(conn)

        conn.commit()


def seed_packages(conn):

    count = conn.execute(
        "SELECT COUNT(*) FROM packages"
    ).fetchone()[0]

    if count > 0:
        return

    packages = [
        (
            "Basic Debut",
            "debut",
            12000,
            "4 hours",
            "Perfect debut coverage.",
            json.dumps(["100 edited photos"]),
            0,
            "🌸",
        ),
        (
            "Wedding Platinum",
            "wedding",
            55000,
            "Full day",
            "Premium wedding package.",
            json.dumps(["700 edited photos"]),
            1,
            "💒",
        ),
    ]

    conn.executemany("""
    INSERT INTO packages (
        name,
        category,
        price,
        duration,
        description,
        features,
        is_popular,
        emoji
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, packages)


def seed_testimonials(conn):

    count = conn.execute(
        "SELECT COUNT(*) FROM testimonials"
    ).fetchone()[0]

    if count > 0:
        return

    testimonials = [
        (
            "Maria Santos",
            "Wedding",
            5,
            "Amazing photos!",
            "MS",
        ),
    ]

    conn.executemany("""
    INSERT INTO testimonials (
        name,
        event_type,
        rating,
        message,
        avatar_initials
    )
    VALUES (?, ?, ?, ?, ?)
    """, testimonials)