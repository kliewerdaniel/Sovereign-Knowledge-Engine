from pathlib import Path
import yaml


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BLOG_DIR = ROOT / "blog"
DEFAULT_STORE_DIR = ROOT / ".sovereignspec" / "memory"
DEFAULT_GRAPH_PATH = ROOT / ".sovereignspec" / "graph" / "graph.json"


class Config:
    ollama_host: str = "http://localhost:11434"
    embed_model: str = "nomic-embed-text"
    generation_model: str = "qwen2.5-coder:32b"
    analysis_model: str = "llama3.2:1b"
    chunk_size: int = 512
    chunk_overlap: int = 64
    blog_dir: Path = DEFAULT_BLOG_DIR
    store_dir: Path = DEFAULT_STORE_DIR
    graph_path: Path = DEFAULT_GRAPH_PATH
    chroma_path: Path = DEFAULT_STORE_DIR / "chromadb"

    @classmethod
    def load(cls, path: Path | None = None) -> "Config":
        cfg = cls()
        sspec_path = path or ROOT / ".sovereignspec" / "sovereignspec.yaml"
        if sspec_path.exists():
            raw = yaml.safe_load(sspec_path.read_text())
            llm = raw.get("llm", {})
            cfg.ollama_host = llm.get("host", cfg.ollama_host)
            for m in llm.get("models", []):
                role = m.get("role", "")
                name = m.get("name", "")
                if role == "embeddings":
                    cfg.embed_model = name
                elif role == "generation":
                    cfg.generation_model = name
                elif role == "analysis":
                    cfg.analysis_model = name
        return cfg
