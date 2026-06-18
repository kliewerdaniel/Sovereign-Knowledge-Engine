from src.graph.knowledge_graph import KnowledgeGraph
from src.models import Entity, Concept, Claim, Chunk


def test_add_document():
    kg = KnowledgeGraph()
    kg.add_document("doc1.md")
    assert kg.graph.has_node("doc:doc1.md")


def test_add_chunk():
    kg = KnowledgeGraph()
    kg.add_document("doc1.md")
    chunk = Chunk(document_id="doc1.md", content="test", index=0)
    cid = kg.add_chunk(chunk)
    assert kg.graph.has_node(cid)
    assert kg.graph.has_edge("doc:doc1.md", cid)


def test_add_entity():
    kg = KnowledgeGraph()
    e = Entity(name="Python", type="technology")
    kg.add_entity(e, "chunk:test:0")
    assert kg.graph.has_node("entity:python")


def test_add_concept():
    kg = KnowledgeGraph()
    c = Concept(name="Machine Learning", abstraction_level=2)
    kg.add_concept(c, "chunk:test:0")
    assert kg.graph.has_node("concept:machine_learning")


def test_add_claim():
    kg = KnowledgeGraph()
    cl = Claim(statement="AI is transformative", source="test.md")
    kg.add_claim(cl, "chunk:test:0")
    claims = [n for n, d in kg.graph.nodes(data=True) if d.get("type") == "claim"]
    assert len(claims) == 1


def test_sparse_regions():
    kg = KnowledgeGraph()
    kg.add_document("doc1.md")
    c = Chunk(document_id="doc1.md", content="test", index=0)
    kg.add_chunk(c)
    sparse = kg.sparse_regions()
    assert len(sparse) >= 1


def test_save_and_load(tmp_path):
    kg = KnowledgeGraph()
    kg.add_document("doc1.md")
    p = tmp_path / "graph.json"
    kg.save(p)
    loaded = KnowledgeGraph.load(p)
    assert loaded.graph.has_node("doc:doc1.md")
