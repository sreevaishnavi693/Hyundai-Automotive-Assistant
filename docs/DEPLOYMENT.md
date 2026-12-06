# Deployment checklist

## API service
1. Create a Python web service with root directory `backend`.
2. Build command: `pip install -r requirements.txt`
3. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Configure `JWT_SECRET`, `DATABASE_URL`, `OPENAI_API_KEY`, `OPENAI_MODEL`, `CORS_ORIGINS`, `UPLOAD_DIR`, and `MAX_UPLOAD_MB`.
5. Use a persistent disk for uploaded PDFs if using local file storage, or replace with private object storage. For production, use PostgreSQL.

## Frontend
1. Import the repository into Vercel or Netlify with root directory `frontend`.
2. Build command: `npm run build`; output directory: `dist`.
3. Set `VITE_API_URL` to the deployed API URL (no trailing slash).
4. Add the frontend origin to API `CORS_ORIGINS`.

## Production hardening before public launch
- Use HTTPS, rotate the JWT secret, configure a managed database and private object storage.
- Add rate limits, login throttling, email verification/password reset, malware scanning, audit logging, and backups.
- Configure deletion retention so removing a brochure deletes its stored file and indexed chunks.
- Test multi-user isolation and restore procedures.
