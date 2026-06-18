from pathlib import Path
import chromadb
from chromadb.config import Settings
from src.config import Config
from src.models import Chunk


class VectorStore:
    def __init__(self, config: Config | None = None):
        self.config = config or Config.load()
        self.client = chromadb.PersistentClient(
            path=str(self.config.chroma_path),
            settings=Settings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            name="knowledge_chunks",
            metadata={"hnsw:space": "cosine"},
        )

    def add_chunks(self, chunks: list[Chunk]):
        if not chunks:
            return
        self.collection.add(
            ids=[f"{c.document_id}:{c.index}" for c in chunks],
            embeddings=[c.embedding for c in chunks if c.embedding],
            metadatas=[{
                "doc_path": c.document_id,
                "chunk_index": c.index,
                "content_preview": c.content[:200],
            } for c in chunks],
            documents=[c.content for c in chunks],
        )

    def search(self, query_embedding: list[float], top_k: int = 10) -> list[dict]:
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
        )
        items = []
        for i in range(len(results["ids"][0])):
            items.append({
                "id": results["ids"][0][i],
                "content": results["documents"][0][i],
                "distance": results["distances"][0][i] if results["distances"] else 0.0,
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
            })
        return items

    def count(self) -> int:
        return self.collection.count()

    def delete_all(self):
        self.client.delete_collection("knowledge_chunks")
        self.collection = self.client.get_or_create_collection(name="knowledge_chunks")

    def close(self):
        pass
