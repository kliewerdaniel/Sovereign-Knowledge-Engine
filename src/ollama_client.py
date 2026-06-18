import httpx
from src.config import Config


class OllamaClient:
    def __init__(self, config: Config | None = None):
        self.config = config or Config.load()
        self.base = self.config.ollama_host

    def _post(self, path: str, json: dict) -> dict:
        resp = httpx.post(f"{self.base}{path}", json=json, timeout=120)
        resp.raise_for_status()
        return resp.json()

    def embed(self, text: str, model: str | None = None) -> list[float]:
        data = self._post("/api/embeddings", {
            "model": model or self.config.embed_model,
            "prompt": text,
        })
        return data["embedding"]

    def embed_batch(self, texts: list[str], model: str | None = None) -> list[list[float]]:
        return [self.embed(t, model) for t in texts]

    def generate(self, prompt: str, model: str | None = None, system: str | None = None) -> str:
        body = {
            "model": model or self.config.generation_model,
            "prompt": prompt,
            "stream": False,
        }
        if system:
            body["system"] = system
        data = self._post("/api/generate", body)
        return data.get("response", "")

    def analyze(self, prompt: str, system: str | None = None) -> str:
        return self.generate(prompt, model=self.config.analysis_model, system=system)
