# CareQueue

Hospital appointment booking with a chat assistant. A patient signs in with name and phone,
asks which doctors are available, books one and gets a token number. An admin manages
doctors, schedules and bookings.

> **Demo project. Use made-up data only.** Patients sign in with name and phone number and no
> one-time code, so anyone who knows both can open that account. Chat messages are sent to
> Google Gemini, whose free tier may use them to improve Google products.

## Demo accounts

For the deployed demo. Use made-up data only.

| Account | Page | Sign in with |
|---|---|---|
| Admin | `/admin/login` | Phone `9000000001`, password `Demo-2fb1bc5efa35` |
| Patient | `/login` | Name `Demo Patient`, phone `9000000002` |

A new database does not have these. See [Deployment](docs/DEPLOY.md).

## Features

**Patients**
- Chat to find doctors by name, specialty or date
- Book or cancel, with a Confirm button before anything is saved
- See token numbers in the chat and in "My bookings"

**Admins**
- Add and edit doctors and their weekly schedules
- Cancel or reopen a date
- View bookings and mark them completed or cancelled

## Tech stack

| Layer | Choice |
|---|---|
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS |
| Backend | Python 3.12, FastAPI, Pydantic |
| Database | PostgreSQL 16, SQLAlchemy 2 (async), Alembic |
| Agent | LangGraph, LangChain, Google Gemini |
| Tracing | LangSmith (optional) |
| Run | Docker Compose |

## How it works

```
Next.js  --/api-->  FastAPI
                      |-- REST routes ------------> use cases --> PostgreSQL
                      |-- chat --> LangGraph agent --> tools ----^
```

- Chat and REST call the same use cases, so booking rules are identical.
- The server sets the patient's identity. The model cannot choose it.
- Token numbers come from the database under a row lock, so two people never get the same one.

## Quick start

Needs Docker and a free [Google AI Studio](https://aistudio.google.com) key.

```bash
git clone https://github.com/abdulazeespr/Carequeue.git
cd Carequeue
cp .env.example .env
```

Fill in `.env`:

| Variable | What it is |
|---|---|
| `JWT_SECRET` | 32 characters or more, for example from `openssl rand -hex 32` |
| `ADMIN_PHONE`, `ADMIN_PASSWORD` | First admin: 10 digit phone, password of 8 or more characters |
| `GOOGLE_API_KEY` | For the chat assistant |
| `LANGSMITH_API_KEY` | Optional, for tracing |

```bash
docker compose up --build
docker compose exec backend python -m app.seed_admin    # once, in a second terminal
```

| Page | Address |
|---|---|
| Patient sign-in | http://localhost:3000/login |
| Admin sign-in | http://localhost:3000/admin/login |
| API docs | http://localhost:8000/docs |

A new database is empty. Sign in as admin and add a doctor and a schedule first.

The chat accepts 10 messages a minute from each patient (`CHAT_MESSAGES_PER_MINUTE`).
The browser test needs the app running and the admin seeded, and leaves a demo doctor behind.

## Tests

```bash
docker compose exec backend pytest                           # no model calls
docker compose exec backend python -m evals.run --delay 10   # 20 chats with the real model
docker compose run --rm e2e                                  # browser test, uses the real model
```

## Project layout

```
backend/app/
  domain/          entities and booking rules
  application/     use cases
  infrastructure/  database, security, model, tracing
  api/             FastAPI routes
  agent/           LangGraph graph and tools
backend/tests/     automated tests
backend/evals/     chat test conversations
frontend/src/      Next.js pages and features
e2e/               browser test
docs/              planning documents
```

## Documentation

| Document | What it covers |
|---|---|
| [Product requirements](docs/PRD.md) | Users, stories, screens, scope |
| [Technical spec](docs/SPEC.md) | Data model, API, agent, booking rules |
| [Architecture and learnings](docs/ARCHITECTURE.md) | How the parts fit, why, and lessons |
| [Tech stack](docs/TECH_STACK.md) | Choices and reasons |
| [Phases](docs/PHASES.md) | Build plan |
| [Deployment](docs/DEPLOY.md) | Vercel, Render and Neon |
| [Voice plan](docs/VOICE.md) | Voice assistant: decisions, limits, how to run |
| [Discussion](docs/DISCUSSION.md) | Decisions, risks, open questions |

## Status

All phases (0 to 5) are done: the MVP is complete.
