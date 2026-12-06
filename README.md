# Hyundai Automotive Assistant

An independent, AI-powered Hyundai brochure assistant built with **React, FastAPI, PDF processing and Retrieval-Augmented Generation (RAG)**. Users can create an account, upload official Hyundai PDF brochures, and ask questions grounded in those documents with page-level source references.

<p align="center">
  <strong>React + Vite</strong> · <strong>FastAPI</strong> · <strong>SQLAlchemy</strong> · <strong>Sentence Transformers</strong> · <strong>OpenAI (optional)</strong>
</p>

> **Project status:** The React frontend, FastAPI backend and PostgreSQL database are deployed on Railway production. Both application services are online and their latest deployments passed Railway health checks. Production smoke requests for registration, document listing and chat returned successful responses during deployment verification; the newest backend build also passed its health check.

## What it does

- **Account access:** Email registration and login, bcrypt password hashing, signed JWT sessions.
- **Shared Hyundai knowledge:** A built-in, searchable reference for core ALCAZAR variants, powertrains, safety, seating and trim differences, sourced from Hyundai India's official brochure .
- **Private brochure library:** Upload PDF brochures, see indexing status, and delete your own documents.
- **PDF understanding:** Extract selectable text, split it into overlapping chunks, and retain page metadata.
- **Semantic search:** Embed brochure passages with `all-MiniLM-L6-v2` and rank them by cosine similarity to a question.
- **Grounded answers:** Use OpenAI generation when configured; otherwise return relevant brochure passages without inventing an answer.
- **Source traceability:** Return the brochure filename, vehicle label and page for retrieved passages.
- **User separation:** Document and retrieval queries are scoped to the authenticated user.

## How it works

```mermaid
flowchart TD
    A[User signs in] --> B[React frontend]
    B -->|JWT authenticated request| C[FastAPI backend]
    C --> D[Upload official PDF]
    D --> E[PyMuPDF text extraction]
    E --> F[Chunk text with page metadata]
    F --> G[Sentence Transformer embeddings]
    G --> H[(SQLite / PostgreSQL)]
    B -->|Question| C
    C --> I[Embed question]
    I --> J[Cosine similarity retrieval]
    H --> J
    J --> K{OpenAI API key configured?}
    K -->|Yes| L[Grounded answer generation]
    K -->|No| M[Extractive passage fallback]
    L --> N[Answer + source references]
    M --> N
    N --> B
```

See [the architecture notes](docs/ARCHITECTURE.md) for the system flow.

## Technology

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite 6, Lucide |
| Backend API | Python 3.11+, FastAPI, Uvicorn |
| Data layer | SQLAlchemy, SQLite by default, PostgreSQL via `DATABASE_URL` |
| PDF processing | PyMuPDF |
| Embeddings and retrieval | Sentence Transformers, NumPy, cosine similarity |
| Optional answer generation | OpenAI API (default model: `gpt-4o-mini`) |
| Authentication | bcrypt password hashing, JWT bearer tokens |
| Hosting | Railway frontend, FastAPI backend and PostgreSQL |

## Run locally on Windows

**Quick start:** install Python 3.11+ and Node.js 22+, then double-click `START_ON_WINDOWS.bat` in the repository folder. It creates the Python environment, installs dependencies, prepares the local environment file, and starts the API and website in separate terminal windows.

- Website: http://localhost:5173
- API health: http://localhost:8000/api/health
- Interactive API documentation: http://localhost:8000/docs

Keep both terminal windows open while using the app. The first installation and first embedding-model download can take several minutes and need an internet connection.

### Manual setup

**Backend terminal**
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Copy .env.example to .env and edit values if needed
uvicorn app.main:app --reload --port 8000
```

**Frontend terminal**
```bash
cd frontend
npm install
npm run dev
```

The frontend uses `VITE_API_URL`; its local default is `http://localhost:8000`.

## First-time usage

1. Open http://localhost:5173 and register a test account.
2. Sign in and open **Brochure library**.
3. Upload an official Hyundai PDF brochure with selectable text.
4. Wait until its status is **ready**.
5. Open **AI Consultant** and ask a question covered by the uploaded brochure.
6. Check the returned source filename and page number.

**Important:** The app includes a curated shared ALCAZAR reference based on Hyundai India's official brochure, so basic ALCAZAR questions can be answered even when a user's private library is empty. This is a text knowledge set, not the complete brochure PDF; check the linked official brochure for full feature tables, footnotes, current model-year details and dealer availability. For other Hyundai models or additional detail, upload the relevant official brochure. Scanned/image-only PDFs are not OCR-processed by the current implementation and may fail indexing.

## Optional AI-generated answers

Set `OPENAI_API_KEY` in `backend/.env` to enable synthesized answers. `OPENAI_MODEL` is optional and defaults to `gpt-4o-mini`. Without an API key, the application uses a passage-based fallback. Never commit API keys or real secrets.

## API endpoints

| Method | Endpoint | Purpose | Authentication |
|---|---|---|---|
| GET | `/api/health` | Health check | No |
| GET | `/api/knowledge` | Shared Hyundai reference metadata | No |
| POST | `/api/auth/register` | Create account | No |
| POST | `/api/auth/login` | Sign in | No |
| GET | `/api/documents` | List the signed-in user's PDFs | Yes |
| POST | `/api/documents` | Upload and index a PDF | Yes |
| DELETE | `/api/documents/{document_id}` | Delete an owned PDF | Yes |
| POST | `/api/chat` | Ask a brochure-grounded question | Yes |

## Repository guide

- `frontend/` — React application and Vite configuration
- `backend/app/` — FastAPI routes, authentication, database models and RAG pipeline
- `backend/requirements.txt` — Python dependencies
- `docs/ARCHITECTURE.md` — architecture flow
- `docs/DEMO_SCRIPT.md` — short project demonstration script
- `docs/PROJECT_REVIEW.md` — college review and viva preparation
- `docs/DEPLOYMENT.md` — Railway deployment and operations
- `START_ON_WINDOWS.bat` — Windows quick-start script

## Current limitations and next improvements

- Scanned PDFs need OCR; current extraction reads selectable PDF text.
- The embedding model is downloaded on first use and requires adequate memory.
- The default local database is SQLite; hosted use should use a persistent PostgreSQL service.
- Railway deployment health is monitored in the Railway project; configure database backups and monitoring before production use.
- Uploaded original PDFs are currently written to the backend container's configured upload directory; because no persistent volume/object storage is attached, original files may be lost on redeploy. Extracted text chunks and metadata remain in PostgreSQL.
- Add persistent file storage, database backups, rate limiting, monitoring and automated regression tests before treating the service as production-hardened.
- Future improvements: expand the shared reference across Hyundai models and model years, OCR, automated brochure metadata extraction, richer vehicle/variant filters, evaluation datasets, automated API tests, and persistent object storage.

## Deployment

The live application is deployed on Railway: [Open Hyundai Automotive Assistant](https://hyundai-frontend-production-85875428.up.railway.app). The backend API is at `https://hyundai-backend-production-0177abc5.up.railway.app`; its health route is `/api/health`. Railway production uses the `hyundai-frontend`, `hyundai-backend` and `Postgres` services. See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for the deployed architecture and operational notes.

## Academic / product note

This is an independent educational project and is **not affiliated with, endorsed by, or an official product of Hyundai Motor Company**. Use official brochures as the source of vehicle facts. Do not treat generated answers as a substitute for official dealer or manufacturer confirmation.
