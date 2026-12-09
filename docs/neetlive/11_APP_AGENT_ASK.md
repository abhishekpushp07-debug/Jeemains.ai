# 11. For the JeeLive app agent: everything NeetLive needs from the app side

**Owner: paste this whole file into the JeeLive app agent's chat.** It is written to the app agent. Nothing in it is a key, a password, a private link or a student's data. Written 9 Dec 2026 by the JeeLive website agent.

### Owner ke liye (short)
- NeetLive ek alag website project hai: JeeLive ki machine ki copy, NEET UG ke liye, apna database, apna domain, apni keys. JeeLive app aur website mein **kuch nahi badalna**.
- App agent se teen cheezein chahiye:
  1. nayi NeetLive app agent ke liye **app ki apni guide** (Part D1),
  2. **NeetLive ka apna app server** (Rank, college, Dream, Mission) aur uske exact doors (D2 to D8),
  3. **NeetLive Android app** ki details: naam, package, Play Store, tareekhen (D9 to D12).
- Website ka kaam abhi se chal raha hai. App ka hissa website ke **Step 9** par judega, isliye app agent free hokar jawab de, jaldi nahi hai, par andaza nahi chahiye.
- Jawab aap wapas NeetLive website agent ko denge. Koi agent doosre ke project mein kuch nahi likhega.

---

## Part A. What NeetLive is

1. **A separate website project**, made from the JeeLive website's GitHub code: the same machine (Super Admin, PDF engine, player, scoring, analysis, series, Matched, every switch), with **NEET UG** content uploaded by the owner from zero.
2. **Nothing is shared with JeeLive:** its own database, domain (OWNER DECIDES; written here as `neetlive.ai`), storage, cache, keys, crons and students. NeetLive's website never calls `jeelive.ai` or `jeelive-mobile.emergent.host`.
3. **Brand:** the owner's NeetLive logo (orange hexagon with the rising pulse, on navy), baby pink and royal blue as the two main colours, orange and royal red where needed. The colour rules and the logo files are in the website guide, `docs/neetlive/06_BRAND.md` and `docs/neetlive/brand/`.
4. **JeeLive stays exactly as it is.** Please don't change the JeeLive app, the JeeLive app server or their data for NeetLive. NeetLive is a copy, not a second exam inside JeeLive.
5. **The build order:** the NeetLive website is built in 13 gated steps (G0 to G12, `docs/neetlive/07_GATES.md`). The app joins at **G9**, after the website's student core (G5) works. Your guide (D1) can come any time; your answers D2 to D12 are needed before G9.
6. **How messages travel:** the owner carries them, as with JeeLive's v1 to v8 replies. The website agent never writes in the app project, and the app agent never writes in the website project.

---

## Part B. NEET facts the app must use

Check each against the NTA NEET UG information bulletin of the year before release.

| Fact | JeeLive (JEE Main) | NeetLive (NEET UG) |
|---|---|---|
| Exam name and slug | `JEE Main`, `jee-main` | `NEET UG`, `neet-ug` |
| Subjects | Physics, Chemistry, Mathematics | **Physics, Chemistry, Botany, Zoology** (Biology is two subjects in every screen) |
| Paper | 75 questions, 180 minutes | **180 questions (45 a subject), 180 minutes**, all compulsory |
| Marking | +4, -1, 0 | +4, -1, 0 |
| Maximum | 300 | **720** (180 a subject) |
| Question kinds | MCQ and numerical (minus and 0 allowed) | **MCQ only.** A numerical answer box never shows |
| Real papers | many shifts a session | **one paper a year** (no shifts, no "January din" by shift) |
| Score shown | marks, NTA percentile per shift | marks out of 720 and All India Rank; percentile only as NTA prints it (qualifying percentile by category, from the bulletin) |
| Admissions words | IIT, NIT, IIIT, JoSAA, CSAB, BITSAT, COMEDK, WBJEE | MBBS, BDS, AYUSH; **MCC** (All India Quota, deemed and central universities), **AACCC** (AYUSH), **state counselling** |
| Classes | 11 and 12 per chapter | 11 and 12 per chapter; 82 chapters (Physics 29, Chemistry 21, Botany 17, Zoology 15) |
| A dropped question | `bonus_all` | `bonus_all` (+4 to everyone who attempted the paper) |
| More than one correct option | `multiple_accepted` | `multiple_accepted` |
| Series | "All India Series", `/series/all-india-jee` | "All India NEET Test Series", **`/series/all-india-neet`** (expected; final path from the NeetLive website at G5) |
| The year's real paper | "2027 JEE Main · Jan Attempt" | "NEET 2027 paper" (after the exam day) |
| Dream College meter | `exam: "jee"`, `max: 300` | **`exam: "neet"`, `max: 720`** (Part C3) |
| Rapid Fire subjects | PCM | PCB, only if you build a NEET arena (D8) |

---

## Part C. What the NeetLive website will give the app

**In one line:** the same doors as JeeLive's website, at NeetLive's address, with NEET's values inside. Your JeeLive app code that calls these doors should work with NeetLive after changing the base address and the exam facts. Where a door is exam-specific, it is listed in C2.

The full contracts are the JeeLive ones you already have:
- `docs/APP_INTEGRATION.md` (sign-in, wrapper, start, autosave, two devices, pictures, structure, live window, series, CDN, Analysis 2.0),
- `docs/app_packet/APP_UPDATE_2026-11-18.md` and `-11-19.md` (Analysis 2.0, time capture, display name),
- `docs/app_reply_v3` to `v8`, `app_reply_rf_v2`, `app_reply_no_ai`.

The NeetLive website agent will write **NeetLive's own `APP_INTEGRATION.md`** at G9 with the final paths. Until then, treat C2's NeetLive paths as expected, not final.

### C1. One account, separate from JeeLive

- The same doors as your book's Part 6.2, at `https://neetlive.ai/api/...`:
  - `POST auth/phone/signup` (`phone`, `pin`, `confirm_pin`), `POST auth/phone` (`phone`, `pin`),
  - `GET auth/session`, `POST auth/refresh`, `GET auth/me`, `POST auth/pin`, `POST auth/logout`.
  - The cookies are `access_token` and `refresh_token`.
- **Forgot PIN:** the website has its own door, `POST /api/auth/pin/reset`. Use it instead of the owner's reset.
- **Delete account:** the website now has its own door, `POST /api/me/account/delete`.
  - The student asks for it himself, giving his PIN again, never during a timed test.
  - He is signed out everywhere at once, and his name leaves every leaderboard.
  - Within 30 days his personal data is removed; the owner can bring the account back inside those 30 days.
  - Your book's Part 6.5 (the owner deletes by hand) can become one step.
- **NeetLive's user list is NeetLive's own.**
  - The same phone can have a JeeLive account and a NeetLive account. They are two different accounts with two different `id`s.
  - Never join them, never copy coins, friends, Dream or Mission between them.
  - One sign-in for both sites would be a separate project of its own, and only if the owner asks.
- Everything in your book's Part 6.3 stays true for NeetLive:
  - `user.id` never changes,
  - one phone = one account,
  - the same PIN rules,
  - never a second user list.
- **The student's address:** the app server sends the student's own address in `X-JeeLive-Student-IP` along with its key, as today (the header names stay the same in NeetLive).

### C2. The doors, JeeLive → NeetLive

**Unchanged (same path, NEET values inside):**

| Group | Doors |
|---|---|
| Papers | `GET /api/my/sets`, `GET /api/my/sets/{id}`, `POST /api/sets/{id}/preflight`, `POST /api/sets/{id}/start`, `GET /api/sets`, `GET /api/sets/{id}` |
| Attempt | `GET /api/attempts`, `GET /api/attempts/{id}`, `POST .../begin`, `PUT .../answers/{qid}`, `POST .../visit`, `POST .../timeline`, `POST .../submit`, `GET .../status`, `POST .../retry`, `POST .../bonus`, `GET .../assets/links`, `GET .../assets/pack`, `GET .../questions/{qid}/asset/{kind}/{index}` |
| Result and analysis | `GET .../results`, `GET .../analysis`, `GET .../analysis/questions`, `GET .../analysis/report.pdf`, `GET .../analysis/share.png`, `GET .../leaderboard`, `PUT .../learnings`, `GET .../journey`, `GET .../cohort`, `PUT .../reviews/{qid}`, `POST .../expected-value` |
| Solutions | `GET .../ai-solutions`, `GET .../solutions/{qid}` (the POST stays 410: automatic solving is paused), solution during a paper `GET .../solution`, `POST .../solution/open`, `POST .../solution/close`, `GET .../solution/{qid}` |
| Reports | `POST .../questions/{qid}/report-wrong`, `GET .../question-reports` |
| Tags | `GET /api/question-tags/{set_id}` |
| Exam structure | `GET /api/catalog/exams`, `GET /api/catalog/exams/{slug}` |
| Chapter tests | `GET /api/exam-navigation/{slug}/catalogue`, `.../history` (slug `neet-ug`), `GET /api/chapter-exams`, `GET /api/my/chapter-exams` |
| Student Choice | `GET /api/choice/home`, `GET /api/choice/bank?exam=neet-ug`, `GET /api/choice/chapters/{set_id}/questions`, `POST /api/choice/papers` |
| High Chance | `GET /api/high-chance/bank`, `POST /api/high-chance/papers`, `GET .../subjects/{subject}/questions`, `.../chapters`, `.../chapterwise/open`, `.../chapterwise/papers`, `.../coverage`, `.../my-mocks` |
| Score 200 (NEET name to come) | `GET /api/score200/home`, `GET /api/score200/{series}`, `POST /api/score200/{series}/weightage` |
| Misfire | `GET /api/my/misfire`, `.../summary`, `POST .../{mid}/try`, `.../done`, `.../reopen`, `GET /api/my/misfire/mock-home`, `.../mocks`, `GET /api/my/chapters` |
| My Tests | `GET /api/my/tests`, `POST /api/my/tests/compare`, saved drafts `GET`/`POST`/`DELETE /api/my/tests/saved/{id}` |
| Competitions | `GET /api/competitions`, `GET /api/competitions/{id}`, `GET /api/competitions/{id}/compare/{key}` |
| Matched | `GET /api/matched`, `GET /api/matched/{sid}`, pictures `GET /api/media/matched/...` |
| Profile | `PUT /api/profile/display-name`, `GET`/`PUT /api/profile/rank-details` ("Meri details", your `rank.profile.v1`), `GET /api/me/preferences`, `PUT /api/me/analytics`, `PUT /api/me/marketing-consent`, `GET /api/me/referral`, Mission contacts `GET`/`POST`/`DELETE /api/mission/contacts` |
| Pictures | `GET /api/media/...` (ETag, 304, 206, WebP, the asset revision), the CDN in `MEDIA_CDN_URL` |
| App-first, signed out | `GET /api/app-first`, `GET /api/glimpse/catalog/exams`, `.../catalog/exams/{slug}`, `.../choice/home`, `.../score200/home`, `.../attempt-papers/{slug}` |
| Test pass | `GET /api/test-pass/aits`, `POST /api/test-pass/aits/{day}` |

**Exam-specific (the path or the meaning changes):**

| JeeLive door | NeetLive (expected) | What changes |
|---|---|---|
| `GET /api/series/all-india-jee` and `/history`, `/leaderboard`, `/insights`, `/compare`, `/my-days`, `/streak` | `/api/series/all-india-neet/...` | The series path. Each day is 180 questions. Your Home rule ("the All India bar until `last_date`") stays |
| `GET /api/attempts/{id}/series-rank` | same path | NEET series ranks |
| `GET /api/pyq/jee-main`, `GET /api/glimpse/pyq/jee-main` | `/api/pyq/neet-ug`, `/api/glimpse/pyq/neet-ug` | One paper a year, no shift field |
| `GET /api/attempt-papers/{slug}`, `.../status` (`jan-2027`) | the NEET 2027 paper's slug (NeetLive website decides) | One paper, not a shift list |
| `GET /api/shift-papers` (your 2027 Jan list) | **may not exist** in NeetLive | There are no shifts. Don't build a shift list for NEET; the NeetLive website will say what replaces it |
| `GET /api/bitsat/branch-matches` | **not in NeetLive** | BITSAT only |
| `GET /api/attempts/{id}/historical-rank`, `POST .../air-scenario` | same paths | Answer "no rank" until real NEET marks-to-rank data exists (the website's rule: a missing mapping never becomes an invented rank) |
| `GET /api/rank/...`, `POST /api/rank/...` | same paths, **new allow-list** | Your NeetLive app server's NEET tools (D3) |
| `GET /api/dream`, `PUT /api/dream/dreams`, `POST /api/dream/mocks`, `POST /api/dream/cheered`, `GET /api/dream/celebration/{id}` | same paths | `exam: "neet"`, `max: 720` (C3) |
| `GET /api/mission/me`, `GET /api/j/{code}` | same paths | NeetLive's share-link base (D7) |
| `GET /api/rapid-fire/connect`, `POST .../exchange`, `POST .../check`, `GET .../state` | same paths | Off until you build a NEET arena (D8) |

### C3. What changes inside the answers

- `exam: "NEET UG"`, `slug: "neet-ug"`. Every `subjects` list has **4 items**, in the order Physics, Chemistry, Botany, Zoology.
- A full paper has 180 questions and `maximum: 720`. Per-subject blocks (analysis, score splits, class figures) have 4 rows.
- **Question kind:** every question is MCQ. The numerical path stays in the website code but never appears in a NEET paper. Your app must not assume a fixed number of subjects (3) or questions (75) anywhere: scroll, palettes, charts, share pictures, the PDF.
- **The palette for 180 questions:** group it by subject (45 each), so a 340 px phone scrolls one part at a time. The website does the same.
- **Dream College meter** (website's `dreams.py`, sent by `POST /rf/dream/mocks` to your server):
  - each mock is `{id, exam: "neet", score (scaled to 720), max: 720, raw, rawMax, title, at}`.
  - A paper counts as a full mock only if it has at least 90 % of 180 questions (162) and its maximum is at least 360.
  - It is never a chapter test, Student Choice, Misfire Mock, High Chance or Score 200 paper. A Matched paper counts only when it is as long as the full paper.
  - Your server must accept `exam: "neet"`.
- **Score 200's NEET name and its series names:** OWNER DECIDES. The door paths stay `score200`.
- **Words:** no "JEE", "Maths", "numerical", "shift", "JoSAA", "IIT" in any NEET screen, notification, share text or store text.

### C4. Rules that stay exactly as in JeeLive

1. **No "AI" word on any student screen** (`app_reply_no_ai`). The series identity "Astra" stays only if the owner keeps it for NeetLive (OWNER DECIDES).
2. **Sealed answers:** a submitted attempt never changes; a correction is a new version. Show the server's sentences as they come.
3. **Solution during a paper:** the same rules (`app_reply_v7` Part 2): never in the series, a live exam or a competition; one solution per question, 10 minutes; the answer locks; the clock stops; all timing from the server (`deadline` + `server_now`).
4. **Test accounts** are left out of leaderboards, ranks and the CEO's counts.
5. **No phone number on any shared or public surface.** Names only as the student's display name.
6. **Never make a build every student must install before it has opened on a real phone.**

### C5. What the NeetLive website will not have at first

| Thing | State until you are ready |
|---|---|
| Rank, Dream, Mission | the website answers 503 "Abhi load nahi hua. Thodi der mein dobara try karo." (never signs the student out) |
| Rapid Fire | the owner switch Off; the button hidden |
| App-first on Android | the owner switch Off until the NeetLive app is in the Play Store |
| The Play Store link | none (JeeLive's is `com.emergent.jeelivemobile.kt2g15`; NeetLive needs its own, D9) |

---

## Part D. What NeetLive needs from you (each item has a done check)

### D1. A hand-off guide for the new NeetLive app agent

**Why:** the new NeetLive app agent will start from your app's code (the owner gives it the repository). Only you know that code. The NeetLive website got the same kind of guide (`docs/neetlive/`); the app needs its own.

**What it must contain:**
1. **The app's parts:** the Expo app, the app server, the browser Rapid Fire, the owner panel, and how they talk to the website.
2. **The code map:** folders and the main files; every screen by name, with a picture at 390 px; which website door each screen calls.
3. **Everything JEE-specific in the app's code**, file by file:
   - words and store text;
   - PCM and Maths;
   - JoSAA, CSAB, BITSAT, COMEDK, WBJEE and JEE Advanced tools;
   - the subject colours (today Physics red, Chemistry amber, Maths teal; NeetLive: Physics royal blue `#2350D9`, Chemistry orange `#FA771E`, Botany green `#0E7C45`, Zoology pink ink `#A3164F`);
   - the Rapid Fire question bank;
   - the 75-question and 3-subject assumptions;
   - shift lists.
4. **The theme:** where the app's colours, fonts and logo live, and where colours are hard-coded, mapped to NeetLive's palette (`06_BRAND.md` §2 and §3).
5. **The app server, route by route:**
   - what each route reads and writes;
   - its database collections;
   - its scheduled jobs;
   - what it keeps per student (Rapid Fire profile, coins, diamonds, friends, Dream, Mission, rank profile).
6. **The proxy to the website** (`backend/jl_proxy.py`): how cookies are kept per device on the app server, where the website's address is configured.
7. **The website-session grant** (`backend/rf_access.py`, `POST /rf/access`): how a website cookie becomes an app-server token, and what it reads from the website (`GET /api/auth/me`).
8. **The pipelines that read the website:** Matched (your 2-minute pipeline), the Student Choice bank, `GET /api/app/switches`.
9. **Every configuration name on the app side** (names only, never values): which ones point at the website, which must be new for NeetLive.
10. **Build and release:**
    - Expo / EAS settings;
    - the package name (new for NeetLive);
    - the **signing and upload key (new for NeetLive, never JeeLive's)**;
    - the Play Console steps, the store listing, the privacy-policy page and the account-delete web page.
11. **Push notifications, analytics, crash reports:** whatever the app uses, with NeetLive's own accounts.
12. **Offline behaviour** (your `OFFLINE_KEPT.md`).
13. **The app's tests:** how to run them without real students, the TEST accounts, the real-phone checks.
14. **Gates for the app**, in the website guide's style: what is done first, and what proves each step (at least: the copy builds; every JeeLive address and key replaced; brand; NEET facts; sign-in against the NeetLive preview; a full 180-question paper; result and analysis; series; Rank, Dream and Mission against the NeetLive app server; store build on two real phones).

**Done check:** the new NeetLive app agent can start from the app repository and this guide without having to ask you anything.

### D2. NeetLive's own app server

**Recommended:** a separate copy of the app server, with its own database, its own address and its own keys. One server serving both exams would mix two user lists that must never meet.

**We need:** your decision; its preview and live address (written into the NeetLive website's `JEELIVE_APP_API`); the date it can answer.

**Done check:** the NeetLive website's preview gets `200` from the NeetLive app server's health or meta door with its own key.

### D3. The exact paths the NeetLive website must forward

**Today** the website forwards only an allow-list (`backend/tejas/app_connect.py`):

| List | JeeLive paths today |
|---|---|
| `RANK_GET` | `meta`, `colleges`, `target/bitsat`, `cutoff/options`, `x/adv/meta`, `x/wb/meta` |
| `RANK_POST` | `estimate`, `percentile`, `predict`, `college`, `bitsat`, `comedk`, `comedk/college`, `target/jee`, `target/comedk`, `compare`, `compare/colleges`, `cutoff`, and for `adv` and `wb`: `estimate`, `predict`, `college`, `branch`, `compare` |
| `RANK_PDF` | `pdf/jee`, `pdf/comedk`, `pdf/bitsat`, `pdf/target/jee`, `pdf/target/comedk`, `pdf/target/bitsat`, `pdf/saved`, `pdf/cutoff` |
| Signed-in | `POST /rf/access`, `GET /rf/mission/me`, `GET /rf/dream`, `PUT /rf/dream/dreams`, `POST /rf/dream/mocks`, `POST /rf/dream/cheered` |
| Redirect only | `GET /j/{code}` (7 characters, `A-Z a-z 2-9`) |

How the website forwards them:
- Rank `GET` answers are cached 5 minutes in public.
- Bodies are at most 16 KB; your 422 sentences reach the page word for word.
- PDFs come back with your `Content-Disposition` name, and get 30 seconds.
- Any failure becomes the website's 503 "try again".

**We need, for NeetLive's tools:** every path, with:
- the method;
- public or signed in;
- the body fields and their limits;
- the answer fields;
- the error sentences;
- whether it may be cached;
- for PDFs, the file name (no "JEELIVE" in it).

Please also note any path that is new, removed or renamed compared with the JeeLive list.

**Done check:** the NeetLive website agent can write `RANK_GET`, `RANK_POST`, `RANK_PDF` (and any `RANK_X`) without guessing one name.

### D4. How the app server checks a NeetLive sign-in

The website sends the student's `access_token` cookie to `POST /rf/access` and expects `{token, expires_at}`. Your book (6.1) says the app server reads the student's id from the website's `GET /api/auth/me`.

**We need:**
- which website address the NeetLive app server will call (it must come from configuration and be NeetLive's);
- its timeout;
- what it stores;
- how long a token lives;
- what it answers when the website says 401.

The same for the proxy (`/api/jl/<path>` → `https://neetlive.ai/api/<path>`).

**Done check:** with a TEST student signed in on the NeetLive preview, `GET /api/mission/me` on the website answers 200 through your NeetLive app server; signed out, it answers 401; with your server down, 503 and the student stays signed in.

### D5. NEET rank and college data

**Which tools:**
- marks → All India Rank (an estimate with its range);
- category rank;
- college predictor by rank, category, state and quota (MBBS, BDS, AYUSH);
- cut-offs by round and quota;
- target marks for a chosen college;
- compare colleges;
- the Dream college list;
- PDFs.

**The sources** (official only):
- NTA's NEET UG results and the marks-to-rank data of past years;
- the MCC allotment lists (All India Quota, deemed and central universities);
- AACCC (AYUSH);
- the state counselling results.

Which years you will cover, and how you will update after the NEET 2027 result.

**The rule:** no rank and no college answer without real data behind it. The website's own rule is the same (`historical_rank.py`: a missing mapping never becomes an invented rank).

**We need:** the list of tools, the sources and years, and the date they can answer on the NeetLive preview. The owner will check a sample of answers against the official lists before students see them.

**Done check:** for 10 sample marks the owner picks, the tool's rank range contains the real published rank.

### D6. The Dream College meter for NEET

**We need you to confirm** that your server:
- accepts `exam: "neet"`, `max: 720`;
- uses the website's full-mock rule (C3);
- draws the meter with NEET colleges.

Also any field you need that the website does not send today.

**Done check:** a TEST student's released 180-question mock appears in the meter on the NeetLive preview, and a chapter test does not.

### D7. Mission for NeetLive

**We need:**
- the share-link base for NeetLive (written into the website's `JEELIVE_SHARE_LINK_BASE`; it should be on the NeetLive domain, for example `https://neetlive.ai/api/j`);
- the code format (today 7 characters);
- what your server counts;
- what the owner must write (the story and the points: OWNER DECIDES).

**Done check:** a TEST student's Mission link opens the NeetLive site, never JeeLive.

### D8. Rapid Fire for NEET

**We need a decision:** a NEET arena (Physics, Chemistry, Botany, Zoology) or none for now.
- **If none:** the NeetLive app hides Rapid Fire everywhere; the website's switch stays Off.
- **If yes:**
  - its address;
  - its return address (one exact address, written into `RAPID_FIRE_RETURN_URLS`);
  - the same 18 points as `app_reply_rf_v2`, with NeetLive's key;
  - who writes the PCB question bank, and from which content.

**Done check:** your decision in writing; if yes, the 18 points' proof on a real laptop and a real iPhone, as for JeeLive.

### D9. The NeetLive Android app

**We need:**
1. **App name and store listing** (OWNER DECIDES; for example "NeetLive.ai"), short and long description, screenshots (390 px, NeetLive colours).
2. **Package name** (new; OWNER DECIDES), and whether it goes in the same Play developer account as JeeLive's.
3. **The icon, splash and feature graphic:** from `docs/neetlive/brand/` (`app_icon_rounded.png`, `icon_512.png`, `icon_maskable_512.png`, `mark_transparent.png`, `logo_wide_on_navy.png`). Tell us any size you need that is missing.
4. **Links the website must serve:**
   - the privacy-policy page and the account-delete web page on the NeetLive domain;
   - if the app uses Android App Links, `/.well-known/assetlinks.json` with your package name and signing fingerprint (send both).
5. **The Play Store link,** once it exists (the website's App-first and the Rapid Fire button use it).
6. **The version plan:** first internal build, closed test, production, with dates.

**Done check:** the store listing is approved; the app opens, signs in a TEST student against the NeetLive live site and takes a paper, on two real Android phones.

### D10. The values both sides share

**We need the names only (never the values):**
- the key between the NeetLive website and the NeetLive app server (on the website `APP_SERVER_KEY`, at least 24 characters; your header `X-JL-Relay`). **A new value for NeetLive.** The owner enters it on both sides himself.
- every app-side configuration name that holds a website address, so the NeetLive values can be set.

**Done check:** the NeetLive app server refuses the JeeLive key and accepts the NeetLive one.

### D11. Tests and accounts

**We need:**
- the TEST phone numbers you will use on the NeetLive preview (made-up numbers, never a real student's);
- the store review account (the website's Super Admin has "Store review account");
- your acceptance list for G9.

**G9's shared check:** a TEST student signs up in the NeetLive app, takes a NEET paper, sees the same result on the NeetLive website, and back; Rank, Dream and Mission answer; sign-out on one side holds on the other. Done on **two real phones**, with a screen recording or screenshots, IST times, and TEST data only.

### D12. Dates

When you can give: D1 (the guide), D2 (the app server), D5 (rank and college data), D9 (the first internal build), and the Play Store release.

---

## Part E. Never

1. Never point the NeetLive app or app server at `jeelive.ai` or JeeLive's app server.
2. Never reuse JeeLive's keys, signing key, package name, database, storage or analytics accounts.
3. Never copy JeeLive students, coins, friends, Dream, Mission or Rapid Fire ranks into NeetLive.
4. Never show a phone number, never show the word "AI" to students, never invent a rank or a college answer.
5. Never change the JeeLive app, server or data for this.
6. Never send a key, password, private link or student data in a reply.

---

## Part F. Your reply (please use this shape)

```
NeetLive app side — reply (date, IST)
D1  Guide: <file names / where the owner gets them>, <date>
D2  App server: <copy / other>, preview address <...>, live address <...>, ready <date>
D3  Paths: <attached table / file>, changes vs JeeLive: <...>
D4  Sign-in check: website address from <config name>, timeout <...>, token life <...>, 401 handling <...>
D5  Rank data: tools <...>, sources and years <...>, ready on preview <date>
D6  Dream: accepts exam "neet" max 720: <yes/no>, extra fields needed: <...>
D7  Mission: share base <...>, code format <...>, owner text needed: <...>
D8  Rapid Fire NEET: <yes / not now>, if yes: arena <...>, return address <...>, question bank by <...>
D9  Android: name <...>, package <...>, Play account <same / new>, assetlinks <yes/no + fingerprint>, dates <...>
D10 Shared names: <...>
D11 TEST phones <...>, store review account <...>, G9 list <...>
D12 Dates: <...>
Questions for the website: <...>
```

---

## Part G. Questions (short answers are fine)

1. One copy of the app server for NeetLive, or another plan? Why?
2. Which exact rank and college tools for NEET (D3, D5)?
3. Which official data and years can you get for NEET marks-to-rank and counselling?
4. Does the app server read the student only from the website's `GET /api/auth/me`, or anything else from the website?
5. Does your Dream meter need anything besides `exam` and `max` to work for NEET?
6. Rapid Fire for NEET: now, later or never?
7. Package name, Play account, and the first build date?
8. Does the app use push notifications, analytics or crash reports that need NeetLive accounts?
9. Does the app use Android App Links (then the website serves `assetlinks.json`)?
10. Anything in the JeeLive app that would break with 4 subjects, 180 questions or a single yearly paper?
11. Any door in C2 you use that is missing from the list, or a door you need that the website does not have?
12. What do you need from the NeetLive website agent, and by when?
