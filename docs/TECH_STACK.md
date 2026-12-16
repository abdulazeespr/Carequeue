# Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS | Chat and admin pages in one app |
| Data fetching | TanStack Query; SSE for chat streaming | Little code, live replies |
| Backend | Python 3.12, FastAPI, Pydantic | Typed, async, automatic API docs |
| Database | PostgreSQL 16 | Transactions and constraints keep tokens correct |
| ORM, migrations | SQLAlchemy 2 (async, `asyncpg`), Alembic | Standard pairing |
| Agent flow | LangGraph | Tool loop, saved chat state, pause for Confirm |
| Model and tools | LangChain (`langchain-google-genai`) | Provider can be swapped by config |
| Tracing, evals | LangSmith | See every tool call, run test conversations |
| Auth | JWT in an httpOnly cookie, issued by FastAPI; Argon2 hash for admin password | No extra service |
| Tests | pytest, Playwright (one end-to-end flow) | |
| Run | Docker Compose (db, backend, frontend) | One command on any machine |

Pin exact library versions when Phase 0 starts.

## How Next.js and FastAPI connect
Next.js is the frontend only; all business logic and the agent live in FastAPI. A Next.js
rewrite forwards `/api/*` to FastAPI, so the browser sees one origin and needs no CORS
setup. Phase 0 checks that chat streaming is not buffered through the rewrite.

## Model
Google Gemini, chosen for its free tier. Set by the `LLM_MODEL` environment variable; the key
is `GOOGLE_API_KEY`, created in Google AI Studio.

| Model ID | Use |
|---|---|
| `gemini-3.5-flash-lite` | Default: passed all 20 test conversations on 2026-12-16 |
| `gemini-3.8-flash` | Alternative: returned 503 and 504 errors in testing that day |

Checked on Google's pricing and models pages on 2026-12-16. Free-tier request limits are not
published there; testing hit a limit of 15 requests a minute on the default model. One chat message can use several model
requests (one per tool step). Content sent on the free tier is used to improve Google's
products, so use made-up data only.

## Left out on purpose
Redis, Celery, vector database (there are no documents to search), Kubernetes, microservices.
