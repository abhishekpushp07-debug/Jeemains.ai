# 08. Safety: the rules that keep JeeLive alive, and how NeetLive keeps them

JeeLive runs a live All India series with real students every day. These rules are why it hasn't lost an answer, leaked a phone number or spent money nobody approved. NeetLive inherits every one.

## 1. The golden rules

1. **NeetLive never touches JeeLive.** Not its database, bucket, Redis, app server, domain, keys or students. Not even to read. Not "just once to copy content": the owner uploads NeetLive's content through Super Admin (G4).
2. **The owner decides money and exposure.**
   - Every paid AI action waits for the owner's press, shows its cost first, and has a daily limit.
   - Every switch that shows something new to students starts **Off**, and only the owner turns it On.
3. **Nothing a student did is ever changed.** Submitted answers are sealed. A score correction is a new version beside the old one, never an edit. Unknown marking policies fail closed (no score rather than a wrong one).
4. **No student's phone number is ever shown** to another student, on a leaderboard, in a share picture, in a report or in a log. Names show only as the student's chosen display name.
5. **Deletion is the last resort.**
   - Soft delete (the Library) is the normal path; students' old scores stay.
   - A hard delete only by the owner's explicit action, narrowly filtered (one upload, one record), never a whole collection, never a database drop from app code.
6. **The owner writes `deploy`.** The agent prepares, tests and reports; the owner publishes.
7. **Preview is not production.** The preview database is the agent's workspace; production is NeetLive's live site. Anything about the live site that the preview can't show goes to the platform's deployer agent for a read-only look, never to guesswork.

## 2. Configuration: every name, and NeetLive's value

Keep the **names** exactly as JeeLive has them (they are part of the machine, and keeping them lets fixes move between the two projects, see 10). Give every one a **NeetLive value**. Secret values are entered by the owner in the platform's secret screen; the agent never asks for one in chat, never prints one, never writes one into code or into this guide.

| Name | What it is | NeetLive value |
|---|---|---|
| `MONGO_URL`, `DB_NAME` | the database | set by the platform for the NeetLive project; never changed by hand |
| `REACT_APP_BACKEND_URL` | the address the website calls | set by the platform |
| `INTEGRATION_PROXY_URL`, `EMERGENT_LLM_KEY` | the Emergent AI gateway and key | platform-managed for the NeetLive project; spending comes from the owner's Universal Key balance |
| `CORS_ORIGINS` | addresses allowed to call the API | NeetLive's domain and its preview |
| `FRONTEND_URL` | the site's own address, used in links | `https://neetlive.ai` (OWNER DECIDES the domain) |
| `JWT_SECRET` | signs sessions | a new random value, never JeeLive's |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | the first staff login | the owner's NeetLive staff login (new values) |
| `WEBHOOK_CRON_SECRET` | protects the cron calls | new random value |
| `MEDIA_CDN_URL` | the picture CDN in front of `/api/media` | NeetLive's CDN, or empty until one exists (pictures are then served by the API) |
| `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, `SUPABASE_BUCKET` | picture and PDF storage | NeetLive's own Supabase project and bucket (JeeLive's is `jeelive-jeelive-ai`) |
| `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN` | the shared public-data cache | NeetLive's own Upstash database |
| `JEELIVE_APP_API`, `APP_SERVER_KEY` | the app server (Rank, Dream college, Mission counts) | NeetLive's app server address and its key (09) |
| `JEELIVE_SITE_URL`, `JEELIVE_SHARE_LINK_BASE` | the site and share-link addresses the app server uses | NeetLive's |
| `RAPID_FIRE_RETURN_URLS` | allow-listed return addresses after Rapid Fire | NeetLive's, or empty while Rapid Fire is Off |
| `JLIVE_TRACKING_SECRET_KEY` | the key for the owner's event collector (JLive Command) | NeetLive's own key, or empty (events then stay off) |
| `CEO_DASHBOARD_KEY`, `WEBSITE_CEO_TOKEN`, `CEO_EXCLUDE_PHONES` | the owner's separate CEO dashboard | NeetLive's own keys; the exclude list starts empty |
| `PICTURE_PILOT_PHONES` | narrows the app's lighter picture answers (ETag / 304 / WebP) to some phones | empty: every student gets them, as in JeeLive |
| `TEJAS_OFFICE_RUNTIME_DIR`, `TEJAS_INLINE_JOBS` | runtime settings for the PDF worker and jobs | as JeeLive |

**Addresses written in code** (not configuration) that G1 must move or replace: `tribeapp.pro` (the event collector in `jl_track.py`), `jeelive.ai`, `jeelive-mobile.emergent.host`, the IndexNow key file in `frontend/public/`. The G1 search finds the rest.

**Rules for configuration:**
- No default values in code for addresses or keys: a missing one must stop the server, not quietly use JeeLive's.
- The platform's values win over `.env` (never load `.env` with override).
- Never write a comment into a `.env` file, and never rewrite a whole `.env` file: change one line at a time.

## 3. Students' data

- **Phone + PIN** is the student's login. The PIN is hashed; sign-in and phone routes are rate-limited.
- **Display names** are chosen by the student; the phone never appears on any public or shared surface.
- **Usage analytics** only for students who haven't turned it off (Profile); events carry no phone, name, PIN or token.
- **Delete account** is real (the Play Store's and App Store's rule, `account_delete.py`): the student asks for it himself, with his PIN again, never during a timed test. At once he is signed out everywhere and his name leaves every leaderboard. Within 30 days his phone, name, PIN, "Meri details" and the Mission numbers he chose are removed; the owner can bring the account back inside those 30 days. His marks stay, without a name, in class figures and ranks.
- **Test accounts** ("Test account" in Super Admin › Students) are left out of leaderboards, ranks and the CEO's counts.
- **Reports and share pictures** carry no question text where a paper is still live, no phone, no attempt id.

## 4. Testing without hurting anyone

- **Isolated suites** build their own database named `tejas_isolated_*` and drop only that database at the end. Never point a test at the real database; never change `MONGO_URL` or `DB_NAME` for a test.
- **One suite at a time.** JeeLive's machine runs them through a lock (`/root/p2/solo.sh`), because two suites at once can starve each other and fail for no real reason. Recreate the lock in NeetLive's machine before running suites.
- **Browser walks** use the disposable bridge server (`tests/signin_bridge.py`, started by `tests/runners/signin_ui.sh`): its own database, a TEST owner and TEST students, AI blocked. They route only the preview frontend's `/api` to the bridge.
- **Test records** are named `TEST_...`, use made-up phone numbers, never message a real person, never take a real payment. Remove them when the test ends.
- **AI in tests** is stubbed. A test never spends money.
- **The pictures in this guide** were made the same way: the preview's content was copied read-only into a disposable database, the walk ran, the database was dropped.

## 5. Deploying

1. The owner reads Super Admin › **Final check** (it only reads; it changes nothing).
2. The owner writes `deploy` and presses publish.
3. Never deploy, restart or migrate during a live series window unless the owner says so in writing.
4. After publishing: a read-only check of the live site (pages, a TEST sign-in and paper, pictures, crons). Anything the preview can't show (live secrets, pods, routing, the live database) goes to the platform's deployer agent.
5. A production problem is never "fixed" by guessing from the preview. Find the cause first.

## 6. Paid AI

- **Who pays:** the owner's Emergent Universal Key balance. If it runs low, the owner tops it up (Profile › Manage plan › Universal Key › Add balance, or auto top-up).
- **Which models:** the ones JeeLive's code names (for example `gpt-6-astra` and Claude Opus 5.5 in Matched). Use the models the code names; do not swap models without the owner.
- **The habit:** an estimate before, a sample first (100 cards in Matched), the owner's review of the sample, then the full run with a daily limit and a stop after 3 unusable answers in a row; the real cost counted after.
- **Student-side automatic AI solving** is paused in JeeLive (the endpoint answers 410). Keep it paused in NeetLive.

## 7. What to do when unsure

- A platform question (how to copy a repository into a project, deployment options, the secret screen): ask Emergent support.
- A NEET fact: the NTA information bulletin of the year.
- A product choice marked OWNER DECIDES: ask the owner, with a proposed default.
- Everything else: the JeeLive code and its memory (`memory/`, `docs/`) already hold the answer more often than not. Read before you build.
