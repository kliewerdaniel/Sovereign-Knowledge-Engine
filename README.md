# Blog Knowledge Base — Sovereign Knowledge Engine

A **local-first, sovereign knowledge system** that ingests markdown documents, constructs a multi-layer knowledge graph, generates vector embeddings, performs agentic reasoning, and continuously expands its understanding through human interaction.

> *The specification is the durable artifact. The code is disposable.*

---

## Overview

This repository contains the canonical knowledge base for [danielkliewer.com](https://danielkliewer.com) — 135+ blog posts spanning AI agents, local LLMs, knowledge graphs, sovereign infrastructure, and more. The `blog-knowledge-base.sspec` drives a SovereignSpec-powered pipeline that transforms these markdown documents into a persistent, queryable, self-improving knowledge system.

### Philosophy

- **Knowledge belongs to its owner** — fully local, no mandatory cloud dependencies
- **Markdown is canonical** — all derived representations trace back to markdown sources
- **The graph is memory** — the knowledge graph is the primary artifact, not chat logs
- **Everything is explainable** — all reasoning, retrieval, and synthesis is auditable

---

## Knowledge Architecture

The system organizes knowledge across four layers:

| Layer | Description | Format |
|-------|-------------|--------|
| **Canonical** | Original markdown documents, blog posts, source material | Markdown |
| **Derived** | Embeddings, entities, concepts, relationships, summaries | ChromaDB, JSON Graph |
| **Generated** | Insights, hypotheses, reasoning chains, contradiction reports | Markdown + JSON |
| **Validated** | Owner-approved generated knowledge promoted to canonical | Markdown |

### Memory Architecture

| Store | Technology | Purpose |
|-------|-----------|---------|
| Canonical Store | Markdown files | Source-of-truth documents |
| Graph Store | JSON graph | Entity-relationship knowledge graph |
| Vector Store | ChromaDB | Semantic search and retrieval |
| Metadata Store | SQLite | Document and chunk metadata |
| Reasoning Store | Markdown + JSON | Agent reasoning traces |

---

## SovereignSpec Pipeline

This project uses [SovereignSpec](https://github.com/kliewerdaniel/sovereignSpec) — a local-first, fully offline Spec-Driven Development (SDD) engine.

### Project Structure

```
.sovereignspec/
├── specs/blog-knowledge-base.sspec    # Specification (source of truth)
├── docs/
│   └── blog-knowledge-base/
│       └── specification.md            # Generated documentation
├── memory/                             # ChromaDB + SQLite stores
├── adr/                               # Architecture Decision Records
├── templates/                          # Spec templates
└── sovereignspec.yaml                  # Engine configuration
blog/
├── 2024-10-04-*.md                     # Canonical blog posts
├── 2025-01-16-*.md
├── ...
└── 2026-06-14-*.md                    # 135+ posts total
blog-knowledge-base.sspec              # Top-level spec (original)
README.md                              # This file
```

### Spec-Driven Workflow

The specification at `.sovereignspec/specs/blog-knowledge-base.sspec` governs all development:

1. **Initialize** — `sovereignspec init .`
2. **Constitution** — define tech stack and non-negotiables
3. **Specify** — create/edit the `.sspec` with requirements, constraints, and acceptance criteria
4. **Validate** — `sovereignspec spec validate blog-knowledge-base`
5. **Compile** — `sovereignspec spec compile blog-knowledge-base` (12-step pipeline)
6. **Plan** — `sovereignspec plan blog-knowledge-base` generates implementation plan
7. **Tasks** — `sovereignspec tasks blog-knowledge-base` decomposes plan into tasks
8. **Document** — `sovereignspec docs blog-knowledge-base` generates documentation
9. **Implement** — code against spec constraints
10. **Analyze** — `sovereignspec analyze blog-knowledge-base` cross-spec consistency

### Spec Lifecycle

```
draft → validated → approved → active → implemented → verified → archived
                                    ↓
                              (loop back for revisions)
```

Current status: **draft** — see `.sovereignspec/specs/blog-knowledge-base.sspec`

---

## Requirements

The knowledge engine must:

- [x] Ingest markdown documents from configurable sources
- [x] Preserve all source documents unchanged
- [ ] Generate semantic chunks from documents
- [ ] Generate embeddings locally
- [ ] Extract entities, concepts, claims, and narratives
- [ ] Construct graph relationships between extracted knowledge
- [ ] Support hybrid retrieval (graph + vector)
- [ ] Support agentic reasoning loops
- [ ] Support autonomous question generation (reverse chatbot)
- [ ] Detect contradictions and validate claims
- [ ] Track concept evolution and discover narratives
- [ ] Synthesize insights from graph traversal

*Checkmarks indicate completed/inherent capabilities; unmarked items are planned.*

---

## Constraints

| Constraint | Detail |
|------------|--------|
| 🏠 No cloud dependency | All components run locally |
| 🧠 Local inference | Ollama for LLM, local embeddings |
| 📦 Portable storage | Standard formats (JSON, Markdown, SQLite, ChromaDB) |
| 📤 Exportable | Graph structures and vector collections exportable |
| 🔄 Reproducible | Deterministic builds from spec |
| 👤 Owner-controlled | Full data lifecycle control |
| 🔍 Explainable | All reasoning auditable |

---

## Graph Schema

### Node Types
`document` · `chunk` · `entity` · `concept` · `claim` · `insight` · `narrative` · `abstraction` · `question` · `answer`

### Edge Types
`references` · `supports` · `contradicts` · `extends` · `derives_from` · `evolves_into` · `related_to` · `contains` · `created_by` · `answers` · `validates` · `depends_on` · `influences`

### Reasoning Capabilities
- Graph RAG · Multi-hop reasoning · Temporal reasoning
- Contradiction detection · Claim validation
- Synthesis · Analogical reasoning · Narrative reasoning

---

## Interfaces

| Interface | Description |
|-----------|-------------|
| 💬 Chat Interface | Query the knowledge base conversationally |
| 🔄 Reverse Chat | System asks *you* questions to fill knowledge gaps |
| 🕸️ Graph Explorer | Visualize and traverse the knowledge graph |
| 📅 Timeline Explorer | Browse knowledge along temporal dimensions |
| 📖 Narrative Explorer | Discover and follow narrative threads |
| 📊 Knowledge Gap Dashboard | Identify sparse regions in the graph |
| 🔧 Agent Workbench | Configure and run agentic reasoning loops |

---

## Getting Started

### Prerequisites

- Python 3.13+
- [Ollama](https://ollama.com) with a code-capable model
- [SovereignSpec CLI](https://github.com/kliewerdaniel/sovereignSpec)

### Install SovereignSpec

```bash
uv tool install sovereignspec --from git+https://github.com/kliewerdaniel/sovereignSpec.git
```

### Verify Setup

```bash
sovereignspec doctor
```

### Explore the Spec

```bash
# Validate the specification
sovereignspec spec validate blog-knowledge-base

# Generate documentation
sovereignspec docs blog-knowledge-base

# View the implementation plan
sovereignspec plan blog-knowledge-base

# Decompose into tasks
sovereignspec tasks blog-knowledge-base

# Graph view
sovereignspec spec graph blog-knowledge-base
```

---

## Blog Content

The `blog/` directory contains 135+ markdown posts organized by date. Topics include:

- **Local LLMs & Inference** — Ollama, llama.cpp, quantization, local embeddings
- **AI Agents** — AutoGen, Swarm, OpenAI Agents SDK, MCP integration
- **Knowledge Graphs** — GraphRAG, cognitive graphs, entity extraction
- **Sovereign AI** — Local-first infrastructure, data ownership, privacy
- **Spec-Driven Development** — SovereignSpec, .sspec workflow
- **Web Development** — Next.js, Django, React, TypeScript
- **AI Safety & Society** — Workforce impact, digital resurrection, ethical considerations

---

## Success Criteria

- [ ] Graph becomes the primary knowledge representation
- [ ] Every generated insight is traceable to its source documents
- [ ] Agent discovers knowledge gaps autonomously and expands the graph
- [ ] Owner retains complete control of all knowledge
- [ ] System functions without any external AI services
- [ ] All reasoning remains explainable and auditable

---

## Integration: OMNIBOT

This project serves as a sovereign memory and reasoning subsystem capable of becoming a component within a larger autonomous orchestration framework (OMNIBOT).

---

## License

See [LICENSE](LICENSE) (if applicable) or contact the owner.
