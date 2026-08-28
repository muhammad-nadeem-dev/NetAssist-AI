import hashlib
import hmac
import os
from typing import Optional

from src.database import get_connection


_ITERATIONS = 240_000


def _hash_password(
    password: str,
    salt: bytes | None = None
) -> str:

    salt = salt or os.urandom(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        _ITERATIONS
    )

    return f"{salt.hex()}:{digest.hex()}"


def _verify_password(
    password: str,
    stored: str
) -> bool:

    try:
        salt_hex, digest_hex = stored.split(":", 1)

        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            _ITERATIONS
        )

        expected = bytes.fromhex(
            digest_hex
        )

        return hmac.compare_digest(
            actual,
            expected
        )

    except Exception:
        return False


def register_user(
    name: str,
    email: str,
    password: str
) -> tuple[bool, str]:

    name = name.strip()
    email = email.strip().lower()

    if len(name) < 2:
        return False, "Please enter your full name."

    if "@" not in email or "." not in email:
        return False, "Please enter a valid email."

    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    try:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO users(
                    name,
                    email,
                    password_hash
                )
                VALUES (?, ?, ?)
                """,
                (
                    name,
                    email,
                    _hash_password(password)
                )
            )

        return True, "Account created successfully."

    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            return False, "An account with this email already exists."

        return False, "Could not create account."


def authenticate_user(
    email: str,
    password: str
) -> Optional[dict]:

    email = email.strip().lower()

    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT
                id,
                name,
                email,
                password_hash
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

    if not row:
        return None

    if not _verify_password(
        password,
        row["password_hash"]
    ):
        return None

    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"]
    }
