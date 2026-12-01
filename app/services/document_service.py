
from pathlib import Path
from uuid import uuid4

import fitz
from docx import Document

from app.services.chunking_service import chunk_document


class DocumentService:

    SUPPORTED_EXTENSIONS = {
        ".pdf": "PDF",
        ".docx": "DOCX",
        ".txt": "TXT"
    }

    def __init__(self, embedding_service, qdrant_store):
        self.embedding_service = embedding_service
        self.qdrant_store = qdrant_store

    def extract_pdf(self, file_path: Path):

        pages = []

        with fitz.open(file_path) as pdf:

            for page_number, page in enumerate(pdf, start=1):

                text = page.get_text("text").strip()

                if text:
                    pages.append({
                        "page": page_number,
                        "text": text,
                        "section": "Document content"
                    })

        return pages

    def extract_docx(self, file_path: Path):

        document = Document(file_path)

        paragraphs = []
        current_section = "Document content"

        for paragraph in document.paragraphs:

            text = paragraph.text.strip()

            if not text:
                continue

            if paragraph.style.name.startswith("Heading"):
                current_section = text
                continue

            paragraphs.append({
                "page": 1,
                "text": text,
                "section": current_section
            })

        return paragraphs

    def extract_txt(self, file_path: Path):

        text = file_path.read_text(
            encoding="utf-8-sig"
        ).strip()

        if not text:
            return []

        return [{
            "page": 1,
            "text": text,
            "section": "Document content"
        }]

    def extract_document(self, file_path: Path):

        extension = file_path.suffix.lower()

        if extension == ".pdf":
            return self.extract_pdf(file_path)

        if extension == ".docx":
            return self.extract_docx(file_path)

        if extension == ".txt":
            return self.extract_txt(file_path)

        raise ValueError("Unsupported document format")

    async def ingest(
        self,
        file_path: Path,
        source: str
    ):

        extension = file_path.suffix.lower()

        doc_type = self.SUPPORTED_EXTENSIONS[extension]

        pages = self.extract_document(file_path)

        chunks = chunk_document(pages)

        if not chunks:
            raise ValueError("Document contains no extractable text")

        points = []

        for chunk in chunks:

            vector = await self.embedding_service.embed(
                chunk["text"]
            )

            points.append({
                "id": str(uuid4()),
                "vector": vector,
                "payload": {
                    "source": source,
                    "doc_type": doc_type,
                    "page": chunk["page"],
                    "section": chunk["section"],
                    "text": chunk["text"]
                }
            })

        self.qdrant_store.replace_document(
            source=source,
            points=points
        )

        return len(points)
