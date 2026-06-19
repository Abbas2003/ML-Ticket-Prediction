import sqlite3
from pathlib import Path

# Database file will be created inside the backend folder.
DB_PATH = Path(__file__).resolve().parent / "tickets.db"


def get_connection() -> sqlite3.Connection:
    """Create and return a SQLite connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create required tables if they do not exist."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                description TEXT NOT NULL,
                predicted_type TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def create_ticket(subject: str, description: str, predicted_type: str, created_at: str) -> int:
    """Insert a ticket record and return the inserted row ID."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO tickets (subject, description, predicted_type, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (subject, description, predicted_type, created_at),
        )
        conn.commit()
        return int(cursor.lastrowid)


def get_all_tickets() -> list[dict]:
    """Fetch all tickets ordered by oldest first."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, subject, description, predicted_type, created_at
            FROM tickets
            ORDER BY id ASC
            """
        ).fetchall()

    return [dict(row) for row in rows]
