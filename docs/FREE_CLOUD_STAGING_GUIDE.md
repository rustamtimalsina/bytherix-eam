# Bytherix EAM — Free Cloud Staging Deployment Guide

Deploy Bytherix EAM for **$0/month** using:
- **Database:** Neon (Free PostgreSQL + `pgvector`)
- **Backend API:** Render (Free Python Web Service via `render.yaml`)
- **Frontend UI:** Vercel (Free Next.js hosting via `frontend/vercel.json`)

---

## 1. Create Free PostgreSQL Database (Neon)
1. Sign in at [neon.tech](https://neon.tech) and create a new project (`bytherix-eam-staging`).
2. Open the Neon SQL Editor and enable `pgvector`:
   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   ```
3. Copy your connection string and replace `postgresql://` with `postgresql+psycopg://` (required by SQLAlchemy + psycopg3):
   ```text
   postgresql+psycopg://<user>:<password>@<host>/<db>?sslmode=require
   ```

---

## 2. Deploy Backend API (Render)
1. Push your latest `main` branch to GitHub.
2. Go to [render.com](https://render.com) → **New +** → **Blueprint** → select `rustamtimalsina/bytherix-eam`.
3. Render automatically reads `render.yaml`. Fill in the prompted environment variables:
   - `DATABASE_URL`: Your Neon `postgresql+psycopg://...` string
   - `FRONTEND_URL`: `https://your-app.vercel.app` (update after Step 3)
   - `LLM_API_KEY`: Your OpenAI or Gemini OpenAI-compatible key (optional; falls back to grounded extractive mode if unset)
4. Wait for deploy and verify `https://<your-render-service>.onrender.com/health` returns `200 OK`.

---

## 3. Deploy Frontend Console (Vercel)
1. Go to [vercel.com](https://vercel.com) → **Add New Project** → import `rustamtimalsina/bytherix-eam`.
2. Set **Root Directory** to `frontend`.
3. Add Environment Variable:
   - `NEXT_PUBLIC_API_URL` = `https://<your-render-service>.onrender.com/api/v1`
4. Click **Deploy**.
5. Once live, copy your Vercel URL back into Render's `FRONTEND_URL` env var.
