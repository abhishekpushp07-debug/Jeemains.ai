# 09. The app, the app server, and every outside connection

JeeLive is not only a website. It is one of four parts that work together:
1. **The website** (this repository): the content, the papers, the attempts, the scores, the analysis, Super Admin.
2. **The Android app** (the app team's own code, Expo): the same students, the same papers, the same API. It does not keep its own copy of academics. It reaches the website through the app server's proxy (`/api/jl/<path>` of the app server → `https://jeelive.ai/api/<path>`), which keeps each device's website cookies on the app server, never on the phone. The app's extras (Rapid Fire profile, coins, diamonds, friends, Dream, Mission) hang on the website's own `user.id`, read from `GET /api/auth/me`.
3. **The app server** (the app team's server, `jeelive-mobile.emergent.host`): Rank and college tools, Dream college, Mission counts, the Rapid Fire arena.
4. **The owner's outside tools:** the CEO dashboard and the JLive Command event collector.

NeetLive needs all four, each its own. This page says what each part does today, what the website gives it, and what NeetLive must have.

---

## 1. The website and the Android app: one API, one student

**How JeeLive does it** (`docs/APP_INTEGRATION.md` is the full contract the app team works from):
- The app calls **the same production API** as the website (`https://jeelive.ai/api`) and the same database. No second database, no copy of the papers.
- **A student is one server id** (`user.id`), whatever device or cookie. Sign-up and sign-in with phone + PIN: `POST /auth/phone/signup` (`phone`, `pin`, `confirm_pin`), `POST /auth/phone` (`phone`, `pin`).
- **Papers, attempts, answers, results** come from the same routes the website uses (appendix A3 lists every route with its module).
- **Pictures for the app** are lighter (`pictures.py`): "has it changed?" answers (ETag, 304, 206), an asset revision and a lossless WebP copy. On for every student.
- **App-first on Android** (`app_first.py`): one owner switch, Off. When On, a signed-out Android visitor sees a "glimpse" of Home (names, dates and counts only: no question, answer, student or attempt) and a Play Store button. iPhone and iPad keep the website.
- **The app team's replies** are kept in `docs/app_reply_*` (`MESSAGE_FOR_APP.md` in each). Read the latest ones before writing anything to the app team.

**NeetLive must have:**
- **Its own Android app** (OWNER DECIDES: a new Play Store listing and package name; the app team builds it from their JeeLive app). It calls **NeetLive's API** (`https://neetlive.ai/api`, or the owner's domain), never JeeLive's.
- A NeetLive copy of `APP_INTEGRATION.md`, rewritten with NeetLive's addresses and NEET's facts (4 subjects, 180 questions, no numerical answers, no shifts), handed to the app team at G9.
- App-first **Off** until the NeetLive app is in the Play Store and the owner turns it On.

---

## 2. The app server: Rank, Dream college, Mission

**How JeeLive does it** (`app_connect.py`):
- All college data and every Rank answer, Mission count and Dream list live **on the app server**. The website only forwards, on a fixed allow-list of paths, the status and the JSON word for word.
- The website's own routes: `/api/rank/{path}` (GET and POST, allow-listed: today JEE Main, JEE Advanced, WBJEE, BITSAT and COMEDK tools), `/api/mission/me`, `/api/dream`, `/api/dream/mocks`, `/api/dream/cheered`, and `/api/j/{code}` (a share link that redirects).
- **Signed-in routes check the website's own session first.** A signed-out student gets the website's normal 401.
- **An app-server refusal becomes a 503 "try again"** and never signs the student out of the website.
- **`GET /api/dream` first sends the student's released full mocks** from the website, so the meter counts them too.
- **How a website session reaches the app server:** the website sends the student's `access_token` cookie to the app server's `POST /rf/access` and gets back a short token (`{token, expires_at}`), kept in memory for up to 50,000 students and asked again once on a 401. Mission and Dream then call `/rf/mission/me`, `/rf/dream`, `/rf/dream/dreams`, `/rf/dream/mocks`, `/rf/dream/cheered` with that token.
- **Calls from the app server to the website** carry `APP_SERVER_KEY` in `X-JL-Relay` (the app side's name; the website also accepts `X-JeeLive-App-Key`) and the student's own address in `X-JeeLive-Student-IP`, so the website's limits count the student, not the app server (`phone.py`, `app_server`).
- Configuration: `JEELIVE_APP_API` (address), `APP_SERVER_KEY` (the shared key), `JEELIVE_SITE_URL`, `JEELIVE_SHARE_LINK_BASE`.

**NeetLive must have:**
- **A NeetLive app server** (the app team's) with:
  - **NEET rank tools:** marks → All India Rank, built from NTA's published NEET UG results of past years (never invented; JeeLive's `historical_rank.py` rule: no rank without a real mapping);
  - **college tools:** MBBS, BDS and AYUSH seats; MCC (All India Quota) and state counselling cut-offs, from the official counselling results;
  - **Dream college** (the meter) and **Mission counts** (invite friends).
- The website's allow-list (`RANK_GET`, `RANK_POST`, `RANK_X` in `app_connect.py`) **rewritten for NEET's tools** (the JEE, BITSAT, COMEDK, JEE Advanced and WBJEE paths removed). The names come from the app team's NeetLive hand-off; don't guess them.
- Until the NeetLive app server exists, `/api/rank`, `/api/dream` and `/api/mission/me` answer 503 "try again" (they do already if the address doesn't answer), and the Rank screen shows that kindly. Never point them at JeeLive's server.

---

## 3. Rapid Fire

**How JeeLive does it** (`rapid_fire_link.py`, the website's half; the arena itself is on the app's own address `https://jeelive-mobile.emergent.host/api/arena`):
- Rapid Fire can't see the website's sign-in, so the website offers three doors:
  - `GET /api/rapid-fire/connect`: Rapid Fire sends the student here; he comes back to Rapid Fire's one registered return address with a **one-time code** (if signed in) or `guest=1`.
  - `POST /api/rapid-fire/exchange`: Rapid Fire's server swaps the code (with its **PKCE** verifier) once for a link id and the student.
  - `POST /api/rapid-fire/check`: Rapid Fire's server asks which link ids are still signed in.
- Codes are one-use and live **60 seconds**. Return addresses are allow-listed (`RAPID_FIRE_RETURN_URLS`). No session and nothing personal ever goes in a link; pages send no referrer. The app's server calls carry `APP_SERVER_KEY` in the header `X-JL-Relay`.
- The contract the app team has: `docs/app_reply_rf_v2/MESSAGE_FOR_APP.md`.
- **The owner switch "Rapid Fire: ek hi sign-in" is Off** until the app team says their half is live and it has passed on real phones.

**NeetLive:** Rapid Fire for Physics, Chemistry, Botany, Zoology only if the app team builds a NEET arena (OWNER DECIDES). Until then the switch stays Off and the Rapid Fire button is hidden. When it comes: NeetLive's own return addresses, its own app key, the same doors.

---

## 4. The owner's outside tools

| Tool | JeeLive | NeetLive |
|---|---|---|
| **CEO dashboard** (`ceo.py`, `ceo_signups.py`) | read-only numbers for the owner's separate dashboard; key `CEO_DASHBOARD_KEY` / `WEBSITE_CEO_TOKEN`; test accounts and `CEO_EXCLUDE_PHONES` left out | its own keys; the dashboard shows NeetLive as a separate site (OWNER DECIDES whether one dashboard shows both) |
| **JLive Command events** (`jl_track.py`) | facts the website is sure of (sent only after its own database write succeeded), fire-and-forget, 2-second timeout, never delays a reply; only for students who haven't turned analytics off; no phone, name, PIN or token. The collector address is written in the code (`tribeapp.pro`) | its own key; move the collector address to configuration (G1); empty key = no events |
| **IndexNow** (`seo_indexnow.py`, hourly cron) | tells Bing about new public pages; its key file is in `frontend/public/` | NeetLive's own key file; live site only |
| **Search Console** | the owner's Google account, the sitemap | the NeetLive domain added by the owner |

---

## 5. What to hand the app team (at G9)

The message that asks the JeeLive app agent for everything NeetLive needs from the app side, item by item with a done check for each, is **11_APP_AGENT_ASK.md**. The owner pastes it into the app agent's chat; the answers come back to the NeetLive website agent. At G9 the NeetLive website agent also hands over:

1. NeetLive's API address and the date it goes live.
2. The NeetLive copy of `APP_INTEGRATION.md` (sign-in, papers, attempts, answers, results, analysis, series, pictures, glimpse), with NEET's facts.
3. The list of app-server paths the website will forward (to be agreed with them, not guessed).
4. The Rapid Fire doors (only if they build a NEET arena) and NeetLive's return addresses.
5. Their acceptance test: a TEST student signs up in the app, takes a NEET paper, sees the same result on the website, and back, **on two real phones**, before any switch goes On.
