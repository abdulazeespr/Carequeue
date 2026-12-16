# CareQueue

Hospital appointment booking with a chat assistant. Patients sign in with name and phone,
then ask which doctors are available, book one, and check their token number.
Admins manage doctors and schedules.

**Status:** demo project. Phases 0 to 3 (setup, sign-in, admin, booking) are in place. The chat assistant is next.

| Document | What it answers |
|---|---|
| [Discussion](docs/DISCUSSION.md) | Name, key decisions, risks, open questions |
| [PRD](docs/PRD.md) | What we build and for whom |
| [Tech stack](docs/TECH_STACK.md) | What we build it with, and why |
| [Spec](docs/SPEC.md) | Data model, API, agent design, business rules |
| [Phases](docs/PHASES.md) | Build order and exit checks |

Folders: `backend/` (FastAPI + agent), `frontend/` (Next.js app), `docs/`.

## Run

Needs Docker.

```bash
cp .env.example .env    # then fill in JWT_SECRET, ADMIN_PHONE and ADMIN_PASSWORD
docker compose up --build
docker compose exec backend python -m app.seed_admin    # once, in a second terminal
```

- Patient sign-in: http://localhost:3000/login
- Admin sign-in: http://localhost:3000/admin/login
- API docs: http://localhost:8000/docs
- Tests: `docker compose exec backend pytest`
