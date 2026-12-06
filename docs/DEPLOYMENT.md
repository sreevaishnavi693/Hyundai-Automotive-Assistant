# Deployment

## Live Railway deployment

The application is deployed from the public GitHub repository `sreevaishnavi693/Hyundai-Automotive-Assistant` on the Railway **production** environment.

| Component | Railway service | Public URL |
|---|---|---|
| React + Vite frontend | `hyundai-frontend` | https://hyundai-frontend-production-85875428.up.railway.app |
| FastAPI backend | `hyundai-backend` | https://hyundai-backend-production-0177abc5.up.railway.app |
| PostgreSQL | `Postgres` | Private Railway connection |

The frontend is served by Vite Preview on port 8080. The backend runs Uvicorn on Railway's `$PORT` and exposes `/api/health`. The frontend uses `VITE_API_URL` to reach the backend, and the backend's `CORS_ORIGINS` is restricted to the deployed frontend origin.

## Verify the deployment

1. Open the frontend URL above.
2. Register a new account or sign in with an existing account.
3. Open the brochure library. The shared Hyundai ALCAZAR reference should be shown separately from personal uploads.
4. Ask **“What are the differences between Alcazar variants?”**. This built-in shared reference does not require a private brochure upload.
5. Upload a text-based Hyundai PDF and confirm its status changes to ready.
6. Ask a question covered by that PDF and inspect the returned source information.
7. Sign out and sign back in to verify the account session flow.

The latest frontend and backend deployments are marked successful in Railway, both app replicas are online, and Railway's backend health check returned HTTP 200. Earlier production smoke requests for account registration, private document listing and chat also returned successful HTTP responses. A manual browser acceptance pass should still be performed after any UI changes.

## Railway environment variables

Backend:
- `DATABASE_URL`: Railway PostgreSQL reference variable.
- `JWT_SECRET`: long random signing secret; never commit it.
- `CORS_ORIGINS`: exact frontend origin, without a trailing slash.
- `UPLOAD_DIR`: directory used for original uploaded PDFs.
- `MAX_UPLOAD_MB`: upload size limit (25 MB in the current deployment).
- `PYTHON_VERSION`: pinned to Python 3.11.11.
- `OPENAI_API_KEY`: optional. When absent, the app returns relevant source passages as an extractive fallback rather than synthesized prose.
- `OPENAI_MODEL`: optional; defaults to `gpt-4o-mini`.

Frontend:
- `VITE_API_URL`: backend public origin, without a trailing slash.

Do not paste secrets into chat or commit them to GitHub. Change secrets through Railway's private variable settings.

## Storage and reliability notes

PostgreSQL stores users, document metadata and extracted text chunks. The original uploaded PDF is written to `UPLOAD_DIR`, which is backed by the `hyundai-upload-storage` Railway persistent volume (500 MB) mounted at `/tmp/hyundai-uploads` in the production backend. The volume survives backend container replacement. Monitor capacity and migrate to object storage if the brochure library outgrows 500 MB. Configure regular PostgreSQL backups separately; the file volume does not back up the database.

Configure regular PostgreSQL backups before production use. Add rate limiting, monitoring, automated API tests and browser-based end-to-end tests before inviting broad external use.

## Local development

Backend:
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Frontend:
```bash
cd frontend
npm install
npm run dev
```

Local frontend: http://localhost:5173  
Local API health: http://localhost:8000/api/health  
Interactive API documentation: http://localhost:8000/docs

## Important limitations

- The built-in shared knowledge corpus currently covers selected Hyundai ALCAZAR brochure details, not every Hyundai model or every model year.
- Scanned/image-only PDFs are not OCR-processed.
- The embedding model is downloaded on first use and requires network access and sufficient memory.
- Without an OpenAI API key, chat uses an extractive passage fallback.
- This is an independent educational project, not an official Hyundai service.
