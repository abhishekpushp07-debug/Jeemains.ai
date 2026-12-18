Hi Witcircle team,

neetlive.ai answers the same requests as jeelive.ai, in the same shape. You only change two things:

1. **Address:**
   - staging: `https://neet-live-ai--0nm0jzod.preview.emergentagent.com` (for testing only; it is not an always-on server);
   - live: `https://neetlive.ai`.
2. **Key:** send it as `X-JL-Relay` (or `X-JeeLive-App-Key`), with `X-JeeLive-Student-IP` set to the student's address. The owner sends you the staging key and the live key separately; they are not in this message.

Everything else is the same as jeelive.ai: paths, the `{data, error, meta}` envelope (api_version "1"), field names, status codes, cookies (`access_token` / `refresh_token`) and the PDFs.

**Optional:** `X-JL-Surface: android | ios | web`. We record it, and it never refuses a request.

**Optional NeetLive extra:** `POST /api/attempts/{id}/answers/batch` saves many answers in one request, but only with the header `X-NL-Batch: 1` (without it, it is 404). You don't need it: the jeelive.ai per-question `PUT /api/attempts/{id}/answers/{qid}` stays the supported path. Details are in NEETLIVE_APP_API_V1.md.

**NEET values:**
- exam "NEET UG";
- 180 questions in 4 subjects (Physics, Chemistry, Botany, Zoology);
- +4 / −1, out of 720;
- the series is `all-india-neet`.

**Staging TEST accounts:**
- new: 9000107001 / 1071;
- partway: 9000107002 / 1072;
- finished: 9000054055 / 5455.

Full contract with real examples: NEETLIVE_APP_API_V1.md (attached).

**Four questions for you:**
1. `/api/meta`: jeelive.ai has no such path either. Is `/api/health` plus `meta.api_version` enough, or which fields do you need?
2. `/api/catalogue`: did you mean `/api/catalog/exams`?
3. `/profile`: is reading the account from `/api/auth/me` OK? Details are at `/api/profile/rank-details`.
4. Class 11 / 12 / dropper: we added `class_level` (`PUT /api/profile/class-level`, read back in `/auth/me`). What name do you send, and when?

**Data boundary:** we own accounts, tests, grading, results and the NEET series. You own Rank, colleges, Quiz / Rapid Fire, Mission and Dream.

**Deletion:** only the student's own request (`/api/me/account/delete`) deletes an account. It closes at once and is purged after 30 days.

For uptime or any problem, contact the NeetLive owner.
