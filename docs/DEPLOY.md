# Deploying: Vercel, Render and Neon

The frontend runs on Vercel, the backend on Render and the database on Neon.
Demo only: use made-up data. Anyone with the link can sign in and use the Gemini free limit.

## 1. Database (Neon)

1. Create a project in the **Singapore** region.
2. Copy the **direct** connection string (connection pooling off).
3. Change `postgresql://` to `postgresql+asyncpg://` and delete everything from `?` onwards.

```
postgresql+asyncpg://USER:PASSWORD@HOST/DBNAME
```

## 2. Backend (Render)

Create a **Web Service** from the GitHub repository.

| Setting | Value |
|---|---|
| Language | Docker |
| Region | Singapore |
| Root Directory | `backend` |
| Dockerfile Path | `./Dockerfile.prod` |
| Instance Type | Free |

Environment variables:

| Name | Value |
|---|---|
| `DATABASE_URL` | the string from step 1 |
| `JWT_SECRET` | a new one, from `openssl rand -hex 32` |
| `GOOGLE_API_KEY` | your key |
| `COOKIE_SECURE` | `true` |
| `LANGSMITH_API_KEY` | optional |

Tables are created when the service starts. Check `https://YOUR-SERVICE.onrender.com/health`.

## 3. First admin

Run once on your own computer, after the backend is up. It uses `ADMIN_PHONE` and
`ADMIN_PASSWORD` from your local `.env`, so choose a strong password first.

```bash
docker compose run --rm --no-deps -e DATABASE_URL="THE-STRING-FROM-STEP-1" backend python -m app.seed_admin
```

To add six made-up doctors with weekly schedules:

```bash
docker compose run --rm --no-deps -e DATABASE_URL="THE-STRING-FROM-STEP-1" backend python -m app.seed_demo
```

For the demo admin listed in the README, add
`-e ADMIN_PHONE=9000000001 -e ADMIN_PASSWORD=...` to the `seed_admin` command.

## 4. Frontend (Vercel)

Set `BACKEND_URL` to `https://YOUR-SERVICE.onrender.com` (no slash at the end), then
**redeploy**. The address is read at build time.

Then sign in as admin and add a doctor and a schedule.

## Good to know

- A free Render service sleeps after 15 idle minutes. The first request then takes about a minute,
  and may fail once. Try again.
- Keep one instance. The chat lock and the message limit are kept in memory.
