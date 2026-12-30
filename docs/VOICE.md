# CareQueue: Voice Plan

Status: **steps 1 to 4 are built, and step 5 except the live deployment.** Patients can call the
assistant from the chat page, ask about doctors, and book or cancel by tapping Confirm. To put it
on the deployed site, follow [DEPLOY.md](DEPLOY.md).

## Goal
On the chat page, a patient taps a mic button, talks to the assistant and hears the reply.
The same conversation shows as text. Booking still needs a tap on Confirm.

## Not in this version
Phone calls, saying "yes" to confirm, recordings, voice for admins, languages other than English.

## How it works
```
Browser --POST /api/voice/token--> FastAPI        login cookie checked, short-lived token returned
Browser <----audio (WebRTC)----> LiveKit Cloud <----audio----> voice worker (new Python process)
                                                                 speech to text
                                                                 conversation.send() --> PostgreSQL
                                                                 text to speech
```

The voice worker uses the same backend code as chat: same agent, tools and booking rules.
It connects out to LiveKit, so it needs no public address.

## Decisions
1. **LiveKit Cloud with LiveKit Agents (Python).** It provides audio transport, turn detection
   and interruptions. The server is open source, so it can be self-hosted later.
2. **Connect through `conversation.send()`, not LiveKit's LangGraph adapter.** The adapter's
   documentation does not cover pausing for Confirm, and it would skip our `notice` events.
   We override the voice agent's `llm_node` instead.
3. **Identity comes from the token.** FastAPI puts the user id in it after checking the login.
   The worker never takes identity from speech.
4. **Confirm stays a button.** The tap goes to the worker (LiveKit RPC) with the card id, so
   the result can be spoken. The worker checks the caller and the card id, as `/chat/confirm`
   does. The card itself is not sent over the call: the worker tells the browser that the chat
   changed, and the browser reloads it from the server, as typed chat does.
5. **Voice and typed chat share one conversation thread.**

## Chat events in voice
| Event | What the patient gets |
|---|---|
| `text` | Spoken as it arrives, and shown |
| `confirm` | Card shown; "Please check the details on the screen, then press Confirm or No" |
| `notice` | Spoken and shown |
| `error` | Spoken and shown |

## Risks
| Risk | Handling |
|---|---|
| LiveKit starts the model before the patient has finished speaking (on by default), which would write unfinished turns to the saved chat | Turn `preemptive_generation` off |
| Voice and typed chat run at the same time; today's lock is in FastAPI's memory | Replace it with a PostgreSQL lock |
| Patient interrupts while a booking is being saved | Make the turn after Confirm uninterruptible |
| Patient speaks while a card is waiting | Do not run the agent; ask them to press Confirm or No |
| Doctor names are misheard | Give the names to speech to text, if the provider allows it; show the transcript; card shows database values |
| Gemini free limit (15 requests a minute seen in testing) | Speak the existing friendly message |
| Voice credit is used up | Limit session length and sessions per patient; text chat keeps working |
| Audio goes to LiveKit and the speech provider | Tell the patient before the mic starts; made-up data only; no recordings |

## Cost (LiveKit free plan, checked 2026-12-28)
| Item | Each month |
|---|---|
| Agent session time | 1,000 minutes |
| Speech and model credit | $2.50, about 50 minutes by LiveKit's estimate |
| Conversations at once | 5 |
| Agents hosted by LiveKit | 1 |

At the monthly limits, requests fail instead of being billed. The next plan starts at $50 a month.
After idle time a hosted agent can take 10 to 20 seconds to join.

## Steps
Each step ends with something you can try.

| Step | Build | Done when |
|---|---|---|
| 1. Hello agent | Voice worker in Docker Compose, speech providers chosen | It answers you in LiveKit's test page |
| 2. Mic button | `POST /voice/token`, mic, mute and end buttons on `/chat` | You talk to it from CareQueue; signed-out users get no token |
| 3. Real agent | `conversation.send()` in the worker, short spoken replies, PostgreSQL lock | "Who is available on Friday?" gives the right doctors |
| 4. Booking | Confirm card over RPC, spoken result | Booking and cancelling work; nothing is saved without a tap |
| 5. Finish | Limits, tests, deployment guide | Tests below pass; it works on the deployed site |

## Run voice
Set the three `LIVEKIT_` values and `GOOGLE_API_KEY` in `.env`, then:

```bash
docker compose --profile voice up --build voice
```

With the app running too (`docker compose up --build`), sign in as a patient and press "Talk to the
assistant" on the chat page. The Agent Console in LiveKit Cloud also works: the agent is
`carequeue-voice`.

Restart the worker after changing its code. After changing `.env` or `docker-compose.yml`, run
`docker compose --profile voice up -d voice` instead, because a restart keeps the old values.
Each session uses some of the free credit.

It uses Deepgram Nova-3 (Indian English) to hear, the CareQueue agent to answer and Deepgram
Aura-2 to speak. Speech goes through LiveKit; the agent calls Gemini with `GOOGLE_API_KEY`.
Session recording is on by default in LiveKit, so the worker turns it off.

A PostgreSQL lock allows one turn at a time per conversation, typed or spoken.

The entry pass from `POST /voice/token` is valid for 2 minutes to join, for one new private room,
and allows the microphone and data messages (for the tap), but no camera or screen. Each patient can start 3 calls a minute
and 5 a day, and a call ends after 5 minutes. Typed and spoken messages share one limit. The pass holds the patient's id, not their name or phone.

Browser test of a real call, with everything running (uses a little credit):

```bash
E2E_VOICE=1 docker compose run --rm e2e
```

## Tests that must pass
- A voice token is only given to a signed-in patient, for their own id.
- Nothing is booked without Confirm; an old card id is refused.
- Voice and typed messages sent together do not run at the same time.
- All existing tests still pass.

These use fake speech and a fake model, so they cost nothing.

## Needed from you
1. A LiveKit Cloud account and project.
2. `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` in `.env`. Do not paste them in chat.

## Open questions (assumption used until you decide)
| Question | Assumption |
|---|---|
| Language | English only. Hindi and Malayalam speech models are listed by LiveKit; quality is untested |
| Speech providers | Deepgram for both, through LiveKit's included credit; change after listening |
| Where the worker runs | LiveKit Cloud (one agent is free) |
