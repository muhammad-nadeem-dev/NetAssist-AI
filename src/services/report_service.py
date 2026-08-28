from src.database import get_connection


def save_report(
    user_id: int,
    report_type: str,
    title: str,
    content: str
) -> int:

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO reports(
                user_id,
                report_type,
                title,
                content
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                report_type.strip(),
                title.strip(),
                content.strip()
            )
        )

        return cursor.lastrowid


def list_reports(
    user_id: int
) -> list[dict]:

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                report_type,
                title,
                content,
                created_at
            FROM reports
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        ).fetchall()

    return [
        dict(row)
        for row in rows
    ]
