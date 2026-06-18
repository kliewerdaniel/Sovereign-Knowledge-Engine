from pathlib import Path
import yaml
import re
from src.models import Document

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def load_markdown(file_path: Path) -> Document | None:
    if not file_path.exists() or file_path.suffix not in (".md", ".mdx"):
        return None
    raw = file_path.read_text(encoding="utf-8")
    metadata: dict = {}
    body = raw
    m = FRONTMATTER_RE.match(raw)
    if m:
        try:
            metadata = dict(yaml.safe_load(m.group(1)) or {})
        except yaml.YAMLError:
            pass
        body = raw[m.end():]
    return Document(path=str(file_path), content=body.strip(), metadata=metadata)


def load_directory(dir_path: Path, pattern: str = "*.md") -> list[Document]:
    if not dir_path.exists():
        return []
    docs = []
    for f in sorted(dir_path.glob(pattern)):
        doc = load_markdown(f)
        if doc:
            docs.append(doc)
    return docs
