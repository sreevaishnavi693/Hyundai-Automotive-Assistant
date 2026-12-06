import json, os, re
from functools import lru_cache
import fitz
import numpy as np
from sentence_transformers import SentenceTransformer
from openai import OpenAI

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

def retrieve(db, user_id: int, question: str, top_k=8):
    from .models import Chunk, Document
    q = embedder().encode([question], normalize_embeddings=True)[0]
    scored = []

    # Shared Hyundai reference passages are available to every authenticated user.
    from .knowledge_base import KNOWLEDGE, SOURCE_TITLE, SOURCE_URL
    vectors = embedder().encode([item["content"] for item in KNOWLEDGE], normalize_embeddings=True)
    for item, vector in zip(KNOWLEDGE, vectors):
        score = float(np.dot(q, vector))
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
        vec = np.asarray(json.loads(chunk.embedding), dtype=np.float32)
        score = float(np.dot(q, vec))
        scored.append({
            "score": score, "text": chunk.content, "page": chunk.page,
            "filename": doc.filename, "model": doc.vehicle_model, "document_id": doc.id,
            "source_type": "private_upload", "source_url": None,
        })
    scored.sort(key=lambda item: item["score"], reverse=True)
    return [item for item in scored[:top_k] if item["score"] > 0.20]

def answer_question(question: str, sources: list):
    if not sources:
        return "I can’t find supporting information in the uploaded Hyundai brochures. Please upload the relevant official brochure or ask about information covered by your existing documents."
    context = "\n\n".join(
        f"[Source {i+1}: {s['filename']}, {s['model']}, page {s['page']}]\n{s['text']}"
        for i, s in enumerate(sources)
    )
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0.1,
            messages=[
                {"role": "system", "content": (
                    "You are a careful Hyundai automotive consultant. Answer ONLY from the supplied brochure excerpts. "
                    "Never infer or invent specifications, prices, features, variant availability, or safety ratings. "
                    "If evidence is absent or conflicting, say the brochures do not establish it. "
                    "For comparisons, use a Markdown table and mark unsupported cells 'Not stated in uploaded brochures'. "
                    "Explain practical trade-offs. Cite every factual group as [filename, p. X]."
                )},
                {"role": "user", "content": f"Question: {question}\n\nBrochure excerpts:\n{context}"}
            ]
        )
        return response.choices[0].message.content or "The brochures did not provide a usable answer."
    bullets = "\n\n".join(
        f"- **{s['model']}** — {s['text']}  \n  *Source: {s['filename']}, page {s['page']}*"
        for s in sources[:4]
    )
    return ("I found these relevant brochure passages. Add an OpenAI API key to enable synthesized "
            "consultant-style answers; this fallback intentionally does not infer beyond the text.\n\n" + bullets)
