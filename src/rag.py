from dataclasses import dataclass

import numpy as np

from src.database import get_connection
from src.groq_client import create_embeddings


@dataclass
class SearchResult:
    content: str
    file_name: str
    page_number: int
    score: float


def _blob_to_vector(
    blob: bytes
) -> np.ndarray:

    return np.frombuffer(
        blob,
        dtype=np.float32
    )


def _cosine_similarity(
    a: np.ndarray,
    b: np.ndarray
) -> float:

    denominator = (
        np.linalg.norm(a)
        *
        np.linalg.norm(b)
    )

    if denominator == 0:
        return 0.0

    return float(
        np.dot(a, b)
        /
        denominator
    )


def retrieve(
    user_id: int,
    query: str,
    document_id: int | None = None,
    top_k: int = 5
) -> list[SearchResult]:

    query_embedding = create_embeddings(
        [query]
    )[0]

    query_vector = np.asarray(
        query_embedding,
        dtype=np.float32
    )

    sql = """
    SELECT
        c.content,
        c.page_number,
        c.embedding,
        d.file_name
    FROM chunks c
    JOIN documents d
        ON d.id = c.document_id
    WHERE c.user_id = ?
    """

    params = [
        user_id
    ]

    if document_id is not None:
        sql += """
        AND c.document_id = ?
        """

        params.append(
            document_id
        )

    with get_connection() as conn:
        rows = conn.execute(
            sql,
            tuple(params)
        ).fetchall()

    results = []

    for row in rows:
        stored_vector = _blob_to_vector(
            row["embedding"]
        )

        similarity = _cosine_similarity(
            query_vector,
            stored_vector
        )

        results.append(
            SearchResult(
                content=row["content"],
                file_name=row["file_name"],
                page_number=row["page_number"],
                score=similarity
            )
        )

    results.sort(
        key=lambda item: item.score,
        reverse=True
    )

    return results[:top_k]


def build_context(
    results: list[SearchResult]
) -> str:

    if not results:
        return ""

    blocks = []

    for index, item in enumerate(
        results,
        start=1
    ):

        blocks.append(
            f"[SOURCE {index}: "
            f"{item.file_name}, "
            f"page {item.page_number}]"
            f"\n{item.content}"
        )

    return "\n\n".join(
        blocks
    )
