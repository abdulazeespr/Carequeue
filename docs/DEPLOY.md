# Deploying: Vercel, Render and Neon

The frontend runs on Vercel, the backend on Render and the database on Neon. The optional voice
worker runs on LiveKit Cloud.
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

## 5. Voice (optional)

Deploy the backend and frontend first: the backend creates the tables the worker needs.

1. In Render, add `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` to the backend.
2. Install the LiveKit CLI and sign in to the same LiveKit project:

   ```bash
   curl -sSL https://get.livekit.io/cli | bash
   lk cloud auth
   ```

3. Create `backend/.env.voice` (git ignores it) with the worker's secrets. LiveKit sets the three
   `LIVEKIT_` values itself, so leave them out.

   ```
   DATABASE_URL=the string from step 1
   JWT_SECRET=the same as in Render
   GOOGLE_API_KEY=your key
   LLM_MODEL=gemini-3.5-flash-lite
   ```

4. Create the agent. `ap-south` is Mumbai; the region cannot be changed later.

   ```bash
   cd backend
   ./deploy-voice.sh create --region ap-south --secrets-file .env.voice
   ```

5. Open the site, sign in as a patient and press "Talk to the assistant".

After changing the code, run `./deploy-voice.sh deploy`. To read the logs, run
`lk agent logs` in `backend/.voice-build`.

Stop your local voice worker (`docker compose stop voice`) while testing the live site. Both
register under the same name in one LiveKit project, so a call could go to either. For regular
local work, use a second LiveKit project.

## Good to know

- A free Render service sleeps after 15 idle minutes. The first request then takes about a minute,
  and may fail once. Try again.
- Limits: 10 messages a minute, typed and spoken together; 5 voice calls a day per patient, each
  up to 5 minutes. Change them with `CHAT_MESSAGES_PER_MINUTE`, `VOICE_CALLS_PER_DAY` (backend)
  and `VOICE_CALL_MINUTES` (worker).
- A free LiveKit agent sleeps when unused, so the first call can take 10 to 20 seconds.
