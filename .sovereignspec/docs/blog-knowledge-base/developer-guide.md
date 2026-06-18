# Developer Guide — Sovereign Knowledge Engine

## Spec-Driven Development Workflow

This project follows the SovereignSpec SDD workflow. The specification is the source of truth — all code and documentation derives from it.

### Prerequisites

```bash
# Install SovereignSpec
uv tool install sovereignspec --from git+https://github.com/kliewerdaniel/sovereignSpec.git

# Verify setup
sovereignspec doctor

# List available Ollama models
ollama list
```

### Project Configuration

The engine is configured in `.sovereignspec/sovereignspec.yaml`:

```yaml
llm:
  provider: ollama
  host: http://localhost:11434
  models:
    - name: qwen2.5-coder:32b
      role: generation
    - name: nomic-embed-text
      role: embeddings
    - name: llama3.2:1b
      role: analysis
```

### Working with the Spec

```bash
# Validate the spec
sovereignspec spec validate blog-knowledge-base

# Compile (12-step pipeline: parse, validate, resolve deps, 
# check contradictions, compute drift, generate plan, 
# generate tasks, generate docs, update graph, update 
# embeddings, commit version)
sovereignspec spec compile blog-knowledge-base

# View implementation plan
sovereignspec plan blog-knowledge-base

# Decompose into tasks
sovereignspec tasks blog-knowledge-base

# Generate documentation
sovereignspec docs blog-knowledge-base

# Run cross-spec consistency analysis
sovereignspec analyze blog-knowledge-base

# Visualize position in knowledge graph
sovereignspec spec graph blog-knowledge-base
```

### Spec Lifecycle Management

Track spec status through its lifecycle:

| Status | Action |
|--------|--------|
| `draft` | Initial creation, editing |
| `validated` | After `spec validate` passes |
| `approved` | Stakeholder review complete |
| `active` | Implementation in progress |
| `implemented` | All tasks complete |
| `verified` | All acceptance criteria pass |
| `archived` | Feature stable |

Update the `status` field in `.sovereignspec/specs/blog-knowledge-base.sspec` and recompile:

```yaml
status: active
```

### Adding New Knowledge

1. **Add markdown** to the `blog/` directory with frontmatter metadata
2. **Ingest** via the ingestion pipeline (generates chunks, embeddings, entities)
3. **Verify** the graph updated with `sovereignspec graph stats`

### Architecture Decision Records

For significant architectural decisions, create ADRs:

```bash
sovereignspec adr create
```

ADRs are stored in `.sovereignspec/adr/` and linked in the knowledge graph.

## Key Files

| File | Purpose |
|------|---------|
| `blog-knowledge-base.sspec` | Top-level spec (original) |
| `.sovereignspec/specs/blog-knowledge-base.sspec` | Active specification |
| `.sovereignspec/sovereignspec.yaml` | Engine configuration |
| `blog/*.md` | Canonical knowledge documents |
| `.sovereignspec/docs/blog-knowledge-base/` | Generated documentation |
| `.sovereignspec/memory/` | Vector + metadata stores |

## Testing

Test cases are defined in the spec and cover:

- **Ingestion** — markdown documents are properly chunked and stored
- **Retrieval** — hybrid graph + vector search returns correct results
- **Reverse Chatbot** — knowledge gaps trigger question generation
- **Contradiction Detection** — conflicting claims are identified
- **Offline Operation** — system functions without network connectivity

Run acceptance criteria validation as part of the compile pipeline.
