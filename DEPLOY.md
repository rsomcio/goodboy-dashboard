# Deploying to Render

This app deploys as a single Render web service.
The FastAPI backend serves the built Vite frontend as static files from `web/dist/`.

## Prerequisites

- A GitHub account with this repo pushed to it.
- A Render account at https://render.com.
- A production Postgres database (Render Postgres, Supabase, Railway, etc.).
- A Google Cloud project with OAuth 2.0 credentials.

---

## Step 1 - Push to GitHub

If the repo is not already on GitHub:

```bash
git init
git add .
git commit -m "initial commit"
gh repo create goodboy-dashboard --private --source=. --push
```

---

## Step 2 - Create the Render service

1. Go to https://dashboard.render.com/new/web.
2. Connect your GitHub account if prompted.
3. Select the `goodboy-dashboard` repository.
4. Render will detect `render.yaml` automatically and pre-fill the build and start commands.
5. Click **Create Web Service**.

The build command installs frontend dependencies, builds the Vite app, then installs Python dependencies:

```
cd web && pnpm install && pnpm build && cd .. && pip install uv && uv sync --no-dev
```

The start command runs the FastAPI server on the port Render provides:

```
uv run uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

---

## Step 3 - Set environment variables

In the Render dashboard go to your service, then **Environment**, and add the following.
Variables marked `sync: false` in `render.yaml` are intentionally left blank - you must fill them in manually.

| Variable | Value |
|---|---|
| `DATABASE_URL` | Your production Postgres connection string |
| `GOOGLE_CLIENT_ID` | From Google Cloud Console (see Step 4) |
| `GOOGLE_CLIENT_SECRET` | From Google Cloud Console (see Step 4) |
| `SESSION_SECRET_KEY` | A random 32-byte hex string - generate with the command below |
| `APP_BASE_URL` | `https://<your-service-name>.onrender.com` |
| `LOG_LEVEL` | `INFO` (already set in render.yaml) |
| `APP_VERSION` | `0.1.0` (already set in render.yaml) |

To generate `SESSION_SECRET_KEY`:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Leave `FRONTEND_BASE_URL` unset in production.
It defaults to `APP_BASE_URL`, which is the correct behavior when the backend serves the frontend.

---

## Step 4 - Configure Google OAuth credentials

1. Go to https://console.cloud.google.com.
2. Select your project (or create one).
3. Navigate to **APIs & Services > Credentials**.
4. Click your OAuth 2.0 Client ID (or create one under **Create Credentials > OAuth client ID**, type: Web application).
5. Under **Authorized redirect URIs**, add:

```
https://<your-service-name>.onrender.com/api/auth/callback
```

6. Save.
7. Copy the **Client ID** and **Client Secret** into the Render environment variables from Step 3.

---

## Step 5 - Seed your user

Only emails in the `users` table can log in.
Before the first login, insert your row directly in the database:

```sql
INSERT INTO users (google_id, email)
VALUES ('', 'your@email.com');
```

Leave `google_id` as an empty string.
On your first successful Google login the backend will automatically populate it.

---

## Step 6 - Deploy

Push to your main branch - Render auto-deploys on every push.
Or click **Manual Deploy > Deploy latest commit** in the Render dashboard.

Monitor the build log in the Render dashboard.
The health check endpoint is `/api/health` - Render marks the deployment live once it returns `200`.

---

## Free plan note

Render free web services spin down after 15 minutes of inactivity.
The first request after a cold start can take 30-60 seconds.
Upgrade to the **Starter plan ($7/month)** to keep the service always on.

---

## Local development vs production differences

| Setting | Local dev | Production |
|---|---|---|
| `APP_BASE_URL` | `http://localhost:8000` | `https://<service>.onrender.com` |
| `FRONTEND_BASE_URL` | `http://localhost:5174` | (leave unset) |
| `SESSION_SECRET_KEY` | any string | random 32-byte hex |
| Cookie `Secure` flag | off (HTTP) | on (HTTPS) |
| Frontend served by | Vite dev server on port 5174 | FastAPI static files from `web/dist` |
