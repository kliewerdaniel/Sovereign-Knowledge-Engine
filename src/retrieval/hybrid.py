from src.ollama_client import OllamaClient
from src.vector.store import VectorStore
from src.graph.knowledge_graph import KnowledgeGraph
from src.config import Config


class HybridRetriever:
    def __init__(
        self,
        vector_store: VectorStore | None = None,
        graph: KnowledgeGraph | None = None,
        client: OllamaClient | None = None,
        config: Config | None = None,
    ):
        self.config = config or Config.load()
        self.client = client or OllamaClient()
        self.vector_store = vector_store or VectorStore(self.config)
        self.graph = graph or KnowledgeGraph.load(self.config.graph_path)

    def retrieve(self, query: str, top_k: int = 10) -> dict:
        query_embedding = self.client.embed(query)
        vector_results = self.vector_store.search(query_embedding, top_k=top_k)

        chunk_ids = [r["id"] for r in vector_results]
        graph_chunks = []
        graph_entities = []
        for cid in chunk_ids:
            if self.graph.graph.has_node(cid):
                graph_chunks.append(cid)
                sub = self.graph.get_subgraph(cid, depth=1)
                for n, d in sub.nodes(data=True):
                    if d.get("type") in ("entity", "concept", "claim"):
                        graph_entities.append({"id": n, "type": d.get("type"), "label": d.get("label", "")})

        return {
            "vector_results": vector_results,
            "graph_chunks": graph_chunks,
            "graph_entities": graph_entities,
        }

    def retrieve_context(self, query: str, top_k: int = 5) -> str:
        results = self.retrieve(query, top_k=top_k)
        parts = []
        for r in results["vector_results"]:
            parts.append(f"[{r['id']}] {r['content'][:500]}")
        if results["graph_entities"]:
            entities = ", ".join(e["label"] for e in results["graph_entities"][:10])
            parts.append(f"Related entities: {entities}")
        return "\n\n".join(parts)
