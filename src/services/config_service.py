from src.database import get_connection


def save_config_analysis(
    user_id: int,
    device_name: str,
    config_text: str,
    findings: str,
    risk_level: str
) -> int:

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO config_analyses(
                user_id,
                device_name,
                config_text,
                findings,
                risk_level
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                device_name.strip(),
                config_text.strip(),
                findings.strip(),
                risk_level.strip()
            )
        )

        return cursor.lastrowid


def list_config_analyses(
    user_id: int
) -> list[dict]:

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                device_name,
                findings,
                risk_level,
                created_at
            FROM config_analyses
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        ).fetchall()

    return [
        dict(row)
        for row in rows
    ]
