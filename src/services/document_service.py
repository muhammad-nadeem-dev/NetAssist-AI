from pathlib import Path
import re
import uuid

import numpy as np

from src.config import settings
from src.database import get_connection
from src.groq_client import create_embeddings
from src.pdf_utils import chunk_text, extract_pdf_pages


def safe_file_name(
    name: str
) -> str:

    base = Path(
        name
    ).name

    base = re.sub(
        r"[^A-Za-z0-9._ -]",
        "_",
        base
    )

    return (
        base[:120]
        or
        "document.pdf"
    )


def save_and_index_pdf(
    user_id: int,
    uploaded_file,
    document_type: str = "knowledge"
) -> dict:

    file_name = safe_file_name(
        uploaded_file.name
    )

    unique_name = (
        f"{user_id}_"
        f"{uuid.uuid4().hex[:10]}_"
        f"{file_name}"
    )

    stored_path = (
        Path(settings.upload_dir)
        /
        unique_name
    )

    stored_path.write_bytes(
        uploaded_file.getvalue()
    )

    pages = extract_pdf_pages(
        stored_path
    )

    if not pages:
        stored_path.unlink(
            missing_ok=True
        )

        raise ValueError(
            "No readable text was found. "
            "This PDF may be scanned and require OCR."
        )

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO documents(
                user_id,
                file_name,
                stored_path,
                page_count,
                document_type
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                file_name,
                str(stored_path),
                max(
                    page.page_number
                    for page in pages
                ),
                document_type
            )
        )

        document_id = cursor.lastrowid

    records = []

    for page in pages:
        page_chunks = chunk_text(
            page.text
        )

        for chunk_index, content in enumerate(
            page_chunks
        ):
            records.append(
                (
                    page.page_number,
                    chunk_index,
                    content
                )
            )

    batch_size = 64

    try:
        for start in range(
            0,
            len(records),
            batch_size
        ):
            batch = records[
                start:start + batch_size
            ]

            texts = [
                item[2]
                for item in batch
            ]

            embeddings = create_embeddings(
                texts
            )

            with get_connection() as conn:
                for (
                    page_number,
                    chunk_index,
                    content
                ), embedding in zip(
                    batch,
                    embeddings
                ):

                    embedding_blob = np.asarray(
                        embedding,
                        dtype=np.float32
                    ).tobytes()

                    conn.execute(
                        """
                        INSERT INTO chunks(
                            document_id,
                            user_id,
                            page_number,
                            chunk_index,
                            content,
                            embedding
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            document_id,
                            user_id,
                            page_number,
                            chunk_index,
                            content,
                            embedding_blob
                        )
                    )

    except Exception:
        with get_connection() as conn:
            conn.execute(
                """
                DELETE FROM documents
                WHERE id = ?
                """,
                (document_id,)
            )

        stored_path.unlink(
            missing_ok=True
        )

        raise

    return {
        "document_id": document_id,
        "file_name": file_name,
        "pages": len(pages),
        "chunks": len(records)
    }


def list_documents(
    user_id: int
) -> list[dict]:

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                file_name,
                page_count,
                document_type,
                created_at
            FROM documents
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,)
        ).fetchall()

    return [
        dict(row)
        for row in rows
    ]


def delete_document(
    user_id: int,
    document_id: int
) -> None:

    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT stored_path
            FROM documents
            WHERE
                id = ?
                AND user_id = ?
            """,
            (
                document_id,
                user_id
            )
        ).fetchone()

        if row:
            conn.execute(
                """
                DELETE FROM documents
                WHERE
                    id = ?
                    AND user_id = ?
                """,
                (
                    document_id,
                    user_id
                )
            )

            Path(
                row["stored_path"]
            ).unlink(
                missing_ok=True
            )
