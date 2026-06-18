from datetime import datetime
from src.ollama_client import OllamaClient
from src.graph.knowledge_graph import KnowledgeGraph
from src.config import Config
from src.models import Question

REVERSE_SYSTEM = "You are a knowledge gap analyst. Given sparse regions in a knowledge graph, generate thoughtful questions that would help fill gaps and enrich understanding."


class ReverseChatbot:
    def __init__(self, config: Config | None = None):
        self.config = config or Config.load()
        self.client = OllamaClient(self.config)
        self.graph = KnowledgeGraph.load(self.config.graph_path)

    def detect_gaps(self) -> list[str]:
        return self.graph.sparse_regions()

    def generate_questions(self, max_questions: int = 5) -> list[Question]:
        gaps = self.detect_gaps()
        questions = []
        if not gaps:
            prompt = "The knowledge graph appears well-connected. Generate general questions to deepen understanding of key topics."
        else:
            gap_detail = "\n".join(gaps[:10])
            prompt = f"These regions of the knowledge graph are sparse:\n{gap_detail}\n\nGenerate questions to fill these knowledge gaps:"
        response = self.client.analyze(prompt, system=REVERSE_SYSTEM)
        lines = [l for l in response.strip().split("\n") if l.strip()]
        for i, line in enumerate(lines[:max_questions]):
            q = line.strip()
            if q.startswith("- "):
                q = q[2:]
            if q.startswith(("Question", "Q")):
                q = q.split(":", 1)[-1].strip() if ":" in q else q
            questions.append(Question(
                text=q,
                target_region=gaps[i] if i < len(gaps) else "",
                generated_at=datetime.now().isoformat(),
            ))
        return questions

    def incorporate_answer(self, question: Question, answer: str):
        import json
        from pathlib import Path
        store = self.config.store_dir / "qa_log.json"
        store.parent.mkdir(parents=True, exist_ok=True)
        records = []
        if store.exists():
            records = json.loads(store.read_text())
        records.append({
            "question": question.text,
            "region": question.target_region,
            "answer": answer,
            "timestamp": datetime.now().isoformat(),
        })
        store.write_text(json.dumps(records, indent=2))
