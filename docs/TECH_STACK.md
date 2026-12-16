# Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS | Chat and admin pages in one app |
| Data fetching | TanStack Query; SSE for chat streaming | Little code, live replies |
| Backend | Python 3.12, FastAPI, Pydantic | Typed, async, automatic API docs |
| Database | PostgreSQL 16 | Transactions and constraints keep tokens correct |
| ORM, migrations | SQLAlchemy 2 (async, `asyncpg`), Alembic | Standard pairing |
| Agent flow | LangGraph | Tool loop, saved chat state, pause for Confirm |
| Model and tools | LangChain (`langchain-anthropic`) | Provider can be swapped by config |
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
Set by the `LLM_MODEL` environment variable. Prices are USD per 1M tokens (input / output),
from a reference cached 2026-11-03; confirm before budgeting.

| Model ID | Price | Use |
|---|---|---|
| `claude-opus-5-5` | 4 / 20 | Default |
| `claude-sonnet-5-5` | 2 / 10 | Cheaper option |
| `claude-haiku-5-5` | 0.10 / 0.50 (prompts up to 100K) | Cheapest option |

Run the same evaluation set on each in Phase 4 and choose on quality and cost.
Another provider also works through LangChain if you prefer one.

## Left out on purpose
Redis, Celery, vector database (there are no documents to search), Kubernetes, microservices.
