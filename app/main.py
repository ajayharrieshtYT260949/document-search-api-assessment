from app.services.document_service import DocumentService
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings

from app.api import search, documents, health

from app.services.embedding_service import EmbeddingService
from app.services.search_service import SearchService

from app.database.qdrant_store import QdrantStore


@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Starting Document Search API...")

    embedding_service = EmbeddingService()

    print("Loading embedding model...")

    await embedding_service.warmup()

    print("Embedding model ready.")

    qdrant_store = QdrantStore()

    qdrant_store.initialize()

    print("Qdrant database initialized.")

    app.state.embedding_service = embedding_service

    app.state.qdrant_store = qdrant_store

    app.state.search_service = SearchService(
        embedding_service=embedding_service,
        qdrant_store=qdrant_store
    )

    app.state.document_service = DocumentService(
        embedding_service=embedding_service,
        qdrant_store=qdrant_store
    )

    yield

    print("Shutting down Document Search API...")

    qdrant_store.close()


app = FastAPI(
    title=settings.APP_NAME,
    description="Local semantic document search API using Ollama and Qdrant",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(health.router, tags=["Health"])

app.include_router(search.router, tags=["Search"])

app.include_router(documents.router, tags=["Documents"])


@app.get("/")
async def root():

    return {
        "message": "Welcome to Document Search API",
        "docs": "/docs",
        "health": "/health"
    }
