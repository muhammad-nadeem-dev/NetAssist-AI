from src.database import get_connection


def create_ticket(
    user_id: int,
    title: str,
    description: str,
    category: str,
    severity: str,
    ai_summary: str = ""
) -> int:

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO tickets(
                user_id,
                title,
                description,
                category,
                severity,
                ai_summary
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                title.strip(),
                description.strip(),
                category.strip(),
                severity.strip(),
                ai_summary.strip()
            )
        )

        return cursor.lastrowid


def list_tickets(
    user_id: int
) -> list[dict]:

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                title,
                description,
                category,
                severity,
                status,
                ai_summary,
                created_at
            FROM tickets
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        ).fetchall()

    return [
        dict(row)
        for row in rows
    ]


def update_ticket_status(
    user_id: int,
    ticket_id: int,
    status: str
) -> None:

    allowed_statuses = {
        "Open",
        "In Progress",
        "Resolved",
        "Closed"
    }

    if status not in allowed_statuses:
        raise ValueError(
            "Invalid ticket status."
        )

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE tickets
            SET status = ?
            WHERE
                id = ?
                AND user_id = ?
            """,
            (
                status,
                ticket_id,
                user_id
            )
        )


def get_ticket_stats(
    user_id: int
) -> dict:

    with get_connection() as conn:
        total = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM tickets
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()["total"]

        open_count = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM tickets
            WHERE
                user_id = ?
                AND status = 'Open'
            """,
            (user_id,)
        ).fetchone()["total"]

        resolved = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM tickets
            WHERE
                user_id = ?
                AND status = 'Resolved'
            """,
            (user_id,)
        ).fetchone()["total"]

        critical = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM tickets
            WHERE
                user_id = ?
                AND severity = 'Critical'
            """,
            (user_id,)
        ).fetchone()["total"]

    return {
        "total": total,
        "open": open_count,
        "resolved": resolved,
        "critical": critical
    }
