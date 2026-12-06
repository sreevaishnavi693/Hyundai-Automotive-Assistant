import os, re
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import User, Document, Chunk
from .auth import hash_password, verify_password, create_token, current_user
from .rag import extract_pdf, make_chunks, retrieve, answer_question
from .knowledge_base import KNOWLEDGE, SOURCE_TITLE, SOURCE_URL

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Hyundai Automotive Assistant API", version="1.0.0")
origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "./uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_MB = int(os.getenv("MAX_UPLOAD_MB", "25"))

class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=3000)

def model_from_name(filename: str):
    names = ["Alcazar", "Creta", "i20", "Aura", "Venue", "Verna", "Exter", "Tucson", "Grand i10 Nios", "Kona"]
    lower = filename.lower()
    for name in names:
        if name.lower() in lower: return name
    return "Unclassified"

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/knowledge")
def shared_knowledge():
    """Shared Hyundai reference corpus metadata for signed-in workspaces."""
    return {"count": len(KNOWLEDGE), "sources": [{"title": SOURCE_TITLE, "url": SOURCE_URL, "vehicle_model": "Alcazar"}]}

@app.post("/api/auth/register")
def register(data: Credentials, db: Session = Depends(get_db)):
    email = data.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "An account with this email already exists")
    user = User(email=email, password_hash=hash_password(data.password))
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_token(user.id), "token_type": "bearer", "email": user.email}

@app.post("/api/auth/login")
def login(data: Credentials, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email.lower()).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password")
    return {"access_token": create_token(user.id), "token_type": "bearer", "email": user.email}

@app.get("/api/documents")
def list_documents(user: User = Depends(current_user), db: Session = Depends(get_db)):
    docs = db.query(Document).filter(Document.user_id == user.id).order_by(Document.uploaded_at.desc()).all()
    return [{"id": d.id, "filename": d.filename, "vehicle_model": d.vehicle_model,
             "uploaded_at": d.uploaded_at.isoformat(), "status": d.status, "error": d.error} for d in docs]

@app.post("/api/documents")
async def upload_document(file: UploadFile = File(...), user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF brochures are accepted")
    content = await file.read()
    if len(content) > MAX_MB * 1024 * 1024:
        raise HTTPException(413, f"PDF exceeds the {MAX_MB} MB limit")
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", Path(file.filename).name)[:180]
    doc = Document(user_id=user.id, filename=safe_name, vehicle_model=model_from_name(safe_name), status="processing")
    db.add(doc); db.commit(); db.refresh(doc)
    path = UPLOAD_DIR / f"user{user.id}_doc{doc.id}_{safe_name}"
    try:
        path.write_bytes(content)
        chunks = make_chunks(extract_pdf(str(path)))
        for item in chunks:
            db.add(Chunk(document_id=doc.id, user_id=user.id, page=item["page"], content=item["content"], embedding=item["embedding"]))
        doc.status = "ready"
        db.commit()
    except Exception as exc:
        db.rollback()
        doc = db.get(Document, doc.id)
        if doc:
            doc.status = "failed"; doc.error = str(exc)[:500]; db.commit()
    finally:
        await file.close()
    return {"id": doc.id, "filename": doc.filename, "vehicle_model": doc.vehicle_model, "status": doc.status, "error": doc.error}

@app.delete("/api/documents/{document_id}")
def delete_document(document_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id, Document.user_id == user.id).first()
    if not doc: raise HTTPException(404, "Document not found")
    for path in UPLOAD_DIR.glob(f"user{user.id}_doc{doc.id}_*"):
        path.unlink(missing_ok=True)
    db.delete(doc); db.commit()
    return {"deleted": True}

@app.post("/api/chat")
def chat(data: ChatRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    sources = retrieve(db, user.id, data.question)
    response = answer_question(data.question, sources)
    return {"answer": response, "sources": [
        {"filename": s["filename"], "vehicle_model": s["model"], "page": s["page"], "score": round(s["score"], 3), "source_type": s.get("source_type", "private_upload"), "source_url": s.get("source_url") }
        for s in sources
    ]}
