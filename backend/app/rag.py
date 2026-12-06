import json, re
from functools import lru_cache
import fitz
import numpy as np
from sentence_transformers import SentenceTransformer

@lru_cache(maxsize=1)
def embedder():
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def split_text(text: str, size=950, overlap=160):
    text = re.sub(r"\s+", " ", text).strip()
    if not text: return []
    out, start = [], 0
    while start < len(text):
        end = min(len(text), start + size)
        if end < len(text):
            boundary = text.rfind(". ", start, end)
            if boundary > start + size // 2: end = boundary + 1
        piece = text[start:end].strip()
        if piece: out.append(piece)
        if end >= len(text): break
        start = max(start + 1, end - overlap)
    return out

def extract_pdf(path: str):
    pages = []
    with fitz.open(path) as pdf:
        for index, page in enumerate(pdf):
            text = page.get_text("text").strip()
            if text:
                pages.append((index + 1, text))
    return pages

def make_chunks(pages):
    result = []
    for page, text in pages:
        for part in split_text(text):
            result.append({"page": page, "content": part})
    if not result:
        raise ValueError("No selectable text found. This may be a scanned PDF; OCR is required.")
    vectors = embedder().encode([x["content"] for x in result], normalize_embeddings=True)
    for item, vector in zip(result, vectors):
        item["embedding"] = json.dumps(vector.astype(float).tolist())
    return result

def _lexical_score(question: str, text: str) -> float:
    tokens = lambda value: set(re.findall(r"[a-z0-9]+", value.lower()))
    query_tokens = tokens(question)
    if not query_tokens:
        return 0.0
    passage_tokens = tokens(text)
    return len(query_tokens & passage_tokens) / len(query_tokens)

@lru_cache(maxsize=1)
def _shared_vectors():
    from .knowledge_base import KNOWLEDGE
    return embedder().encode([item["content"] for item in KNOWLEDGE], normalize_embeddings=True)

def retrieve(db, user_id: int, question: str, top_k=8):
    from .models import Chunk, Document
    from .knowledge_base import KNOWLEDGE, SOURCE_TITLE, SOURCE_URL
    scored = []
    query_vector = None
    shared_vectors = None
    try:
        query_vector = embedder().encode([question], normalize_embeddings=True)[0]
        shared_vectors = _shared_vectors()
    except Exception:
        # Keep the official reference usable if the embedding model cannot be downloaded.
        query_vector = None
        shared_vectors = None

    for index, item in enumerate(KNOWLEDGE):
        score = (
            float(np.dot(query_vector, shared_vectors[index]))
            if query_vector is not None and shared_vectors is not None
            else _lexical_score(question, item["content"])
        )
        scored.append({
            "score": score, "text": item["content"], "page": None,
            "filename": SOURCE_TITLE, "model": item["model"], "document_id": None,
            "source_type": "official_shared", "source_url": SOURCE_URL,
        })

    # Private uploads remain scoped to the signed-in account.
    rows = db.query(Chunk, Document).join(Document, Chunk.document_id == Document.id).filter(
        Chunk.user_id == user_id, Document.status == "ready"
    ).all()
    for chunk, doc in rows:
        if query_vector is not None:
            vec = np.asarray(json.loads(chunk.embedding), dtype=np.float32)
            score = float(np.dot(query_vector, vec))
        else:
            score = _lexical_score(question, chunk.content)
        scored.append({
            "score": score, "text": chunk.content, "page": chunk.page,
            "filename": doc.filename, "model": doc.vehicle_model, "document_id": doc.id,
            "source_type": "private_upload", "source_url": None,
        })
    scored.sort(key=lambda item: item["score"], reverse=True)
    minimum_score = 0.20 if query_vector is not None else 0.08
    return [item for item in scored[:top_k] if item["score"] > minimum_score]

def answer_question(question: str, sources: list):
    """Return retrieved Hyundai brochure evidence without calling an external chat service."""
    if not sources:
        return "I could not find supporting information in Hyundai's shared reference or your private uploaded brochures. Try asking about the Alcazar, or upload the relevant official Hyundai brochure."

    bullets = []
    for source in sources[:6]:
        if source.get("source_type") == "official_shared":
            reference = f"[Hyundai India official brochure]({source.get('source_url', '')})"
        else:
            reference = f"{source['filename']}, page {source['page']}"
        bullets.append(f"- **{source['model']}** — {source['text']}  \n  *Source: {reference}*")
    return (
        "Here are the most relevant passages found in the available Hyundai sources. "
        "The response is based directly on the retrieved text and does not add unsupported specifications.\n\n"
        + "\n\n".join(bullets)
    )
