# Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | React, Vite, TypeScript, Tailwind CSS | Simple single-page app for chat and admin |
| Data fetching | TanStack Query; SSE for chat streaming | Little code, live replies |
| Backend | Python 3.12, FastAPI, Pydantic | Typed, async, automatic API docs |
| Database | PostgreSQL 16 | Transactions and constraints keep tokens correct |
| ORM, migrations | SQLAlchemy 2, Alembic | Standard pairing |
| Agent flow | LangGraph | Tool loop, saved chat state, pause for Confirm |
| Model and tools | LangChain (`langchain-anthropic`) | Provider can be swapped by config |
| Tracing, evals | LangSmith | See every tool call, run test conversations |
| Auth | JWT; Argon2 password hash for admin | No extra service |
| Tests | pytest, Playwright (one end-to-end flow) | |
| Run | Docker Compose (db, backend, frontend) | One command on any machine |

Pin exact library versions when Phase 0 starts.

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
