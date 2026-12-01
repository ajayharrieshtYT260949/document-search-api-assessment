
from qdrant_client import QdrantClient, models

from app.config import settings


class QdrantStore:

    def __init__(self):
        self.client = QdrantClient(
            path=settings.QDRANT_PATH
        )

        self.collection = settings.COLLECTION_NAME

    def initialize(self):
        if not self.client.collection_exists(
            collection_name=self.collection
        ):
            self.client.create_collection(
                collection_name=self.collection,
                vectors_config=models.VectorParams(
                    size=settings.EMBEDDING_DIMENSION,
                    distance=models.Distance.COSINE
                )
            )

    def search(
        self,
        vector: list[float],
        top_k: int,
        doc_type: str | None = None,
        source: str | None = None,
        min_score: float = 0.0
    ):
        conditions = []

        if doc_type:
            conditions.append(
                models.FieldCondition(
                    key="doc_type",
                    match=models.MatchValue(value=doc_type)
                )
            )

        if source:
            conditions.append(
                models.FieldCondition(
                    key="source",
                    match=models.MatchValue(value=source)
                )
            )

        query_filter = (
            models.Filter(must=conditions)
            if conditions else None
        )

        response = self.client.query_points(
            collection_name=self.collection,
            query=vector,
            query_filter=query_filter,
            limit=top_k,
            score_threshold=min_score,
            with_payload=True
        )

        return response.points

    def list_documents(self):
        documents = {}

        offset = None

        while True:
            points, offset = self.client.scroll(
                collection_name=self.collection,
                limit=256,
                offset=offset,
                with_payload=True,
                with_vectors=False
            )

            for point in points:
                payload = point.payload or {}

                source = payload.get("source")

                if not source:
                    continue

                if source not in documents:
                    documents[source] = {
                        "source": source,
                        "doc_type": payload.get(
                            "doc_type", "unknown"
                        ),
                        "chunk_count": 0
                    }

                documents[source]["chunk_count"] += 1

            if offset is None:
                break

        return list(documents.values())

    def close(self):
        self.client.close()


    def replace_document(self, source: str, points: list[dict]):

        self.delete_document(source)

        if not points:
            return

        self.client.upsert(
            collection_name=self.collection,
            points=[
                models.PointStruct(
                    id=point["id"],
                    vector=point["vector"],
                    payload=point["payload"]
                )
                for point in points
            ],
            wait=True
        )

    def delete_document(self, source: str):

        self.client.delete(
            collection_name=self.collection,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="source",
                            match=models.MatchValue(value=source)
                        )
                    ]
                )
            ),
            wait=True
        )
