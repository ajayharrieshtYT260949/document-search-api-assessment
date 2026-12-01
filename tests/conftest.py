
from contextlib import asynccontextmanager

import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.services.search_service import SearchService
from app.services.document_service import DocumentService


class FakeEmbeddingService:

    model = "test-embedding-model"

    async def warmup(self):
        pass

    async def embed(self, text):
        return [0.1] * 768


class FakeQdrantStore:

    def __init__(self):
        self.documents = {}
        self.fail_replace = False

    def initialize(self):
        pass

    def search(
        self,
        vector,
        top_k,
        doc_type=None,
        source=None,
        min_score=0.0
    ):
        return []

    def list_documents(self):
        return [
            {
                "source": source,
                "doc_type": data["doc_type"],
                "chunk_count": len(data["points"])
            }
            for source, data in self.documents.items()
        ]

    def replace_document(self, source, points):

        if self.fail_replace:
            raise RuntimeError("Simulated storage failure")

        self.documents[source] = {
            "doc_type": points[0]["payload"]["doc_type"],
            "points": points
        }

    def delete_document(self, source):
        self.documents.pop(source, None)

    def close(self):
        pass


@pytest.fixture
def client():

    @asynccontextmanager
    async def test_lifespan(application):

        embedding = FakeEmbeddingService()
        store = FakeQdrantStore()

        application.state.embedding_service = embedding
        application.state.qdrant_store = store

        application.state.search_service = SearchService(
            embedding,
            store
        )

        application.state.document_service = DocumentService(
            embedding,
            store
        )

        yield

        store.close()

    original_lifespan = app.router.lifespan_context

    app.router.lifespan_context = test_lifespan

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.router.lifespan_context = original_lifespan
