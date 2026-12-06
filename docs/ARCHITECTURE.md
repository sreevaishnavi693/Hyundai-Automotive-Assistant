# Architecture

```mermaid
flowchart LR
  U[Authenticated user] --> FE[React frontend]
  FE -->|JWT| API[FastAPI]
  API --> DB[(PostgreSQL in Railway / SQLite locally)]
  SH[Shared Hyundai ALCAZAR reference] --> RET
  API --> PDF[PDF text extraction]
  PDF --> CH[Chunking + metadata]
  CH --> EMB[Sentence Transformer embeddings]
  EMB --> DB
  API --> RET[Cosine similarity retrieval]
  DB --> RET
  RET --> FE[Evidence passages + source references]
```

The shared Hyundai ALCAZAR reference is available to every signed-in workspace and is kept separate from private uploads. Private documents, chunks, and retrieval queries are scoped by authenticated user ID. Retrieved passages carry source type and either the official brochure URL or private document/page metadata. Answers display the retrieved passages directly; no external chat-generation service is called. If embedding-model loading fails during retrieval, the shared and private passages use lexical matching as a fallback.
