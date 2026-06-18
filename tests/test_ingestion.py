from pathlib import Path
from src.ingestion.loader import load_markdown, load_directory
from src.ingestion.chunker import chunk_document
from src.models import Document


def test_load_markdown_with_frontmatter(tmp_path: Path):
    mdfile = tmp_path / "test.md"
    mdfile.write_text("---\ntitle: Test\ndate: 2024-01-01\n---\n\nHello world.")
    doc = load_markdown(mdfile)
    assert doc is not None
    assert doc.metadata.get("title") == "Test"
    assert doc.content == "Hello world."


def test_load_markdown_no_frontmatter(tmp_path: Path):
    mdfile = tmp_path / "test.md"
    mdfile.write_text("Just content.")
    doc = load_markdown(mdfile)
    assert doc is not None
    assert doc.content == "Just content."


def test_load_markdown_nonexistent(tmp_path: Path):
    doc = load_markdown(tmp_path / "nope.md")
    assert doc is None


def test_load_directory(tmp_path: Path):
    (tmp_path / "a.md").write_text("---\ntitle: A\n---\n\nContent A")
    (tmp_path / "b.md").write_text("---\ntitle: B\n---\n\nContent B")
    (tmp_path / "c.txt").write_text("not markdown")
    docs = load_directory(tmp_path, "*.md")
    assert len(docs) == 2


def test_chunk_document():
    doc = Document(path="test.md", content="word " * 2000)
    chunks = chunk_document(doc)
    assert len(chunks) > 1
    assert chunks[0].document_id == "test.md"
    assert chunks[0].index == 0
    assert chunks[1].index == 1
