from src.database import get_connection


def create_incident(
    user_id: int,
    title: str,
    symptoms: str,
    diagnosis: str = "",
    root_cause: str = "",
    recommended_actions: str = "",
    confidence: float = 0.0
) -> int:

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO incidents(
                user_id,
                title,
                symptoms,
                diagnosis,
                root_cause,
                recommended_actions,
                confidence
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                title.strip(),
                symptoms.strip(),
                diagnosis.strip(),
                root_cause.strip(),
                recommended_actions.strip(),
                float(confidence)
            )
        )

        return cursor.lastrowid


def list_incidents(
    user_id: int
) -> list[dict]:

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                title,
                symptoms,
                diagnosis,
                root_cause,
                recommended_actions,
                confidence,
                status,
                created_at
            FROM incidents
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        ).fetchall()

    return [
        dict(row)
        for row in rows
    ]


def update_incident_status(
    user_id: int,
    incident_id: int,
    status: str
) -> None:

    allowed_statuses = {
        "Open",
        "Investigating",
        "Resolved",
        "Closed"
    }

    if status not in allowed_statuses:
        raise ValueError(
            "Invalid incident status."
        )

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE incidents
            SET status = ?
            WHERE
                id = ?
                AND user_id = ?
            """,
            (
                status,
                incident_id,
                user_id
            )
        )


def get_incident_stats(
    user_id: int
) -> dict:

    with get_connection() as conn:
        total = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM incidents
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()["total"]

        resolved = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM incidents
            WHERE
                user_id = ?
                AND status = 'Resolved'
            """,
            (user_id,)
        ).fetchone()["total"]

        average_confidence = conn.execute(
            """
            SELECT AVG(confidence) AS avg_confidence
            FROM incidents
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()["avg_confidence"]

    return {
        "total": total,
        "resolved": resolved,
        "average_confidence": round(
            average_confidence or 0,
            1
        )
    }
