import json
from pathlib import Path
import networkx as nx
from src.models import Entity, Concept, Claim, Chunk


class KnowledgeGraph:
    def __init__(self, path: Path | None = None):
        self.path = path
        self.graph = nx.MultiDiGraph()

    def add_document(self, doc_id: str):
        self.graph.add_node(f"doc:{doc_id}", type="document", label=doc_id)

    def add_chunk(self, chunk: Chunk):
        node_id = f"chunk:{chunk.document_id}:{chunk.index}"
        self.graph.add_node(node_id, type="chunk", label=f"chunk {chunk.index}", doc=chunk.document_id)
        self.graph.add_edge(f"doc:{chunk.document_id}", node_id, type="contains")
        return node_id

    def add_entity(self, entity: Entity, source_chunk: str | None = None):
        node_id = f"entity:{entity.name.lower().replace(' ', '_')}"
        if not self.graph.has_node(node_id):
            self.graph.add_node(node_id, type="entity", label=entity.name, entity_type=entity.type)
        if source_chunk:
            self.graph.add_edge(source_chunk, node_id, type="references")

    def add_concept(self, concept: Concept, source_chunk: str | None = None):
        node_id = f"concept:{concept.name.lower().replace(' ', '_')}"
        if not self.graph.has_node(node_id):
            self.graph.add_node(
                node_id, type="concept", label=concept.name,
                abstraction_level=concept.abstraction_level,
            )
        if source_chunk:
            self.graph.add_edge(source_chunk, node_id, type="references")
        for term in concept.related_terms:
            tid = f"concept:{term.lower().replace(' ', '_')}"
            if self.graph.has_node(tid):
                self.graph.add_edge(node_id, tid, type="related_to")

    def add_claim(self, claim: Claim, source_chunk: str | None = None):
        node_id = f"claim:{hash(claim.statement) % 10**8}"
        self.graph.add_node(
            node_id, type="claim", label=claim.statement[:60],
            statement=claim.statement, confidence=claim.confidence,
            source=claim.source,
        )
        if source_chunk:
            self.graph.add_edge(source_chunk, node_id, type="contains")

    def add_insight(self, content: str, sources: list[str]):
        node_id = f"insight:{hash(content) % 10**8}"
        self.graph.add_node(node_id, type="insight", label=content[:60], content=content)
        for s in sources:
            if self.graph.has_node(s):
                self.graph.add_edge(s, node_id, type="derives_from")

    def get_subgraph(self, center: str, depth: int = 2) -> nx.MultiDiGraph:
        if not self.graph.has_node(center):
            return nx.MultiDiGraph()
        nodes = {center}
        current = {center}
        for _ in range(depth):
            neighbors = set()
            for n in current:
                neighbors.update(self.graph.predecessors(n))
                neighbors.update(self.graph.successors(n))
            nodes.update(neighbors)
            current = neighbors
        return self.graph.subgraph(nodes).copy()

    def find_contradictions(self) -> list[tuple[str, str, float]]:
        claims = [
            (n, d) for n, d in self.graph.nodes(data=True)
            if d.get("type") == "claim"
        ]
        contradictions = []
        for i, (n1, d1) in enumerate(claims):
            for n2, d2 in claims[i + 1:]:
                if self.graph.has_edge(n1, n2) or self.graph.has_edge(n2, n1):
                    etype = None
                    if self.graph.has_edge(n1, n2):
                        etype = self.graph.get_edge_data(n1, n2)[0].get("type", "")
                    else:
                        etype = self.graph.get_edge_data(n2, n1)[0].get("type", "")
                    if etype == "contradicts":
                        contradictions.append((n1, n2, 1.0))
        return contradictions

    def sparse_regions(self) -> list[str]:
        region_scores = {}
        for n, d in self.graph.nodes(data=True):
            if d.get("type") == "chunk":
                degree = self.graph.degree(n)
                if degree <= 1:
                    region_scores[n] = degree
        return list(region_scores.keys())

    def save(self, path: Path | None = None):
        p = path or self.path
        if p is None:
            return
        p.parent.mkdir(parents=True, exist_ok=True)
        data = nx.node_link_data(self.graph)
        p.write_text(json.dumps(data, indent=2))

    @classmethod
    def load(cls, path: Path) -> "KnowledgeGraph":
        kg = cls(path)
        if path.exists():
            data = json.loads(path.read_text())
            kg.graph = nx.node_link_graph(data, multigraph=True)
        return kg
