# Discussion

## Name
**CareQueue** (chosen).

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

## Demo scope
This is a demo and uses made-up data only. There is no SMS or OTP: sign-in is name and phone,
so anyone who knows both can open that account.

## Risks
| Risk | Handling |
|---|---|
| Two people book the last token | Row lock and unique constraint |
| Model says something wrong | Answers come from tool results; confirm card shows database values |
| Patient details sent to Google (free tier) and LangSmith | Made-up data only; phone numbers masked in traces |
| Free-tier request limit reached | Friendly message; switch to the lighter model |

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
