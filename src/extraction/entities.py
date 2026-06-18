import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from src.models import Entity, Concept, Claim
from src.ollama_client import OllamaClient

EXTRACT_SYSTEM = (
    "You extract knowledge from text. Return valid JSON with three keys:\n"
    '"entities": [{"name": str, "type": "person|org|tech|location|concept"}],\n'
    '"concepts": [{"name": str, "abstraction_level": 1|2|3, "related_terms": [str]}],\n'
    '"claims": [{"statement": str, "confidence": 0.0-1.0}]\n'
    "Return ONLY the JSON object, no markdown formatting."
)


def _parse_json(response: str) -> dict:
    cleaned = response.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {"entities": [], "concepts": [], "claims": []}


def extract_all(text: str, client: OllamaClient, source: str = "") -> tuple[list[Entity], list[Concept], list[Claim]]:
    try:
        resp = client.analyze(text[:3072], system=EXTRACT_SYSTEM)
        data = _parse_json(resp)
        entities = [Entity(name=e.get("name", "?"), type=e.get("type", "unknown")) for e in data.get("entities", [])]
        concepts = [Concept(name=c.get("name", "?"), abstraction_level=c.get("abstraction_level", 1), related_terms=c.get("related_terms", [])) for c in data.get("concepts", [])]
        claims = [Claim(statement=c.get("statement", ""), source=source, confidence=float(c.get("confidence", 0.5))) for c in data.get("claims", []) if c.get("statement")]
        return entities, concepts, claims
    except Exception:
        return [], [], []


def extract_all_batch(texts: list[str], client: OllamaClient, source: str = "", max_workers: int = 3) -> list[tuple[list[Entity], list[Concept], list[Claim]]]:
    results = [([], [], []) for _ in texts]
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        fut_to_idx = {pool.submit(extract_all, t, client, source): i for i, t in enumerate(texts)}
        for fut in as_completed(fut_to_idx):
            idx = fut_to_idx[fut]
            try:
                results[idx] = fut.result()
            except Exception:
                pass
    return results
