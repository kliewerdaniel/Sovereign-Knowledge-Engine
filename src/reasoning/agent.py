from src.ollama_client import OllamaClient
from src.graph.knowledge_graph import KnowledgeGraph
from src.config import Config
from src.models import Insight

SYNTHESIS_SYSTEM = "You are a knowledge synthesis system. Given context from a knowledge base, synthesize key insights, identify patterns, and note any contradictions or gaps."

CONTRADICTION_SYSTEM = "You are a contradiction detection system. Given pairs of claims, determine if they contradict each other. Return JSON array of {'claim_a', 'claim_b', 'contradicts': bool, 'explanation': str}."


class ReasoningEngine:
    def __init__(self, client: OllamaClient | None = None, config: Config | None = None):
        self.client = client or OllamaClient()
        self.config = config or Config.load()

    def synthesize(self, context: str, query: str = "") -> Insight:
        prompt = f"Context from knowledge base:\n{context}\n\n"
        if query:
            prompt += f"Focus query: {query}\n\n"
        prompt += "Synthesize key insights, patterns, and any gaps:"
        response = self.client.analyze(prompt, system=SYNTHESIS_SYSTEM)
        return Insight(content=response, sources=[context[:100]])

    def detect_contradictions(self, claims: list[tuple[str, str]]) -> list[dict]:
        if len(claims) < 2:
            return []
        pairs = []
        for i in range(len(claims)):
            for j in range(i + 1, len(claims)):
                pairs.append({"claim_a": claims[i][1], "claim_b": claims[j][1]})
        prompt = f"Analyze these claim pairs for contradictions:\n{str(pairs)}"
        response = self.client.analyze(prompt, system=CONTRADICTION_SYSTEM)
        import json, re
        cleaned = response.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return []
