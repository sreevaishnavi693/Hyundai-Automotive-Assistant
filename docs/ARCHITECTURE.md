# Architecture

```mermaid
flowchart LR
  U[Authenticated user] --> FE[React frontend]
  FE -->|JWT| API[FastAPI]
  API --> DB[(SQLite / PostgreSQL)]
  API --> PDF[PDF text extraction]
  PDF --> CH[Chunking + metadata]
  CH --> EMB[Sentence Transformer embeddings]
  EMB --> DB
  API --> RET[Cosine similarity retrieval]
  DB --> RET
  RET --> LLM[OpenAI answer generation / extractive fallback]
  LLM --> FE
```

Documents, chunks, and chat retrieval are scoped by authenticated user ID. Each retrieved chunk carries document and page metadata for source citations.
