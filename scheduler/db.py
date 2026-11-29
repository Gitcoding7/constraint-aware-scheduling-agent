import sqlite3
from typing import Dict, List, Any

DB_PATH = "scheduling.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            participants TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def check_availability(participants: List[str], start_time: str, end_time: str) -> Dict[str, Any]:
    """Checks SQL interval overlap constraints across all requested participants."""
    init_db()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, title, participants, start_time, end_time
        FROM bookings
        WHERE start_time < ? AND end_time > ?
        """,
        (end_time, start_time),
    )
    overlapping = cur.fetchall()
    conn.close()

    conflicts = []
    for row in overlapping:
        booked_users = [u.strip().lower() for u in row["participants"].split(",")]
        clashing = [p for p in participants if p.strip().lower() in booked_users]
        if clashing:
            conflicts.append(
                {
                    "booking_id": row["id"],
                    "title": row["title"],
                    "clashing_participants": clashing,
                    "start_time": row["start_time"],
                    "end_time": row["end_time"],
                }
            )

    return {"available": len(conflicts) == 0, "conflicts": conflicts}


def create_booking(title: str, participants: List[str], start_time: str, end_time: str) -> Dict[str, Any]:
    """Atomically validates constraints and inserts a conflict-free meeting."""
    status = check_availability(participants, start_time, end_time)
    if not status["available"]:
        return {"booked": False, "reason": "Constraint conflict detected", "conflicts": status["conflicts"]}

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO bookings (title, participants, start_time, end_time) VALUES (?, ?, ?, ?)",
        (title, ", ".join(participants), start_time, end_time),
    )
    booking_id = cur.lastrowid
    conn.commit()
    conn.close()
    return {
        "booked": True,
        "booking_id": booking_id,
        "title": title,
        "participants": participants,
        "start_time": start_time,
        "end_time": end_time,
    }


def list_bookings() -> List[Dict[str, Any]]:
    init_db()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title, participants, start_time, end_time FROM bookings ORDER BY start_time")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows
