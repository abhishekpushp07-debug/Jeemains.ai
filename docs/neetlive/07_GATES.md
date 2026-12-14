# 07. The gates: the build order, and what proves each step

**The rule:** a gate opens only when the gate before it is closed. A gate is closed only by its proof, written in the NeetLive project's memory (`memory/NEETLIVE_GATES.md`, one entry per gate, in the template at the end). "It looks fine" is not a proof.

**Why gates:** JeeLive was built over months, piece by piece, with each piece proven before the next. A copy that is changed everywhere at once can't be proven anywhere. Change one layer, prove it, then the next. The order below puts the cut from JeeLive first (so nothing can leak), the look second (so every later picture is a NeetLive picture), the exam third (so every later test is a NEET test), then content, then students, then the engines.

Each gate has:
- **Why:** what it protects.
- **Do:** the work.
- **Never:** what must not happen in it.
- **Proof:** what must be shown, by test, search or picture.
- **Owner checks:** what the owner looks at before the gate closes (where it says so).

---

## G0. The copy boots

**Why:** before changing anything, prove the copy is whole. A copy that fails before any change can't be blamed on the change.

**Do:**
1. Create the NeetLive project from the JeeLive GitHub repository (the owner gives access). **The exact steps for bringing a repository into a new Emergent project are a platform question: ask Emergent support, don't guess.**
2. The new project gets its **own empty MongoDB** (its own `MONGO_URL` and `DB_NAME`, set by the platform). Never JeeLive's.
3. Start it unchanged. The server seeds the built-in exams (still JEE Main, BITSAT, COMEDK at this point) and the default switches.
4. Run the test suites (appendix A6) one at a time.

**Never:** point anything at JeeLive's database, storage or address "to see real data". Never import JeeLive's students, attempts or audits.

**Proof:**
- The server starts. Every route has its contract (the server refuses to start otherwise).
- The suites listed in A6 pass, except those that need content; their failures are listed with the reason "no content yet".
- An empty Super Admin opens; the student landing page opens.
- `GET /api/health` answers.

**Exit:** the gate record lists every suite run and its result.

---

## G1. Cut every cord

**Why:** the copy still carries JeeLive's addresses, names and keys in configuration and in code. One left behind could send a NEET student's event to JeeLive's collector, a share link to JeeLive's app, or a picture to JeeLive's bucket.

**Do:**
1. Give NeetLive its own value for every configuration name in 08_SAFETY.md §2. Keys are entered by the owner in the platform's secret screen; **the agent never asks for a key in chat.**
2. Search the code for every JeeLive address and name written into it, and move each to configuration or replace it:
   - `jeelive.ai`, `jeelive-mobile.emergent.host`, `jeelive-jeelive-ai` (the storage bucket), `tribeapp.pro` (the event collector, written into `jl_track.py`),
   - the share-link base, the Rapid Fire return addresses, the IndexNow key file in `frontend/public/` (`a32d1aaef965f4a45233cd0c11928cf1.txt`: NeetLive gets its own key),
   - the Redis key prefix (if two projects ever share one Upstash database, their keys must not collide; better: NeetLive's own Upstash database).
3. The crons (`.emergent/crons.yml`) call NeetLive's own address with NeetLive's own `WEBHOOK_CRON_SECRET`.
4. Every outside connection that NeetLive does not have yet (app server, Rapid Fire, event collector, CEO dashboard) is **Off or empty**, and the code answers "not available" rather than calling JeeLive's.

**Never:** copy a JeeLive key value into NeetLive "for now".

**Proof:**
- A search of the NeetLive code and configuration for `jeelive`, `JEELIVE`, `tribeapp`, `jeelive-jeelive-ai` and the old IndexNow key shows only lines explained in the gate record (for example code comments that will go in G3).
- A browser walk of the student and owner screens, with the network recorded, shows **no request to any JeeLive address**.
- Upload one test picture: it lands in NeetLive's bucket (checked in the storage screen).

---

## G2. Brand

**Why:** every picture taken from now on is a NeetLive picture, and the owner approves the look once, early, not after every screen is built.

**Do:** everything in 06_BRAND.md: logo files, tokens (light and dark), the hard-coded colours, featured dark cards, header, favicon, share picture, page titles.

**Never:** change a layout, spacing, font or component while recolouring. The look of JeeLive stays; only colour and logo change. Never remove a `data-testid`.

**Proof:** 06_BRAND.md §6, all six items.

**Owner checks:** the colour board and the NeetLive pictures of the screens in 03 and 04, beside the JeeLive ones.

---

## G3. The exam

**Why:** from here on, every test is a NEET test. JEE, BITSAT and COMEDK must disappear from every place a student can reach.

**Do:** 05_JEE_TO_NEET.md, all of §1 to §6:
1. `structure.py`: `BUILTIN` seeds only **NEET UG** (`neet-ug`, Physics, Chemistry, Botany, Zoology, sections `pyq`, `mocks`, `chapters`, `aits`, and the year's real paper); `EXAM_RULES` gets `'NEET UG': (180, 4, -1)`; the section defaults lose "shift".
2. The player, scoring, results and analysis handle **4 subjects and 180 questions**. Check every place that assumes 3 subjects or 75 questions (A1 "Mathematics", "Maths", "75"). The numerical answer path stays in code but no NEET paper has it.
3. Dropped and multiple-correct questions use `bonus_all` and `multiple_accepted` (05 §1).
4. The series path and id become `all-india-neet` (05 §4).
5. Chapter lists: `exam_packs/neet-ug.json` (82 chapters), class 11 / 12 per chapter, High Chance syllabus units, chapter minutes (OWNER DECIDES).
6. Every student-facing word (05 §6).

**Never:** delete the JEE code paths in this gate. Hide them (not seeded, not routed for students). Deletion comes after NeetLive is stable, and only if the owner agrees (10_KEEPING_IN_STEP.md).

**Proof:**
- `tools/make_inventory.py` re-run: A1 shows no JEE word on a student path; every row left is listed in the gate record with its reason.
- An isolated test: a 180-question, 4-subject paper scores exactly (+4 / -1 / 0; a `bonus_all` question gives +4 to every attempt; a `multiple_accepted` question accepts each listed key). The maximum is 720.
- A browser walk at 390 px: no JEE, BITSAT, COMEDK, Maths, numerical, shift or JoSAA word on any student screen.

---

## G4. Content in

**Why:** NeetLive starts empty. The owner's whole content life runs through Super Admin, and the first real NEET PDF must travel the whole road before students depend on it.

**Do:**
1. The owner (or the agent with the owner's file) uploads the first NEET PDF in Super Admin › NEET UG › Mock Tests › **Upload PDF**.
2. It is read in the sealed worker, cut into question and option pictures (no AI), checked; anything held shows its reason in "Fix karna hai".
3. The owner previews it as a student ("Phone preview link", "Student ki tarah dekho").
4. Publish. Picture proof runs. It goes Live (or Scheduled).
5. Repeat for each content kind the owner has: a chapter-wise PDF (split into chapters), a PYQ paper with its answer key, a High Chance list, a Score-200 bank (if the owner has one).

**Never:** paste questions into the database by script "to save time". Content enters only through the owner's screens, so the owner's tools are proven.

**Proof:**
- The upload's record shows every page read, every cut made or held with its reason.
- Picture proof: every picture the paper names exists in NeetLive's storage.
- The paper opens for a test student at 390 px and laptop, every picture loads.

**Owner checks:** the first NEET paper in the student view.

---

## G5. Student core

**Why:** this is what a NEET student does on day one.

**Do and prove, as a TEST student, at 340 px, 390 px and laptop, light and dark:**
1. Sign up with phone + PIN; sign out; sign in; forgot PIN; delete account (the Play Store rule).
2. Home; the NEET UG hub; Mock Tests; Chapter-wise; PYQ Papers.
3. Take a full 180-question paper: instructions, get-ready, every subject part, free moves, mark for review, autosave (close the tab and come back: answers kept), timer, review, submit.
4. Result: score out of 720, correct / incorrect / skipped, the sealed-answers line, the submission receipt.
5. Solutions, analysis by subject and chapter, class average, the A4 PDF report, the share picture (no phone, no name unless the student chose a display name).
6. Misfire and the Misfire Mock; My Tests; Saved drafts; Profile.

**Never:** test with a real phone number. Test accounts only, and remove them at the end.

**Proof:** a browser walk script (copy JeeLive's `ui_*.py` walks) passes at the three sizes, with pictures of each step in the gate record; the isolated scoring and analysis suites pass with NEET numbers.

---

## G6. The All India NEET Test Series

**Why:** the series is the heart of the daily habit and of the leaderboard.

**Do:**
1. The owner sets the series in Super Admin (Master › NEET UG › All India Test Series): days, dates, open and close times, last start (OWNER DECIDES).
2. Papers uploaded for each day (G4 road).
3. Home: "Start" opens `/series/all-india-neet`; the mock starts from the pop-up there (as JeeLive's does since 9 Dec).
4. Day window: opens at the owner's open time (JeeLive 00:01 IST) and closes at 23:59; the last start is the close minus the paper's minutes (20:59 for 180 minutes; `series_admin.py` refuses a last start that would run past 23:59). The rule underneath is `live_window.py`: starts stay open at least 15 minutes and every starter keeps the full time. Keep it exactly.
5. Day results, rank join at the day's close, the whole-series leaderboard, streak, `/my-days`, insights, rank journey, display name, the rank and streak share with the student's own Mission link.
6. Test pass: a test account takes an upcoming day early as a private TEST copy.

**Proof:** an isolated series suite (copy JeeLive's series tests) with a 3-day TEST series: starts inside and outside the window, ranks, streak, leaderboard ties; a browser walk of the hub and the start pop-up at the three sizes.

**Owner checks:** the series hub with a TEST day.

---

## G7. The practice engines

**Why:** these are what make NeetLive more than a mock site. Each one is a JeeLive Super Admin screen with its switches.

**Do and prove, one engine at a time, each with its owner switch starting where JeeLive's starts:**
- **Chapter-wise** (three states: Off / test account / all).
- **Student Choice**: own paper, Random mock, Random sawaal, chapter weightage, chapter counts, Misfire Mock limits; NEET's 4 subjects and the chapter minutes.
- **High Chance**: per-subject "khula" switches (4 subjects), upload, "Machine se kaato", "AI se padho" (paid, owner presses), tags sheet, Tag Bank, gaps against the NEET syllabus, "Theek karo".
- **Score 200** under its NEET name (OWNER DECIDES): bank PDF and DNA Excel, dry run, crop pass, original mocks, fresh weightage paper.
- **Solution button**: per paper kind Off / test accounts / everyone; never in the series, live exams or competitions; "Sirf mera hal dikhao".
- **Level aur Tags**: sources, the four levels, class 11 / 12, the switches per section.

**Never:** turn a student switch On as part of building it. The owner turns them On.

**Proof:** each engine's isolated suite (A6 names them: `choice_*`, `hc_*`, `t200_*`, `solution_*`, `levels_*`) passes with NEET subjects; a picture of each Super Admin screen beside JeeLive's (03).

---

## G8. Matched for NEET

**Why:** Matched is the proof to students that NeetLive's questions come in the real exam. It is also the place where money is spent on AI, so it is built most carefully.

**Do:**
1. The NEET pack (`exam_packs/neet-ug.json`) is the exam's single source of facts: subjects, MCQ, 82 chapters, tags, score fields, level bands.
2. Yaad cards: one per question across every section; "Card banao (bina paisa)" fills them without AI; the owner's Excel round-trip; the joins.
3. Paid reading: **only on the owner's press**, a 100-card sample first, its cost shown before and counted after, a daily limit, a stop after 3 unusable answers in a row.
4. After the real NEET paper (once a year): the real paper in, the shortlist (code, then AI), two independent AI checks, the server's grade, the owner's review, publication. Off by default.
5. "January din" becomes the NEET paper day; shift-based screens show one paper.

**Never:** run paid reading without the owner's press and budget; publish Matched to students without the owner's switch; mix NEET cards with JEE cards (each exam has its own database, as `exam_cards.py` already does).

**Proof:** the Matched isolated suites (A6: `matched_*`, `bank_*`, `yaad_*`, `exam_cards_*`) pass with NEET data; a 10-question TEST paper runs end to end with the AI stubbed (as JeeLive's tests do); the owner's 100-card sample is reviewed by the owner before any full reading.

**Owner checks:** the sample's cost and quality, before the full reading.

---

## G9. Rank and the app

**Why:** the rank and college tools and the Mission counts live on the app server, not on the website. NeetLive needs its own.

**Do:** 09_APP_AND_SYNC.md: NeetLive's app server address and key, the NEET rank data (marks → All India Rank, from NTA's published results) and college data (MCC and state counselling), Dream college, Mission counts; the Android app's own build pointed at NeetLive's API; Rapid Fire only if the app team builds it for PCB.

**Never:** point NeetLive's website at JeeLive's app server.

**Proof:** with the app server's TEST mode, Rank, Dream and Mission answer for a TEST student; with it switched off, the website shows "try again" and never signs the student out. App-side acceptance is done by the app team on two real phones.

---

## G10. Search

**Why:** students find NeetLive through Google. Search pages are public, so they must be right before they are seen.

**Do:** NEET PYQ pages (question, options, key, the owner's solution where "Sirf mera hal" is On), NEET Guides, the sitemap, robots, IndexNow with NeetLive's own key file, page titles and descriptions, structured data. Search Console for the NeetLive domain (the owner's Google account).

**Never:** turn the Google pages switch On before the owner checks a sample of pages. Never publish a page with a JEE word.

**Proof:** the sitemap lists only NeetLive pages; a sample of 10 PYQ pages has correct keys and no JEE word; IndexNow answers 200 for the NeetLive host; robots allows the public pages and blocks Super Admin and the API.

**Owner checks:** 10 public pages.

---

## G11. Ready for the crowd

**Why:** NEET UG has more than 20 lakh candidates a year (NTA's results of each year give the count); a popular NEET site can get a big rush at the series' opening minute.

**Do:** run JeeLive's capacity arithmetic and read its operations record (`docs/CAPACITY_AND_OPERATIONS.md`) with NEET's numbers (180 questions = bigger papers, more pictures per start); check the picture CDN, Redis fallback, the 15-minute cron, integrity checks; the Final check screen.

**Proof:** a load rehearsal in preview against a TEST series day (number of simulated students agreed with the owner), with start, save and submit times measured (p95), no lost answer; integrity shows 0 problems; Final check all done.

**Note:** JeeLive itself has not measured save / submit p95 under a real rush yet. Do not claim a capacity number that was not measured.

---

## G12. Launch

**Do:**
1. The owner reads the Final check and writes `deploy`. The owner publishes; the agent never publishes on its own.
2. After publication: a read-only check of production (the platform's deployer agent for anything the preview can't see): pages open, a TEST student can sign in and start and submit a paper, pictures load, the crons run, the network shows no JeeLive address.
3. Check JeeLive is unchanged (its home page, its series, one TEST attempt).

**Never:** test in production with real students' data or real phone numbers; never deploy during a live series window without the owner's say.

**Proof:** the production check's results in the gate record, with the time of each.

---

## The gate record (template)

Copy this into `memory/NEETLIVE_GATES.md` for every gate:

```
## G<n>. <name>  (closed <date>)
Changed: <files or areas, one line each>
Proof:
- <test or walk name>: <result, with counts>
- <search>: <what was searched, what was left, why>
- <pictures>: <where they are>
Owner: <what the owner saw, and the owner's answer, in the owner's words>
Left open: <anything known and not done, with the reason>
```

A gate with something in "Left open" is closed only if the owner agrees in writing.
