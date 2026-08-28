from dataclasses import dataclass
import re

import fitz


@dataclass
class PageText:
    page_number: int
    text: str


def extract_pdf_pages(
    file_path: str
) -> list[PageText]:

    pages = []

    document = fitz.open(
        file_path
    )

    try:
        for index, page in enumerate(
            document,
            start=1
        ):
            text = page.get_text(
                "text"
            ).strip()

            if text:
                pages.append(
                    PageText(
                        page_number=index,
                        text=text
                    )
                )

    finally:
        document.close()

    return pages


def chunk_text(
    text: str,
    chunk_size: int = 1400,
    overlap: int = 220
) -> list[str]:

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    if not text:
        return []

    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    text_length = len(
        text
    )

    while start < text_length:
        end = min(
            start + chunk_size,
            text_length
        )

        if end < text_length:
            boundary = max(
                text.rfind(
                    ". ",
                    start,
                    end
                ),
                text.rfind(
                    "? ",
                    start,
                    end
                ),
                text.rfind(
                    "! ",
                    start,
                    end
                ),
                text.rfind(
                    " ",
                    start,
                    end
                )
            )

            if boundary > start + (chunk_size // 2):
                end = boundary + 1

        chunk = text[
            start:end
        ].strip()

        if chunk:
            chunks.append(
                chunk
            )

        if end >= text_length:
            break

        next_start = end - overlap

        if next_start <= start:
            next_start = end

        start = next_start

    return chunks
