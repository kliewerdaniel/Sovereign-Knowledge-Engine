# Architecture — Sovereign Knowledge Engine

## System Architecture

The Sovereign Knowledge Engine uses a **multi-layer knowledge architecture** where each layer builds upon the previous, maintaining full traceability back to canonical sources.

```
┌─────────────────────────────────────────────────────────────┐
│                    VALIDATED KNOWLEDGE                       │
│  Owner-approved insights promoted to canonical store        │
├─────────────────────────────────────────────────────────────┤
│                    GENERATED KNOWLEDGE                       │
│  Insights, hypotheses, reasoning chains, contradictions     │
├─────────────────────────────────────────────────────────────┤
│                    DERIVED KNOWLEDGE                         │
│  Embeddings · Entities · Concepts · Claims · Relationships  │
├─────────────────────────────────────────────────────────────┤
│                    CANONICAL KNOWLEDGE                       │
│  Markdown documents · Blog posts · Source material           │
└─────────────────────────────────────────────────────────────┘
```

## Memory Architecture

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  Canonical   │    │    Graph     │    │   Vector     │
│    Store     │    │    Store     │    │    Store     │
│  (Markdown)  │    │  (JSON)      │    │  (ChromaDB)  │
└──────┬───────┘    └──────┬───────┘    └──────┬───────┘
       │                   │                   │
       └───────────────────┼───────────────────┘
                           ▼
              ┌──────────────────────┐
              │   Metadata Store    │
              │     (SQLite)        │
              └──────────────────────┘
                           │
                           ▼
              ┌──────────────────────┐
              │  Reasoning Store    │
              │ (Markdown + JSON)   │
              └──────────────────────┘
```

## Data Flow

```
1. INGEST ──→ Markdown documents read from blog/
                │
                ▼
2. CHUNK  ──→ Documents split into semantic chunks
                │
                ├──→ 3a. EMBED ──→ Vector embeddings (ChromaDB)
                │
                ├──→ 3b. EXTRACT ──→ Entities, concepts, claims
                │                       │
                │                       ▼
                │                Graph construction
                │                       │
                │                       ▼
                ├──→ 3c. RELATE ──→ Edge creation (JSON Graph)
                │
                ▼
4. RETRIEVE ──→ Hybrid search (vector + graph traversal)
                │
                ▼
5. REASON  ──→ Agentic reasoning over retrieved context
                │
                ├──→ Synthesize insights
                ├──→ Detect contradictions
                ├──→ Generate questions (reverse chatbot)
                │
                ▼
6. PERSIST ──→ Store generated knowledge
                │
                ▼
7. VALIDATE ──→ Owner reviews and promotes
                │
                ▼
8. PROMOTE ──→ Generated → Validated knowledge
```

## Agent Execution Model

```
retrieve → analyze → reason → validate → synthesize → persist
```

Each agentic reasoning loop:
1. **Retrieves** context from graph and vector stores
2. **Analyzes** the retrieved information
3. **Reasons** over the analysis (multi-hop, temporal, analogical)
4. **Validates** conclusions against source material
5. **Synthesizes** new insights or identifies gaps
6. **Persists** results to the reasoning store

## Capability Matrix

| Capability | Input | Output | Store |
|-----------|-------|--------|-------|
| Document Ingestion | Markdown files | Chunks + metadata | Canonical + Metadata |
| Entity Extraction | Text chunks | Entity nodes + types | Graph |
| Concept Extraction | Text chunks | Concept nodes + hierarchy | Graph |
| Claim Extraction | Text chunks | Claim nodes + confidence | Graph |
| Embedding Generation | Text chunks | Vector embeddings | Vector |
| Relationship Discovery | Entity/Concept pairs | Typed edges | Graph |
| Graph Traversal | Query + depth | Subgraph | Graph |
| Vector Search | Query embedding | Ranked chunks | Vector |
| Hybrid Retrieval | Query | Combined results | Graph + Vector |
| Contradiction Detection | Claims | Conflict reports | Reasoning |
| Narrative Discovery | Graph | Narrative threads | Reasoning |
| Question Generation | Sparse regions | Questions | Reasoning |
| Insight Synthesis | Graph + reasoning | Insight nodes | Generated |

## Integration: OMNIBOT

As a sovereign memory subsystem, this engine exposes:

- **Memory API** — query, store, retrieve knowledge
- **Graph API** — traverse, extract subgraphs
- **Reasoning API** — trigger agentic reasoning loops
- **Ingestion API** — accept new canonical documents

The engine operates fully autonomously at the knowledge layer, accepting commands from the orchestrator while maintaining sovereignty over its data.
