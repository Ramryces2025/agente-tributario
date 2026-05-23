from app.core.config import Settings
from app.infrastructure.llm.ollama_client import EmbeddingsFactory


class VectorStoreFactory:
    @staticmethod
    def create(settings: Settings):
        from qdrant_client import QdrantClient

        return QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)

    @staticmethod
    def create_langchain_store(settings: Settings, embeddings):
        from langchain_qdrant import QdrantVectorStore

        return QdrantVectorStore(
            client=VectorStoreFactory.create(settings),
            collection_name=settings.qdrant_collection,
            embedding=embeddings,
        )


def ensure_collection(settings: Settings) -> None:
    try:
        client = VectorStoreFactory.create(settings)
        collections = {collection.name for collection in client.get_collections().collections}
        if settings.qdrant_collection in collections:
            return
        embeddings = EmbeddingsFactory.create(settings)
        sample_vector = embeddings.embed_query("tributación")
        from qdrant_client.http import models

        client.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=models.VectorParams(size=len(sample_vector), distance=models.Distance.COSINE),
        )
    except Exception:
        return
