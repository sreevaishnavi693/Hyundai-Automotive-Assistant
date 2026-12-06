# Hyundai Automotive Assistant — RAG starter

A full-stack, authenticated Hyundai brochure assistant. Users register/sign in, upload PDF brochures, see processing status, and chat with answers grounded in retrieved brochure passages with page-level source references.

## Stack
- **Frontend:** React + Vite
- **API:** FastAPI + SQLAlchemy
- **Database:** SQLite by default (PostgreSQL-ready through `DATABASE_URL`)
- **PDF extraction:** PyMuPDF
- **Retrieval:** sentence-transformers embeddings + cosine similarity
- **Answer generation:** OpenAI API when `OPENAI_API_KEY` is configured; otherwise a grounded extractive fallback
- **Auth:** bcrypt password hashing + signed JWT bearer tokens

> This repository contains application source and setup instructions. It is not a deployed service. No Hyundai specifications are bundled or fabricated: upload official brochures before asking vehicle-specific questions.

## Easiest start on Windows

1. Install Python 3.11+ and Node.js 22+.
2. Double-click `START_ON_WINDOWS.bat` in this project folder.
3. Wait for first-time package installation. Two terminal windows will open; keep both open.
4. Visit http://localhost:5173. API documentation: http://localhost:8000/docs.

The first installation requires an internet connection. The first embedding request may also download a language model.

## Manual setup

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Copy .env.example to .env, then configure values
uvicorn app.main:app --reload --port 8000
```

### Frontend
Open a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

## Use the assistant
1. Create an account and sign in.
2. Open **Brochure library** and upload official Hyundai PDF brochures.
3. Wait for the document status to become **Indexed**.
4. Ask questions in **AI Consultant**. Answers use retrieved brochure passages and show source filename/page references.

Scanned/image-only PDFs need OCR before indexing; the current app reports an error when no selectable text is available.

## Optional generated answers
Set `OPENAI_API_KEY` in `backend/.env`. Optionally set `OPENAI_MODEL` (default `gpt-4o-mini`). Without a key, the app returns relevant retrieved passages rather than generating a synthetic answer.

## Environment variables
See `backend/.env.example` and `frontend/.env.example`. Change `JWT_SECRET` before deployment. For production, use PostgreSQL, HTTPS, private object storage, rate limiting, and a managed secrets store. Set CORS origins explicitly.

## API overview
- `GET /api/health`
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/documents`
- `POST /api/documents` (multipart PDF upload)
- `DELETE /api/documents/{document_id}`
- `POST /api/chat`

All document and chat endpoints require a valid bearer token. Documents and chunks are scoped to the uploading user.

## Deployment
See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md). Before public launch, configure production secrets, database/storage, HTTPS, CORS, and operational protections. A demo walkthrough is in [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md); architecture is in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Important
This is an independent project and is not an official Hyundai product or service. Use official source brochures for vehicle information. Do not commit `.env` files, uploaded customer documents, API keys, or other secrets.
