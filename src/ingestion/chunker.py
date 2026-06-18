from src.models import Document, Chunk
from src.config import Config


def chunk_document(doc: Document, config: Config | None = None) -> list[Chunk]:
    cfg = config or Config.load()
    size = cfg.chunk_size
    overlap = cfg.chunk_overlap
    words = doc.content.split()
    chunks = []
    start = 0
    idx = 0
    while start < len(words):
        end = min(start + size, len(words))
        chunk_words = words[start:end]
        chunks.append(Chunk(
            document_id=doc.path,
            content=" ".join(chunk_words),
            index=idx,
            metadata={"doc_path": doc.path, "chunk_index": idx},
        ))
        idx += 1
        start += size - overlap
    return chunks


def chunk_all(docs: list[Document], config: Config | None = None) -> list[Chunk]:
    chunks = []
    for doc in docs:
        chunks.extend(chunk_document(doc, config))
    return chunks
