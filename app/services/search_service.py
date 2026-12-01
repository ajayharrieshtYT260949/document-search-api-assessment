
import asyncio

from app.schemas.search import (
    SearchRequest,
    SearchResult,
    SearchResponse
)


class SearchService:

    def __init__(self, embedding_service, qdrant_store):
        self.embedding_service = embedding_service
        self.qdrant_store = qdrant_store

    async def search(self, request: SearchRequest):

        query_vector = await self.embedding_service.embed(
            request.query
        )

        points = await asyncio.to_thread(
            self.qdrant_store.search,
            vector=query_vector,
            top_k=request.top_k,
            doc_type=request.doc_type,
            source=request.source,
            min_score=request.min_score
        )

        results = []

        for point in points:
            payload = point.payload or {}

            results.append(
                SearchResult(
                    source=payload.get("source", "unknown"),
                    page=payload.get("page", 0),
                    section=payload.get("section", "Unknown"),
                    score=round(float(point.score), 4),
                    text=payload.get("text", "")
                )
            )

        return SearchResponse(
            query=request.query,
            total_results=len(results),
            results=results
        )
