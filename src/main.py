import click
from rich.console import Console
from rich.table import Table
from pathlib import Path

from src.config import Config
from src.ingestion.loader import load_directory
from src.ingestion.chunker import chunk_all
from src.embedding.generator import EmbeddingGenerator
from src.ollama_client import OllamaClient
from src.graph.knowledge_graph import KnowledgeGraph
from src.vector.store import VectorStore
from src.retrieval.hybrid import HybridRetriever
from src.chatbot.chat import ChatEngine
from src.chatbot.reverse import ReverseChatbot

console = Console()
cfg = Config.load()


@click.group()
def cli():
    """Sovereign Knowledge Engine — local-first knowledge graph and RAG system."""


@cli.command()
def status():
    """Show knowledge base status."""
    kg = KnowledgeGraph.load(cfg.graph_path)
    vs = VectorStore(cfg)
    table = Table(title="Knowledge Base Status")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    node_types = {}
    for _, d in kg.graph.nodes(data=True):
        t = d.get("type", "unknown")
        node_types[t] = node_types.get(t, 0) + 1
    table.add_row("Documents", str(node_types.get("document", 0)))
    table.add_row("Chunks", str(node_types.get("chunk", 0)))
    table.add_row("Entities", str(node_types.get("entity", 0)))
    table.add_row("Concepts", str(node_types.get("concept", 0)))
    table.add_row("Claims", str(node_types.get("claim", 0)))
    table.add_row("Insights", str(node_types.get("insight", 0)))
    table.add_row("Vector entries", str(vs.count()))
    table.add_row("Total graph nodes", str(kg.graph.number_of_nodes()))
    table.add_row("Total graph edges", str(kg.graph.number_of_edges()))
    console.print(table)


@cli.command()
@click.option("--dir", "-d", default=None, help="Blog directory path")
@click.option("--rebuild", is_flag=True, help="Rebuild from scratch")
@click.option("--extract/--no-extract", default=True, help="Extract entities/concepts/claims")
def ingest(dir: str | None, rebuild: bool, extract: bool):
    """Ingest markdown documents into the knowledge base."""
    blog_dir = Path(dir) if dir else cfg.blog_dir
    if rebuild:
        vs = VectorStore(cfg)
        vs.delete_all()
        console.print("[yellow]Vector store cleared. Graph will be rebuilt.[/yellow]")

    console.print(f"[cyan]Loading documents from {blog_dir}...[/cyan]")
    docs = load_directory(blog_dir)
    console.print(f"[green]Loaded {len(docs)} documents.[/green]")

    console.print("[cyan]Chunking documents...[/cyan]")
    chunks = chunk_all(docs, cfg)
    console.print(f"[green]Generated {len(chunks)} chunks.[/green]")

    console.print("[cyan]Generating embeddings...[/cyan]")
    embedder = EmbeddingGenerator()
    for i, chunk in enumerate(chunks):
        if i % 25 == 0:
            console.print(f"  embedding chunk {i}/{len(chunks)}...")
        try:
            chunk.embedding = embedder.generate(chunk.content)
        except Exception as e:
            console.print(f"[yellow]  warning: chunk {i} embedding failed: {e}[/yellow]")
            chunk.embedding = [0.0] * 768
    console.print("[green]Embeddings complete.[/green]")

    kg = KnowledgeGraph.load(cfg.graph_path)
    vs = VectorStore(cfg)

    console.print("[cyan]Building knowledge graph...[/cyan]")
    for doc in docs:
        kg.add_document(doc.path)

    for i, chunk in enumerate(chunks):
        if i % 50 == 0:
            console.print(f"  linking chunk {i}/{len(chunks)}...")
        kg.add_chunk(chunk)

    if extract:
        from src.extraction.entities import extract_all_batch
        client = OllamaClient()
        texts = [doc.content[:3072] for doc in docs]
        console.print(f"[cyan]Extracting from {len(docs)} documents...[/cyan]")
        batch_results = extract_all_batch(texts, client, max_workers=3)
        for doc, (entities, concepts, claims) in zip(docs, batch_results):
            doc_id = f"doc:{doc.path}"
            for e in entities[:10]:
                kg.add_entity(e, doc_id)
            for c in concepts[:10]:
                kg.add_concept(c, doc_id)
            for cl in claims[:5]:
                kg.add_claim(cl, doc_id)

    console.print("[cyan]Storing vectors in ChromaDB...[/cyan]")
    embedded_chunks = [c for c in chunks if c.embedding]
    vs.add_chunks(embedded_chunks)

    kg.save(cfg.graph_path)
    console.print(f"[green]Ingestion complete.[/green]")
    console.print(f"  {len(docs)} documents")
    console.print(f"  {len(chunks)} chunks ({len(embedded_chunks)} with embeddings)")
    console.print(f"  {kg.graph.number_of_nodes()} graph nodes")
    console.print(f"  {kg.graph.number_of_edges()} graph edges")


@cli.command()
@click.argument("query")
@click.option("--top-k", default=10, help="Number of results")
def search(query: str, top_k: int):
    """Search the knowledge base."""
    retriever = HybridRetriever(config=cfg)
    results = retriever.retrieve(query, top_k=top_k)
    if not results["vector_results"]:
        console.print("[yellow]No results found. Try ingesting documents first with `ingest`.[/yellow]")
        return
    table = Table(title=f"Search Results: {query}")
    table.add_column("ID", style="cyan")
    table.add_column("Content Preview", style="white")
    table.add_column("Distance", style="yellow")
    for r in results["vector_results"]:
        table.add_row(r["id"], r["content"][:120], f"{r['distance']:.4f}")
    console.print(table)
    if results["graph_entities"]:
        entities = ", ".join(set(e["label"] for e in results["graph_entities"][:15]))
        console.print(f"\n[cyan]Related entities:[/cyan] {entities}")


@cli.command()
@click.argument("query")
@click.option("--reason/--no-reason", default=False, help="Use reasoning synthesis")
def ask(query: str, reason: bool):
    """Ask a question against the knowledge base."""
    engine = ChatEngine(cfg)
    response = engine.answer(query, use_reasoning=reason)
    console.print(response)


@cli.command()
@click.option("--dir", "-d", default=None, help="Blog directory path")
def extract(dir: str | None):
    """Extract entities, concepts, and claims from documents."""
    blog_dir = Path(dir) if dir else cfg.blog_dir
    docs = load_directory(blog_dir)
    kg = KnowledgeGraph.load(cfg.graph_path)
    from src.extraction.entities import extract_all_batch
    client = OllamaClient()
    texts = [doc.content[:3072] for doc in docs]
    console.print(f"[cyan]Extracting from {len(docs)} documents (batch, concurrent)...[/cyan]")
    batch_results = extract_all_batch(texts, client, max_workers=3)
    for doc, (entities, concepts, claims) in zip(docs, batch_results):
        doc_id = f"doc:{doc.path}"
        for e in entities[:10]:
            kg.add_entity(e, doc_id)
        for c in concepts[:10]:
            kg.add_concept(c, doc_id)
        for cl in claims[:5]:
            kg.add_claim(cl, doc_id)
    kg.save(cfg.graph_path)
    types = {}
    for _, d in kg.graph.nodes(data=True):
        t = d.get("type", "unknown")
        types[t] = types.get(t, 0) + 1
    console.print(f"[green]Extraction complete.[/green]")
    console.print(f"  Entities: {types.get('entity', 0)}")
    console.print(f"  Concepts: {types.get('concept', 0)}")
    console.print(f"  Claims: {types.get('claim', 0)}")


@cli.command()
def gaps():
    """Detect knowledge gaps and generate questions."""
    rcb = ReverseChatbot(cfg)
    questions = rcb.generate_questions()
    if not questions:
        console.print("[green]No knowledge gaps detected.[/green]")
        return
    table = Table(title="Knowledge Gaps & Questions")
    table.add_column("#", style="cyan")
    table.add_column("Question", style="white")
    table.add_column("Target Region", style="yellow")
    for i, q in enumerate(questions, 1):
        table.add_row(str(i), q.text, q.target_region[:60] if q.target_region else "general")
    console.print(table)


@cli.command()
def graph():
    """Show graph statistics."""
    kg = KnowledgeGraph.load(cfg.graph_path)
    from collections import Counter
    types = Counter(d.get("type", "unknown") for _, d in kg.graph.nodes(data=True))
    table = Table(title="Graph Composition")
    table.add_column("Node Type", style="cyan")
    table.add_column("Count", style="green")
    for t, c in sorted(types.items()):
        table.add_row(t, str(c))
    table.add_row("Total", str(kg.graph.number_of_nodes()))
    table.add_row("Total Edges", str(kg.graph.number_of_edges()))
    console.print(table)


if __name__ == "__main__":
    cli()
