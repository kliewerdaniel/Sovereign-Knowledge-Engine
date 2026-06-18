from src.ollama_client import OllamaClient
from src.retrieval.hybrid import HybridRetriever
from src.reasoning.agent import ReasoningEngine
from src.config import Config

CHAT_SYSTEM = "You are a knowledgeable assistant with access to a local knowledge base. Answer questions based on the retrieved context. When you don't know, say so clearly."


class ChatEngine:
    def __init__(self, config: Config | None = None):
        self.config = config or Config.load()
        self.client = OllamaClient(self.config)
        self.retriever = HybridRetriever(config=self.config)
        self.reasoning = ReasoningEngine(self.client, self.config)

    def answer(self, query: str, use_reasoning: bool = False) -> str:
        context = self.retriever.retrieve_context(query)
        if not context:
            return "No relevant knowledge found. The knowledge base may be empty."
        if use_reasoning:
            insight = self.reasoning.synthesize(context, query)
            prompt = (
                f"Context:\n{context}\n\n"
                f"Synthesis:\n{insight.content}\n\n"
                f"User question: {query}\n\n"
                "Provide a clear, helpful answer:"
            )
        else:
            prompt = f"Context:\n{context}\n\nUser question: {query}\n\nAnswer:"
        return self.client.generate(prompt, system=CHAT_SYSTEM)
