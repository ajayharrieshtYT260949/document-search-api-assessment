
from ollama import AsyncClient

from app.config import settings


class EmbeddingService:

    def __init__(self):
        self.client = AsyncClient(
            host=settings.OLLAMA_HOST
        )

        self.model = settings.EMBEDDING_MODEL

    async def embed(self, text: str) -> list[float]:
        response = await self.client.embeddings(
            model=self.model,
            prompt=text
        )

        vector = response.embedding

        if len(vector) != settings.EMBEDDING_DIMENSION:
            raise ValueError(
                f"Expected {settings.EMBEDDING_DIMENSION} "
                f"dimensions, got {len(vector)}"
            )

        return vector

    async def warmup(self):
        await self.embed("Document search API startup warmup")
