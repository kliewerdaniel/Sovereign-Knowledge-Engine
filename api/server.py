from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
import sys, os

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import Config
from src.graph.knowledge_graph import KnowledgeGraph
from src.vector.store import VectorStore
from src.retrieval.hybrid import HybridRetriever
from src.chatbot.chat import ChatEngine
from src.chatbot.reverse import ReverseChatbot
from src.ingestion.loader import load_directory
from src.ingestion.chunker import chunk_all
from src.embedding.generator import EmbeddingGenerator
from src.ollama_client import OllamaClient

cfg = Config.load()
app = FastAPI(title="Sovereign Knowledge Engine API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    query: str
    use_reasoning: bool = False


class IngestRequest(BaseModel):
    dir: str | None = None
    rebuild: bool = False
    extract: bool = False


# ── Status ────────────────────────────────────────────────

@app.get("/api/status")
def get_status():
    kg = KnowledgeGraph.load(cfg.graph_path)
    vs = VectorStore(cfg)
    node_types: dict[str, int] = {}
    for _, d in kg.graph.nodes(data=True):
        t = d.get("type", "unknown")
        node_types[t] = node_types.get(t, 0) + 1
    return {
        "documents": node_types.get("document", 0),
        "chunks": node_types.get("chunk", 0),
        "entities": node_types.get("entity", 0),
        "concepts": node_types.get("concept", 0),
        "claims": node_types.get("claim", 0),
        "insights": node_types.get("insight", 0),
        "vector_entries": vs.count(),
        "graph_nodes": kg.graph.number_of_nodes(),
        "graph_edges": kg.graph.number_of_edges(),
    }


# ── Graph ─────────────────────────────────────────────────

@app.get("/api/graph")
def get_graph(limit: int = Query(200, le=5000)):
    kg = KnowledgeGraph.load(cfg.graph_path)
    nodes = []
    for nid, d in kg.graph.nodes(data=True):
        nodes.append({"id": nid, "type": d.get("type", "unknown"), "label": d.get("label", nid)})
    edges = []
    for s, t, k, d in kg.graph.edges(data=True, keys=True):
        edges.append({"source": s, "target": t, "type": d.get("type", "related_to")})
    return {"nodes": nodes[:limit], "edges": edges[:limit * 4]}


# ── Search ────────────────────────────────────────────────

@app.get("/api/search")
def search(query: str = Query(...), top_k: int = Query(10, le=50)):
    retriever = HybridRetriever(config=cfg)
    results = retriever.retrieve(query, top_k=top_k)
    return results


# ── Ask ───────────────────────────────────────────────────

@app.post("/api/ask")
def ask(body: AskRequest):
    engine = ChatEngine(cfg)
    response = engine.answer(body.query, use_reasoning=body.use_reasoning)
    return {"response": response, "query": body.query}


# ── Gaps ──────────────────────────────────────────────────

@app.get("/api/gaps")
def get_gaps():
    rcb = ReverseChatbot(cfg)
    questions = rcb.generate_questions()
    return {"questions": [{"text": q.text, "region": q.target_region} for q in questions]}


# ── Ingest ────────────────────────────────────────────────

@app.post("/api/ingest")
def ingest(body: IngestRequest):
    blog_dir = Path(body.dir) if body.dir else cfg.blog_dir
    if body.rebuild:
        vs = VectorStore(cfg)
        vs.delete_all()
    docs = load_directory(blog_dir)
    chunks = chunk_all(docs, cfg)
    embedder = EmbeddingGenerator()
    for chunk in chunks:
        try:
            chunk.embedding = embedder.generate(chunk.content)
        except Exception:
            chunk.embedding = [0.0] * 768
    kg = KnowledgeGraph.load(cfg.graph_path)
    vs = VectorStore(cfg)
    for doc in docs:
        kg.add_document(doc.path)
    for chunk in chunks:
        kg.add_chunk(chunk)
    if body.extract:
        from src.extraction.entities import extract_all_batch
        client = OllamaClient()
        texts = [doc.content[:3072] for doc in docs]
        batch_results = extract_all_batch(texts, client, max_workers=3)
        for doc, (entities, concepts, claims) in zip(docs, batch_results):
            doc_id = f"doc:{doc.path}"
            for e in entities[:10]:
                kg.add_entity(e, doc_id)
            for c in concepts[:10]:
                kg.add_concept(c, doc_id)
            for cl in claims[:5]:
                kg.add_claim(cl, doc_id)
    embedded = [c for c in chunks if c.embedding]
    vs.add_chunks(embedded)
    kg.save(cfg.graph_path)
    return {
        "documents": len(docs),
        "chunks": len(chunks),
        "embedded": len(embedded),
        "graph_nodes": kg.graph.number_of_nodes(),
        "graph_edges": kg.graph.number_of_edges(),
    }


# ── Documents list ────────────────────────────────────────

@app.get("/api/documents")
def list_documents():
    blog_dir = cfg.blog_dir
    if not blog_dir.exists():
        return {"documents": []}
    files = sorted(blog_dir.glob("*.md"))
    return {"documents": [{"path": str(f), "name": f.stem, "size": f.stat().st_size} for f in files]}
