Hi Witcircle team,

This message covers everything NeetLive has built for your app so far (Phases 107, 108, 112 and 113), with your answers applied (Phase 109). It contains no key: the owner sends the keys separately.

## 1. Accounts and tests: the app server mirror
neetlive.ai answers the same requests as jeelive.ai, in the same shape. You change only two things:

1. **Address:**
   - staging: `https://neet-live-ai--0nm0jzod.preview.emergentagent.com` (for testing only; it is not an always-on server);
   - live: `https://neetlive.ai`.
2. **Key (accounts / tests only):**
   - Send it as `X-JL-Relay` (or `X-JeeLive-App-Key`).
   - Set `X-JeeLive-Student-IP` to the student's address.
   - This key is NeetLive's own (Super Admin › App connection). The owner sends you the staging key and the live key separately.

Everything else is the same as jeelive.ai: the paths, the `{data, error, meta}` envelope (api_version "1"), field names, status codes, cookies (`access_token` / `refresh_token`) and the PDFs.

- **Optional:** `X-JL-Surface: android | ios | web`. We record it, and it never refuses a request.
- **Optional NeetLive extra:** `POST /api/attempts/{id}/answers/batch` saves many answers at once, but only with the header `X-NL-Batch: 1` (without it, it is 404).
  - You don't need it: the per-question `PUT /api/attempts/{id}/answers/{qid}` stays the supported path.
- **NEET values:**
  - exam "NEET UG";
  - 180 questions in 4 subjects (Physics, Chemistry, Botany, Zoology);
  - +4 / −1, out of 720;
  - the series is `all-india-neet`.
- **Staging TEST accounts:**
  - new: 9000107001 / 1071;
  - partway: 9000107002 / 1072;
  - finished: 9000054055 / 5455.

## 2. Shared chapter words
- NeetLive keeps the official NMC chapter names.
- Next to each one, our answers also carry your names:
  - `app_chapter`: one string, your key, e.g. `"Physics|Kinematics"`;
  - `app_chapters`: the list, for chapters you split.
- They appear on question lists, results, analysis, `/api/my/chapters`, the chapter-test catalogue and Witcircle feed v1 records.
- Mapping: `chapter_crosswalk_v1.json` (version 1.1, attached), built from your `app_chapters_v1.json` (84 chapters, attached).
  - 53 names are the same, 22 renamed, 6 split (by topic), and Experimental Skills is mapped per question (your table, below).

## 3. Rank and colleges: we relay to your app server
- We use your paths: `GET /api/rank/neet`, `POST /api/rank/neet/estimate`, `GET /api/rank/x/neet/meta`, `POST /api/rank/x/neet/{predict, estimate, college, branch, compare}`.
- We send `X-WC-Build: 1` and `X-WC-Type: neet.12`, or `neet.11` for a class 11 student. **No key.**
- We show your answers as you typed them, with your credits.
- How we handle your answers:
  - the two GET tables are held in our memory for at most 5 minutes; POST answers are never stored;
  - a college tool that answers 4xx (e.g. 422 today on the live host) shows students "Jaldi aa raha hai" until you publish it. The NTA tables and marks→AIR keep working.
- Your testing address is used only on our preview's test slot, never for students. The live slot is `https://jeelive-mobile.emergent.host`.

## 4. NEET Rapid Fire sign-in (Phase 113): built to your contract
- **The Quiz button** opens `https://jeelive-mobile.emergent.host/api/arena?exam=neet&class=11|12|dropper` (12 when unknown). On Android, while there is no Play Store link, it opens this browser arena too. There is never an App Store button.
- **The four doors** are on neetlive.ai (staging: the preview address above). Every answer is in the `{data, error, meta}` envelope:
  - `GET /api/rapid-fire/state` returns `data.ok = true`, plus `one_sign_in` as an extra field.
  - `GET /api/rapid-fire/connect?return_to=…&state=…&challenge=…&prompt=none|login|signup` is a top-level browser visit.
    - The only `return_to` accepted is `https://jeelive-mobile.emergent.host/api/arena/neetlive-signin` (built in; our owner can override it with `RAPID_FIRE_RETURN_URLS`). Any other address, a bad `state` (16–128 of `A-Z a-z 0-9 _ -`) or a bad `challenge` (43 characters, PKCE S256) gets 400.
    - A signed-in student gets 302 → `return_to?code=<43 characters>&state=…`. The code works once, for 60 seconds, only with this challenge and this `return_to`.
    - Nobody signed in, with `prompt=none`, gets 302 → `?guest=1&state=…`.
    - `prompt=login` / `prompt=signup` opens NeetLive's own sign-in / sign-up, then returns with a code.
    - Staff / owner, more than 120 visits a minute from one network, or no Rapid Fire key made yet: `?guest=1`. Never a 429 page.
  - `POST /api/rapid-fire/exchange` with `{code, verifier, return_to}` returns `data = {student: {id, name}, link}`.
    - `id` is the same stable student id as `/api/auth/me` (8–61 characters).
    - `name` is the first name only.
    - `link` is 43 characters.
    - There is no phone and no other field.
    - A wrong verifier, a used or expired code, another `return_to`, or a session that has ended gets 400.
  - `POST /api/rapid-fire/check` with `{links: [...]}` (up to 500) returns `data.links = {"<link>": true|false}`.
- **Your key:** exchange and check need the **Rapid Fire key** in `X-JL-Relay`.
  - No key or a wrong key gets 403. Before the owner makes a key, exchange and check answer 503 "Rapid Fire is not available right now."
  - The Rapid Fire key is separate from the accounts / tests key in section 1. Neither opens the other's doors.
  - The owner makes it in Super Admin › App connection › Rapid Fire key and pastes it into your app's card. At most 2 work at a time, for rotation.
- **Sign-out push:** when a student signs out, changes PIN, uses Forgot PIN, gets an owner PIN reset, is blocked or deletes the account, their links end at once and `check` says false.
  - We then send `POST https://jeelive-mobile.emergent.host/api/rf/neetlive-signout` with the header `X-JL-Relay: <Rapid Fire key>` and the body `{"links_sha256": ["<sha256 hex of the link>"], "reason": "signed_out"}`.
  - The push is retried up to 3 times. It never holds up the student's action; if it fails, `check` still says false.

## Your answers: applied (from your APP_TEAM_REPLY_P108.md)
- answered ✓ **Addresses:** the live app server is `https://jeelive-mobile.emergent.host`. Your testing address is private: it is set only in our preview's test slot, never for students.
- answered ✓ **Rank / college needs no key:** only `X-WC-Build` + `X-WC-Type`. We send `X-JL-Relay` only if a key is set.
- answered ✓ **`/meta`:** there is no plain `/meta` for NEET. We use your three rank endpoints: `GET /api/rank/x/neet/meta`, `GET /api/rank/neet`, `POST /api/rank/neet/estimate`. `/api/rank/meta` is JEE Main's and is never used for NEET.
- answered ✓ **Experimental Skills:** per question, by its experiment, with your full table (first match wins, so the experiment beats the instrument it uses):
  - Vernier callipers, screw gauge, metre scale → `Physics|Units & Measurements`;
  - simple pendulum → `Physics|Oscillations`;
  - Young's modulus → `Physics|Elasticity`;
  - surface tension, viscosity / terminal velocity → `Physics|Fluid Mechanics`;
  - resonance tube, speed of sound → `Physics|Waves`;
  - specific heat, method of mixtures → `Physics|Thermal Properties`;
  - resistivity, Ohm's law, metre bridge, potentiometer → `Physics|Current Electricity`;
  - galvanometer resistance / figure of merit → `Physics|Magnetic Effects of Current`;
  - focal length of a mirror or lens, refractive index, prism → `Physics|Ray Optics`;
  - p-n junction, Zener diode → `Physics|Semiconductors`;
  - every chemistry practical → `Chemistry|Practical Chemistry`;
  - not sure → `app_chapter: null`, `app_chapters: []`, so no Quiz jump opens rather than a wrong one.
- answered ✓ **The accounts / tests key** is NeetLive's own, made in Super Admin › App connection. The owner sends it to you separately.

**Your v2 card package** (NEETLIVE_Data_Handover_v2) is received and kept private. The NeetLive website does not show the cards.

## Still open: six questions for you
1. **(P107 Q2) `/api/catalogue`:** did you mean `/api/catalog/exams`?
2. **(P107 Q3) `/profile`:** is reading the account from `/api/auth/me` OK? Details are at `/api/profile/rank-details`.
3. **(P107 Q4) Class 11 / 12 / dropper:** we added `class_level` (`PUT /api/profile/class-level`, read back in `/auth/me`). What field name do you send, and when?
4. **(P108 Q1) Matching:** should your app match our records on `app_chapter` (one key), or on any of `app_chapters`?
5. **(P108 Q3) Caching:** we hold your two GET tables for up to 5 minutes. Is that acceptable, or should changes reach students faster?
6. **(P109 Q1) NEET Rapid Fire (Quiz):** what is the Witcircle Play Store link, once the listing shows NEET? The arena address and the one sign-in are now built (section 4).

**Data boundary:** we own accounts, tests, grading, results and the NEET series. You own Rank, colleges, Quiz / Rapid Fire (its screens, sign-in page and icons), Mission and Dream.

**Deletion:** only the student's own request (`/api/me/account/delete`) deletes an account. It closes at once and is purged after 30 days.

Attached:
- NEETLIVE_APP_API_V1.md (the full contract);
- chapter_crosswalk_v1.json;
- app_chapters_v1.json.

For uptime or any problem, contact the NeetLive owner.
