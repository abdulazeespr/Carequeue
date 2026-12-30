# CareQueue: Technical Spec (demo MVP)

## Architecture
```
Next.js app  --/api rewrite (REST, SSE)-->  FastAPI
                              |-- auth, admin, booking routes --> service layer --> PostgreSQL
                              |-- chat route --> LangGraph agent --> tools ------^
                                                     |-- LLM API
                                                     |-- LangSmith traces
```

## Code structure
A light version of clean architecture.

```
backend/app/
  domain/          entities and booking rules, plain Python
  application/     use cases (book, cancel, search) and repository interfaces
  infrastructure/  SQLAlchemy models and repositories, LLM, security
  api/             FastAPI routes and Pydantic schemas
  agent/           LangGraph graph and tools
frontend/src/
  app/             Next.js routes
  features/        auth, chat, admin
  lib/             API client
```

- `domain` imports nothing from the other layers; `application` imports only `domain`.
- `api/` and `agent/` call the same use cases, so chat and REST follow identical rules.
  Where this spec says "service layer", it means these use cases.
- SQLAlchemy stays inside `infrastructure`, including the token row lock (behind a
  repository method). Database models are mapped to domain entities.
- FastAPI dependency injection does the wiring.
- No interface for every class, no CQRS, no separate DI container.

## Data model
| Table | Main columns |
|---|---|
| `users` | id, name, phone (unique), role (`user`/`admin`), password_hash (admin only) |
| `doctors` | id, name, specialty, fee, is_active |
| `schedules` | id, doctor_id, weekday, start_time, end_time, max_tokens, is_active |
| `doctor_sessions` | id, doctor_id, schedule_id, date, start_time, end_time, max_tokens, last_token, status (`open`/`cancelled`) |
| `appointments` | id, session_id, patient_id, token_number, status (`booked`/`cancelled`/`completed`), created_at |
| `chat_threads` | id, user_id, created_at |

`schedules` is the weekly template; `doctor_sessions` is one real date, created from it for
the next 7 days (when a schedule is saved and once a day). LangGraph's Postgres
checkpointer stores chat state in its own tables.

Constraints: unique(`schedule_id`, `date`); unique(`session_id`, `token_number`);
unique(`session_id`, `patient_id`) where status = `booked`.

## Booking rules
1. In one transaction, lock the session row (`SELECT ... FOR UPDATE`).
2. Reject if cancelled, already ended, more than 7 days ahead, `last_token >= max_tokens`,
   or the patient already has a booking in that session.
3. `token_number = last_token + 1`; save both.
4. Cancelled token numbers are not reused.
5. Admin edits to a schedule do not move existing bookings. Cancelling a date cancels its
   bookings, and the patient sees that status in chat.
6. Sessions cover today and the next 6 days. Editing a schedule or deactivating a doctor
   replaces only dates that never issued a token; cancelled dates stay cancelled.
7. A cancelled date can be reopened, but its cancelled bookings stay cancelled.
8. One doctor cannot have overlapping active schedules on the same weekday.
9. A deactivated doctor or schedule takes no new bookings; existing ones remain.
10. Patients can cancel their own booking until the session ends.

## Sign-in rules
- Phone numbers are 10 digit Indian numbers; spaces, dashes and `+91` are accepted.
- Names are compared ignoring case and extra spaces.
- The session is a JWT in an httpOnly cookie, valid for 12 hours. The role is read from the
  database on every request.

## API
The browser adds the `/api` prefix; the rewrite removes it.

| Method and path | Role |
|---|---|
| `POST /auth/login` (name, phone) | public |
| `POST /auth/admin/login` (phone, password) | public |
| `GET /auth/me`, `POST /auth/logout` | signed in |
| `GET /admin/me` | admin |
| `GET /doctors`, `GET /doctors/{id}/sessions` | user |
| `GET /me/appointments`, `POST /me/appointments` | user |
| `POST /me/appointments/{id}/cancel` | user |
| `POST /chat` (SSE stream), `GET /chat/history` | user |
| `POST /chat/confirm` (approve or reject a pending action) | user |
| `POST /chat/new` | user |
| `POST /voice/token` (pass for one voice call, see [VOICE.md](VOICE.md)) | user |
| `GET/POST/PATCH /admin/doctors` | admin |
| `GET/POST/PATCH /admin/schedules` | admin |
| `GET /admin/sessions`, `PATCH /admin/sessions/{id}` | admin |
| `GET/PATCH /admin/appointments` | admin |

`POST /auth/login` must refuse admin accounts, otherwise the passwordless login would give
admin access. The first admin is created by a command-line seed script.

## Agent
Graph: `model -> tools -> model` until there is a final answer.

| Tool | Input | Returns |
|---|---|---|
| `search_doctors` | specialty?, name?, date? | doctors with open sessions and tokens left |
| `get_doctor_sessions` | doctor_id | next 7 days |
| `book_appointment` | session_id | token number (pauses for Confirm) |
| `get_my_appointments` | none | bookings with token, date, status |
| `cancel_appointment` | appointment_id | result (pauses for Confirm) |

- The current user id is injected by the server; the model cannot set it.
- `cancel_appointment` checks that the booking belongs to that user.
- Confirm uses a LangGraph interrupt. The write happens only after `POST /chat/confirm`.
- The system prompt covers: booking help only, no medical advice, emergency message,
  use tool results only, ask when a doctor name is ambiguous. Today's date is supplied
  each turn.
- If the model's free-tier limit is reached, the chat says so and asks to try again shortly.
- Keep chat history append-only; do not edit earlier messages.
- Limits: maximum tool steps per message, message length, and messages per minute.

## Frontend pages
| Route | Purpose |
|---|---|
| `/login` | Patient name and phone |
| `/chat` | Chat, confirm card, My bookings |
| `/admin/login` | Admin sign-in |
| `/admin/doctors`, `/admin/schedules`, `/admin/bookings` | Admin |

## Security (demo level)
Secrets in `.env` (never committed). Mask phone numbers in logs
and LangSmith traces. Every admin route checks the role on the server.

## Tests that must pass
- 50 parallel bookings on a 20-token session give exactly tokens 1 to 20.
- A patient cannot read or cancel another patient's booking, by API or by chat.
- A patient token cannot call admin routes.
- Nothing is booked without Confirm.
