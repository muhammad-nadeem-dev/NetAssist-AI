import json
import re
from typing import Any

from groq import Groq

from src.config import settings


_embedding_model = None


def get_client() -> Groq:
    if not settings.api_ready:
        raise ValueError(
            "GROQ_API_KEY is missing. Add your Groq API key to the .env file."
        )

    return Groq(
        api_key=settings.groq_api_key
    )


def get_embedding_model():
    global _embedding_model

    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer

        _embedding_model = SentenceTransformer(
            settings.local_embedding_model
        )

    return _embedding_model


def generate_text(
    prompt: str,
    system: str = "You are a helpful assistant.",
    model: str | None = None
) -> str:

    client = get_client()

    response = client.chat.completions.create(
        model=model or settings.groq_model,
        messages=[
            {
                "role": "system",
                "content": system
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    content = response.choices[0].message.content

    return content or ""


def create_embeddings(
    texts: list[str]
) -> list[list[float]]:

    if not texts:
        return []

    embedding_model = get_embedding_model()

    embeddings = embedding_model.encode(
        texts,
        normalize_embeddings=True
    )

    return embeddings.tolist()


def extract_json(
    text: str
) -> Any:

    cleaned = text.strip()

    cleaned = re.sub(
        r"^```(?:json)?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE
    )

    cleaned = re.sub(
        r"\s*```$",
        "",
        cleaned
    )

    try:
        return json.loads(
            cleaned
        )

    except json.JSONDecodeError:
        pass

    object_start = cleaned.find(
        "{"
    )

    array_start = cleaned.find(
        "["
    )

    starts = [
        value
        for value in (
            object_start,
            array_start
        )
        if value != -1
    ]

    if not starts:
        raise ValueError(
            "No valid JSON found in AI response."
        )

    start = min(
        starts
    )

    if cleaned[start] == "{":
        end = cleaned.rfind(
            "}"
        )
    else:
        end = cleaned.rfind(
            "]"
        )

    if end == -1:
        raise ValueError(
            "Incomplete JSON returned by AI."
        )

    return json.loads(
        cleaned[start:end + 1]
    )
