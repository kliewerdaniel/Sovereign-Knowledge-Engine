import time
from src.ollama_client import OllamaClient


class EmbeddingGenerator:
    def __init__(self, client: OllamaClient | None = None):
        self.client = client or OllamaClient()

    def generate(self, text: str, max_retries: int = 3) -> list[float]:
        for attempt in range(max_retries):
            try:
                return self.client.embed(text[:4096])
            except Exception as e:
                if attempt < max_retries - 1:
                    time.sleep(1)
                else:
                    raise

    def generate_batch(self, texts: list[str]) -> list[list[float]]:
        results = []
        for i, t in enumerate(texts):
            if i % 50 == 0:
                print(f"  embedding {i}/{len(texts)}...")
            try:
                results.append(self.generate(t))
            except Exception as e:
                print(f"  warning: failed to embed chunk {i}: {e}")
                results.append([0.0] * 768)
        return results

    def embed_chunks(self, chunks: list) -> list:
        for i, chunk in enumerate(chunks):
            if chunk.embedding is None:
                if i % 50 == 0:
                    print(f"  embedding chunk {i}/{len(chunks)}...")
                try:
                    chunk.embedding = self.generate(chunk.content)
                except Exception as e:
                    print(f"  warning: failed chunk {i}: {e}")
                    chunk.embedding = [0.0] * 768
        return chunks
