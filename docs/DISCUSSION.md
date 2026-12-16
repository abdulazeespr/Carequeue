# Discussion

## Name
| Name | Feel |
|---|---|
| **HelpBooking** (working name) | Plain and clear |
| CareQueue | Highlights tokens and queue |
| MediToken | Very direct about token numbers |
| DocSlot | Short, about doctor time slots |

Check domain and trademark availability before any public launch (not checked).

## Decisions proposed for the MVP
1. **One agent, several tools.** No multi-agent setup. It is easier to test and cheaper.
2. **The agent never writes to the database directly.** Its tools call the same service layer
   as the REST API, so booking rules live in one place.
3. **The patient's identity comes from the login, never from the chat.** Tools take no
   `patient_id` argument, so "show token for 98xxxxxx" cannot reach another person's data.
4. **Booking and cancelling need an explicit Confirm** button in the chat.
5. **Token numbers come from the database**, never from the model.
6. **No medical advice.** The assistant helps with booking only. For emergency words
   (chest pain, not breathing, ...) it tells the user to call emergency services.

## Risks
| Risk | Consequence | MVP handling | Later |
|---|---|---|---|
| Login with name + phone only | Anyone who knows a patient's name and number can see and cancel their bookings | Name must match, rate limit on login | SMS OTP (required before real patients) |
| Patient data sent to the LLM provider and LangSmith | Names and health-related chat leave your servers | Mask phone numbers, use fake data in development | Data agreement, retention policy, check local law (e.g. India DPDP Act) |
| Two people book the last token | Overbooking or duplicate tokens | Row lock and unique constraint | Same |
| Model says something wrong | Wrong doctor or time told to patient | Answers come from tool results, confirm card shows database values | Evaluation set in LangSmith |

## Open questions (assumption used until you decide)
| Question | Assumption |
|---|---|
| One hospital or many? | One |
| Booking by time slot or by token? | Token number per doctor session |
| How far ahead can patients book? | 7 days |
| Language | English only |
| Payments | None, pay at hospital |
| Can family members share a phone? | No: one phone, one patient |
| Hospital time zone | Asia/Kolkata |
| Where will it be hosted? | Local Docker Compose for now |
