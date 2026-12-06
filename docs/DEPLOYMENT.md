# Deployment

The repository is configured for a Vercel frontend and Render API/database.

## 1. Deploy the backend on Render

1. Open https://render.com and sign in.
2. Choose **New → Blueprint** and select this GitHub repository.
3. Render reads the root `render.yaml` and creates the API service and PostgreSQL database.
4. In the API service environment, set `CORS_ORIGINS` to the exact Vercel site origin after the frontend is deployed (for example, `https://your-project.vercel.app`; no trailing slash).
5. Set `OPENAI_API_KEY` only if AI-generated synthesis is wanted. The API can run without it, using its extractive brochure-passage fallback.
6. Wait for the API deploy to finish, then verify `https://YOUR-API.onrender.com/api/health` returns JSON with status `ok`.

The Render free PostgreSQL database is temporary and may expire under Render's free-tier policy. The free web service can sleep when idle. This configuration is suitable for a demonstration, not a dependable production service. Upgrade to a paid database/service and configure backups before real users depend on it. Uploaded PDFs are processed into database chunks; the temporary upload file is not required for later retrieval.

## 2. Deploy the frontend on Vercel

1. Open https://vercel.com and choose **Add New → Project**.
2. Import `sreevaishnavi693/Hyundai-Automotive-Assistant`.
3. Set **Root Directory** to `frontend`.
4. Framework preset: **Vite**. Build command: `npm run build`. Output directory: `dist`.
5. Add environment variable `VITE_API_URL` with the full Render API origin, such as `https://YOUR-API.onrender.com` (no trailing slash).
6. Deploy.

## 3. Finish the connection

After Vercel gives the site URL, set Render's `CORS_ORIGINS` to that exact origin and redeploy the API. Then open the Vercel site and test registration, login, PDF upload, document indexing, chat answers and logout.

## Important operating notes

- Upload official Hyundai PDF brochures in the app before asking vehicle-specific questions.
- The backend downloads the sentence-transformers embedding model on first use; first PDF indexing can take time and requires sufficient memory.
- Never commit real API keys, passwords, or JWT secrets. Render generates the JWT secret; enter any optional OpenAI key only in Render's private environment settings.
- Free Render PostgreSQL instances are temporary; use a paid persistent database with backups for production.
- This is an independent information assistant, not an official Hyundai service.
