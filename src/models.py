from dataclasses import dataclass, field
from typing import Any


@dataclass
class Document:
    path: str
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Chunk:
    document_id: str
    content: str
    index: int = 0
    embedding: list[float] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Entity:
    name: str
    type: str = "unknown"
    mentions: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Concept:
    name: str
    abstraction_level: int = 1
    related_terms: list[str] = field(default_factory=list)


@dataclass
class Claim:
    statement: str
    source: str
    confidence: float = 1.0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Narrative:
    title: str
    events: list[dict[str, Any]] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)


@dataclass
class Insight:
    content: str
    sources: list[str] = field(default_factory=list)
    reasoning_chain: list[str] = field(default_factory=list)


@dataclass
class Question:
    text: str
    target_region: str = ""
    generated_at: str = ""
