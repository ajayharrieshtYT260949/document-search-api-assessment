
from typing import Any


def chunk_document(
    pages: list[dict[str, Any]],
    chunk_size: int = 200,
    overlap: int = 40
) -> list[dict[str, Any]]:

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    chunks = []

    for page_data in pages:

        text = page_data["text"]

        words = text.split()

        if not words:
            continue

        start = 0

        while start < len(words):

            end = min(start + chunk_size, len(words))

            chunk_text = " ".join(words[start:end])

            chunks.append({
                "text": chunk_text,
                "page": page_data["page"],
                "section": page_data.get(
                    "section", "Document content"
                )
            })

            if end == len(words):
                break

            start = end - overlap

    return chunks
