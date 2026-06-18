from src.retrieval.hybrid import HybridRetriever
from src.config import Config


def test_retrieve_empty(tmp_path):
    cfg = Config()
    cfg.graph_path = tmp_path / "graph.json"
    cfg.chroma_path = tmp_path / "chromadb"
    retriever = HybridRetriever(config=cfg)
    results = retriever.retrieve("test query")
    assert "vector_results" in results
    assert "graph_chunks" in results
    assert "graph_entities" in results


def test_retrieve_context_empty(tmp_path):
    cfg = Config()
    cfg.graph_path = tmp_path / "graph.json"
    cfg.chroma_path = tmp_path / "chromadb"
    retriever = HybridRetriever(config=cfg)
    ctx = retriever.retrieve_context("test query")
    assert isinstance(ctx, str)
