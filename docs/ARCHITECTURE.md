# CareQueue: Architecture and Learnings

How the system is built, why, and what went wrong along the way. Written 2026-12-30, after the
voice assistant was built (pull request #1). The data model, API list and booking rules are in
[SPEC.md](SPEC.md).

## 1. The parts

```
Browser
  |  pages, and /api/* rewritten to the backend
Next.js (Vercel) ----> FastAPI (Render) -----------------+
  |                      |- REST routes --> use cases --|--> PostgreSQL (Neon)
  |                      |- /chat --------> agent ------|        ^
  |                      |- /voice/token                |        |
  |                                          Gemini <---+        |
  |  audio, captions, taps                                       |
  +---- LiveKit Cloud <----> voice worker (LiveKit Cloud) -------+
                              speech to text -> agent -> text to speech
```

| Process | Job | Keeps state in |
|---|---|---|
| Next.js | Pages; passes `/api` to the backend, so the browser sees one origin | Nothing |
| FastAPI | Sign-in, admin, booking, typed chat, voice passes, filling upcoming sessions | PostgreSQL |
| Voice worker | One job per call: hears, runs the agent, speaks | PostgreSQL |

The API and the worker are separate processes that share one codebase (`backend/app`) and one
database. **Anything both must agree on lives in PostgreSQL, not in memory.**

## 2. Code layers

```
backend/app/
  domain/          entities and booking rules, plain Python, no other layer imported
  application/     use cases (book, cancel, search) and repository interfaces
  infrastructure/  database, repositories, locks, limits, model, security, tracing
  api/             FastAPI routes
  agent/           LangGraph graph, tools, prompt, one-turn logic
  voice/           turn.py (no LiveKit imports, testable), worker.py (LiveKit wiring)
frontend/src/features/   auth, admin, chat, voice
```

REST, typed chat and voice all reach the same use cases, so booking rules cannot differ between
them.

## 3. How the main flows work

### Booking a token
Lock the session row (`SELECT ... FOR UPDATE`), check the rules, give `last_token + 1`, commit.
A unique index also allows only one active booking per patient in a session.

### One chat turn
The graph is `model -> tools -> model`. A tool that writes (`book_appointment`,
`cancel_appointment`) first reads a preview from the database, then pauses with a LangGraph
interrupt. The write happens only after Confirm.

- On resume the tool runs again from the top, so **nothing may be written before `interrupt`**.
- Tool calls run one at a time, so an earlier booking is not repeated on resume.
- The confirm card comes from the database, not from the model's words.
- Each card has an id, so an old card cannot approve a newer request.

### One voice call
1. The browser asks `POST /voice/token`. The API checks the login cookie and the call limits,
   and returns a pass for one new private room. The pass holds the user id.
2. LiveKit sends the worker to the room. The worker reads the user id from the caller's identity,
   never from speech.
3. `llm_node` is overridden to call `voice/turn.py`, which runs the same agent on the same
   conversation as typed chat.
4. For a booking, the worker tells the browser that the chat changed. The browser reloads the
   card from `/chat/history`.
5. The tap goes to the worker over LiveKit RPC with the card id. The worker checks the caller
   and the id, writes, and speaks the result.

## 4. Decisions and why

| Decision | Why | Cost |
|---|---|---|
| The server sets the patient id | The model and speech cannot choose whose data is used | - |
| Confirm is a button, also in voice | A misheard "yes" cannot book | The call is not hands-free |
| Voice calls the graph directly, not LiveKit's LangGraph adapter | The adapter's docs did not cover pausing for Confirm | We maintain `llm_node` |
| PostgreSQL advisory lock for one turn per conversation | Works across the API and the worker | A connection is held for the turn |
| Transaction-level lock, not session-level | Released even if the process dies; safe behind a connection pooler | An open transaction during the turn |
| Limits counted in `usage_events` | Typed and spoken messages share them, and restarts do not reset them | A write per message |
| Card is reloaded from the server, not sent over the call | One source of truth | One extra request |
| The write after a tap runs in its own task | Cutting off the speech cannot cancel a booking | The worker waits for it on shutdown |

## 5. Learnings

**Testing**
- All backend tests passed before the worker had ever run with the real agent. Fakes cover the
  rules; only a real call covers settings, containers, LiveKit and speech.
- A real spoken test needs no person: synthesize a WAV with silence before the question, then
  start Chrome in Playwright with `--use-fake-device-for-media-stream` and
  `--use-file-for-fake-audio-capture=/path/q.wav%noloop`. It uses LiveKit credit and Gemini
  requests.

**Docker**
- `docker compose restart` keeps the old environment. After changing `.env` or
  `docker-compose.yml`, run `docker compose up -d <service>`.

**LiveKit**
- It replies to speech only when a model is set, even if `llm_node` is overridden. The worker
  sets a placeholder that is never called.
- Sessions are recorded unless started with `record=False`.
- RPC from the browser needs `can_publish_data` in the pass. Allowing data also opens LiveKit's
  text input, so the worker turns that off.
- Speaking before the patient finishes (`preemptive_generation`) would save unfinished text to
  the chat, so it is off.
- `lk` needs a file named `Dockerfile`; `backend/deploy-voice.sh` builds a folder for it.

**Secrets**
- A Pydantic settings error prints input values by default. `hide_input_in_errors=True` stops
  `.env` values reaching the logs.

## 6. Known limits

| Area | Limit |
|---|---|
| Deployment | The LiveKit Cloud deployment and voice on the live site are untested |
| Voice | Interrupting or hanging up during a booking is untested |
| Voice | After a tap the result is spoken twice: the saved notice, then the model's reply |
| Voice | Doctor names are not given to speech to text, so they may be misheard |
| Voice | English only |
| Logs | Phone masking in the voice worker's logs has not been checked |
| Sign-in | Patients have no one-time code. Demo data only |
| Cost | Free plans: the services sleep, and Gemini and LiveKit have low limits |
| Automation | The pull request's checks only build the frontend; run the tests yourself |

## 7. Where to change things

| To change | Look in |
|---|---|
| A booking rule | `domain/rules.py`, `application/booking.py` |
| What the assistant says or does | `agent/prompt.py`, `agent/tools.py` |
| Spoken behaviour | `voice/turn.py`, `voice/worker.py` |
| Limits | `infrastructure/config.py`, `infrastructure/usage.py` |
| Database tables | `infrastructure/models.py`, then a new file in `backend/migrations/versions` |
| Voice buttons and captions | `frontend/src/features/voice` |

Tests and run commands are in the [README](../README.md), deployment in [DEPLOY.md](DEPLOY.md),
and the voice plan in [VOICE.md](VOICE.md).
