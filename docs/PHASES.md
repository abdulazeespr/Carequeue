# CareQueue: Phases

Each phase ends with something you can try.

| Phase | Build | Done when |
|---|---|---|
| 0. Setup | Docker Compose, FastAPI and Next.js skeletons with the folder layout in the spec, `.env.example` | One command starts all three; health check works through `/api`; a test stream is not buffered |
| 1. Data and auth | Tables, migrations, both logins, roles, admin seed | Patient and admin can sign in; role tests pass |
| 2. Admin | Doctors, schedules, sessions, bookings screens | Admin adds a doctor and next week's sessions appear |
| 3. Booking core | Booking service and REST routes, no AI yet | Parallel booking test passes |
| 4. Chat agent | LangGraph, tools, streaming chat UI, Confirm card, LangSmith | All patient stories work by chat; evaluation set of about 20 conversations passes (done) |
| 5. Hardening | Masking, message limits, errors, end-to-end test, run guide | Spec test list passes on a clean machine (done) |

After the MVP: reminders, live queue, local languages, family members,
payments.
