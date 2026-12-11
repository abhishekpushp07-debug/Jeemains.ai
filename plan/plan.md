# Witcircle NEET: the complete NEET app, with trusted real-source cards made at the lowest cost (plan version 8, 12 Dec 2026)

Witcircle becomes a complete NEET app as well as today's JEE app. NEET gets quiz, practice, the test player and analysis, rank, the full counselling journey, stories and its own Home, all in NEET Blue.
NEET cards come from real sources, each with its source on it, and about every second Biology card a student sees has a proper textbook picture. NEET tests and accounts come from neetlive.ai.

Version 8 replaces Version 7 and keeps everything in it. It adds a fixed quality-and-cost system for making cards and pictures:
- a "card factory" where free tools do almost all the work;
- AI only where a tool cannot decide, cheapest first;
- quality gates no card can skip;
- one pilot that measures quality and cost before anything is scaled.

All work stays paused until this plan is approved. Nothing built so far is removed.

## Who it's for

| | Class 11 | Class 12 | Dropper |
| --- | --- | --- | --- |
| **NEET** (blue) | NCERT chapters from day one; NEET in 2028 | Boards and NEET together; NEET in 2027 | Full syllabus, practice, rank, colleges and counselling all year |
| **JEE** (crimson) | Unchanged | Unchanged | Unchanged |

- **NEET students:** questions they can trust, because every card shows where it comes from. Everything else NEET needs is in one app.
- **JEE students:** today's app, unchanged apart from the Witcircle name and logo.
- **Students who study for both:** one profile; they switch exams at any time.
- **Guests:** play Quiz or practice without signing in. Their play moves to their account at sign-in.
- **The owner:**
  - one control room for every switch, chapter, card, source, picture, table and story;
  - a short report after every batch: what was made, what was held, and what it cost.
- **neetlive.ai's team (and later the Witcircle website):** a written contract to build to, and a checklist for going live.

## Core features and experience

### 1. Everything on by default
- **On from the first release:** the exam and class choice, the existing students' question, the Witcircle logo, and NEET.
- **Turning parts off:** the owner turns parts off in the control room. Safe mode, the emergency button that sends every student back to JEE, stays off.
- **Chapters:** every NEET chapter is open by default; held cards are never dealt.
- **Official tables:** each opens as soon as its numbers match their source document.
- **Control room:** one web page with its own sign-in (the jeelive.ai owner/admin email and password). It is reached from a "Control room" row in Account that only the owner sees, and it works on a phone browser.
- **Witcircle identity in the store build:** the name Witcircle, the package `com.witcircle.app`, the owner's logo as icon and splash, and share texts that say Witcircle.

### 2. The card factory: real-source cards, quality first, cost second
Cards are made in ten fixed steps. Free tools do steps 1–5 and 8. AI is used only in steps 6 and 7, and later for picture labels, always the low-cost model first. A strong model is called only when the cheap one disagrees, and the owner only when both disagree. Every card is processed once; its result is stored and never paid for again.

1. **Collect (free):**
   - Sources, most trusted first:
     - **A:** NTA's NEET papers and final answer keys for every year available, plus NCERT Exemplar with the answers printed in the books.
     - **B:** open question sets released on the internet under open licences.
     - **C:** coaching websites and Pinterest, used only for chapters A and B leave thin.
   - The link of every item is saved.
2. **Read (free):** tools take out the question, four options, the key and any figure, plus the Hindi wherever the source has it.
3. **Clean (free):** automatic rules. A card failing any rule is set aside (kept, never dealt). A card must have:
   - four different options and exactly one key;
   - the figure, if the question mentions one;
   - no broken symbols;
   - no other brand's logo or watermark.
4. **Merge the same question (free):** across all sources and against today's 8,083 cards, keeping the most trusted source.
5. **Tag (mostly free):**
   - NEET chapter, Physics/Chemistry/Botany/Zoology and Class 11/12, by matching words to the NCERT chapters;
   - the low-cost AI only for the few a tool cannot place.
   - Speed: "quick" questions go to timed Quiz; long ones (long match-the-columns, long statements) go to practice sets.
6. **Check the key (low-cost AI):** one low-cost model solves each card without seeing the key.
   - **It agrees:** done.
   - **It disagrees:** a strong model solves it.
   - **The strong model also disagrees:** the card waits for the owner in the review screen.
   - Source A keys win unless the strong model shows the card was read wrongly from the paper. Source C cards need the first two answers to agree.
   - Questions NTA dropped, or accepted two answers for, are not used.
7. **Explain (low-cost AI, once):**
   - **Source has an explanation:** it is kept.
   - **No explanation:**
     - a low-cost model writes one to three sentences from the NCERT chapter's own text;
     - a second low-cost model confirms the explanation leads to the key;
     - if it doesn't, the strong model writes it;
     - if that also fails, the card plays with its NCERT chapter and no explanation.
8. **Source line and credit (free):** for example "NEET 2024 · NTA", "NCERT Exemplar · Class 11 · Ch 5", or the website's name.
9. **Owner sample:**
   - before a chapter goes live, the owner sees a few random cards from it on the phone, in the control room, and can hold any;
   - if any wrong key is found, the whole chapter's AI-checked cards go to the strong model once.
10. **Release:** sourced cards are dealt first in every chapter. Today's checked cards fill gaps, so no chapter is ever empty. Nothing is deleted.

**After release:**
- **Reports:** "Report this card" stays. Three reports hold a card until it is checked.
- **One-tap source switch:** the owner can hide all cards from any one source at once, for example if a complaint arrives.
- **Built once:** the factory is built once and reused for every new NTA paper each year, and later for JEE.

**Today's 8,083 cards:**
- They were made by the app's earlier build: Physics and Chemistry copied from the JEE bank, Biology written new.
- They passed one automatic check. The 396 held cards were repaired, and a third check against NCERT's text releases 8 more and retires 6 with wrong keys.
- They stay as gap-fillers.

### 3. Biology pictures: half of what a student sees, mostly free
- **Target:** in Biology rounds, about every second card shows a picture. The bank is built toward half of all Biology cards having one.
- **Figure questions (free):**
  - a previous-year or Exemplar question about a figure carries the figure, cut from the source;
  - a question that names an NCERT figure gets that figure from the NCERT book.
- **Label cards (no AI writing):**
  - tools cut each labelled NCERT figure from the book and read its printed labels;
  - the labels are covered and letters A–F are put in their place. "Which part is C?" is answered by the book's own label.
  - One figure makes several cards, and many hundreds of NCERT Biology figures are available.
- **Other pictures:**
  - Wikimedia Commons and OpenStax where NCERT's figure is unclear;
  - Pinterest only when no other source has the figure;
  - never a picture with another brand's logo or watermark.
  - The source is written under every picture.
- **Picture check (low-cost AI):** one low-cost model names each marked part. If it differs from the book's label, a strong model looks; if that still differs, the card is held.
- **Fairness:** a picture that would show the answer appears only after the answer, with the explanation.
- **Light on data:** pictures load when a card needs them and are kept on the phone. Offline download can include the chosen chapters' pictures. The app itself stays small.
- **Already done:**
  - The heart, nephron and flower are redrawn on professional Wikimedia pictures.
  - 12 of their 18 letters pass, and clearer points are found for 4 more. The last 2 are placed in Part 3.

### 4. The pilot: measure before spending
- **Four chapters first:** one Botany (Morphology of Flowering Plants), one Zoology (Breathing and Exchange of Gases), one Physics and one Chemistry.
- **The pilot report shows:**
  - cards made per source;
  - cards held and why;
  - wrong keys found in the owner's sample;
  - the share of Biology cards with a picture;
  - the real AI cost per 100 cards;
  - the projected cost for all 84 chapters.
- **Gate:** the rest of the factory runs only after the owner's OK on this report. That is the one stop in the card work.
- **Pass mark:**
  - no wrong key in the owner's sample;
  - every picture card's letter on the right part;
  - no card without a source line.

### 5. NEET Quiz, complete
- **Chapter order:** ordered by class: Class 11 first, Class 12 first, or all.
- **Played among NEET students only:**
  - quests and revision cards, and the weak-topic sprint;
  - duels, quick match and practice against the bot;
  - cups, Cup Night ("PCB Mixed"), gangs, leagues and the trophy room.
- **All India Rapid:** 45 cards a day (11 Physics, 11 Chemistry, 12 Botany, 11 Zoology), the same for everyone, with sourced cards first.
- **Downloads and guests:** offline download, and a guest's play moves to the account at sign-in.
- **Rewards:** coins and diamonds work as in JEE. A guest move is protected:
  - once per guest, and into only one account;
  - at most 2,000 coins and 20 diamonds of each colour;
  - claimed quests are never paid twice.

### 6. NEET tests: the player, results and My Tests, ready for neetlive.ai
- **Test player:** the NEET pattern by default (180 compulsory questions, 180 minutes, +4 / −1, 720 marks); each test brings its own rules. Physics, Chemistry, Botany and Zoology tabs, a palette and mark for review.
- **OMR mode, optional:** the test is always online. A student can switch on an NTA-style bubble sheet under the questions. Normal online mode is the default.
- **Answers are never lost:** saved on every tap, resumed after a network drop, and a submit never counted twice.
- **Results and analysis, kept forever:**
  - marks by subject and chapter, time per question, mistakes and solutions;
  - a projected marks and rank band;
  - an Analysis PDF in NEET Blue with the Witcircle logo.
- **NEET practice, live now:** chapter, subject and mixed sets from approved cards, the long sourced questions included. Always called "practice", never a paper or a mock.
- **My Tests for NEET:**
  - practice now, with shelves ready for neetlive.ai's full PYQ papers, mocks, chapter tests and the All India series, each labelled with its source;
  - until neetlive.ai is connected: "NEET tests neetlive.ai se aa rahe hain", with a way into practice.

### 7. NEET Rank
- **Official numbers:**
  - NTA's 2024–2026 results: candidates, qualified, cut-offs and percentiles by category, toppers, tie-break rules;
  - the source document and page shown on every number;
  - public analyses shown under their own names.
- **Estimators:** marks to rank, rank to marks, percentile to rank and category rank, each marked as an estimate.
- **My rank:** an expected band from tests and practice, target marks for a dream college, the gap by subject, the chapters to fix, Rank World and College World.

### 8. Counselling, complete
- **MCC:**
  - who counsels which seats (15% All India Quota, AIIMS, JIPMER, deemed and central universities, ESIC, AFMC, BHU/AMU);
  - registration, fees, choice filling, locking, Rounds 1–3 and Stray Vacancy;
  - upgrade and exit rules, documents, mistakes, the official calendar and notices.
- **Seats and closing ranks:**
  - the MCC seat matrix and round-wise ranks, 2024–2026;
  - college pages (type, seats, fees, bond, trends) and comparison;
  - MBBS and BDS.
- **All 36 states and UTs (85% quota):**
  - authority, portal, domicile, rounds, documents, fees, bond;
  - state closing ranks where published;
  - "Which states can I apply in?"
- **College predictor:**
  - inputs: rank or marks, category, PwD, domicile, course;
  - each college shown as safe, possible or reach, with chances by round, fees and bond;
  - a choice-filling order to export;
  - honest limits: it is based on past years.
- **Beyond MBBS:** AYUSH (AACCC and states), BVSc (VCI and states), BSc Nursing; a course chooser, a scam-agent warning, and NMC rules for MBBS abroad.

### 9. NEET Stories and Home
- **Stories:**
  - topper journeys, Biology wonders from NCERT (with the same sourced pictures), an exam-day guide, counselling steps, mistakes to avoid;
  - a daily story from yesterday's hardest card;
  - editions per class, edited by the owner.
- **Home:**
  - a countdown to NEET 2027, today's plan (quiz, practice, revision) and, once connected, today's series test;
  - a rank snapshot and a counselling card in season;
  - weak chapters, the streak, and the NMC syllabus with an NCERT chapter tracker.

### 10. Accounts and the neetlive.ai pipeline
- **Now:**
  - a jeelive.ai account (phone and PIN) signs in for JEE and NEET;
  - each exam keeps its own progress;
  - coins, diamonds, store items, avatar, streak and friends are shared.
- **Once neetlive.ai is connected:**
  - NEET students sign in with neetlive.ai, and JEE students keep jeelive.ai;
  - earlier NEET progress on a jeelive.ai account moves over once, by signing in to both.
- **The pipeline:**
  - two sources on the app's server: jeelive.ai for JEE, neetlive.ai for NEET;
  - phones never talk to the websites directly, and keys stay on the server;
  - it carries sign-in, sign-up, tests, series, answers, submit, results, the Analysis PDF byte for byte, PYQ papers and rank, with the same rules as JEE.
- **Proven before neetlive.ai is ready:** the NEET source is pointed at jeelive.ai itself, and every flow is run end to end.
- **Connecting later:**
  - neetlive.ai's address and key go into a secure card;
  - one switch turns it on, with no new build;
  - if a source is down, only its tests say "back soon".
  - The Witcircle website later plugs into the same two sources.
- **Handoff for neetlive.ai's team:** the contract and test cases, how keys are issued, NEET sign-in and sign-up through Witcircle, a go-live checklist, and a note on the merge choices.

## User flow

1. **First open:** pick the exam, then the class. Two taps.
2. **Play or sign in:** play as a guest, or sign in. A guest's play comes along at sign-in.
3. **NEET Home:** today's plan, the rank snapshot and Stories.
4. **Practise:** Quiz by chapter, with sourced cards first, each showing its source and, in Biology, often a picture. Then All India Rapid, cups and duels against NEET students, and practice sets.
5. **After each answer:** right or wrong, the short explanation, the NCERT chapter and the source; "Report this card" if it looks wrong.
6. **Test** (once neetlive.ai is connected): pick a PYQ paper, mock, chapter test or series day, in normal mode or with OMR on. Submit, see the analysis and solutions, download the PDF, jump to weak chapters.
7. **Rank:** expected band, target marks and official numbers with sources.
8. **Counselling:** MCC or the student's state, colleges and closing ranks, the predictor, a choice list to export.
9. **Switch exam** from the Home chip or Account → "Meri taiyari"; a running test or match finishes first.
10. **The owner:**
    - turns parts on and off;
    - sees cards by source and decides doubtful keys;
    - samples each chapter before release and hides a source in one tap if needed;
    - reviews pictures, checks tables and edits stories;
    - reads the batch reports with their cost.

## UI/UX feel

- **NEET Blue:** navy and sapphire with an icy glow and silver-blue metal. The same game-like world as JEE.
- **Colours with fixed meanings:** gold for rewards, green for right, red for wrong; Botany green, Zoology a warmer green.
- **Cards:** the question first, a small grey source line under it. Pictures sit on a white panel with their credit, sharp on small phones; no rough drawings anywhere.
- **Built for phones:** thumb-friendly, glanceable, fast on low-end phones, light on data, offline wherever possible.
- **Words:** Hinglish, short and friendly; "medical college" and "AIR", never JEE words on NEET screens.
- **Honest:** every number and card shows its source, estimates are called estimates, practice is called practice, and nothing is a dead end.
- Checked at 390 × 844 and 340 × 720, in both exam colours.

## Implementation phases

### Phase 1 (MVP, built now): twenty-two parts, in small pockets
Every pocket has one written goal and one "done" check before it starts, changes nothing outside itself, and is checked once. Each part ends with one regression of the whole app and a short report to the owner: what was finished and what it cost. A part is not "done" until its report is given.

**Where things stand:**
- **Done:** Parts 1 and 2.
- **Checked and working (iteration 211):** the guest move (fraud-safe, 2,000-coin and 20-diamond caps), the new heart, nephron and flower pictures, and the NCERT third check (13 cards still held, 7,509 playable).
- **12 Dec:** full regression run (161 suites); the few failures were test-side (dates, an old mock, route teardown, exit codes) and are fixed and re-run. Parts 4–6 pilot built and run: 461 sourced cards held for the owner's approval (`plan/witcircle/v8/pilot/REPORT.md`).

1. **Everything on by default; control room; Witcircle identity.** Done, including Firebase for `com.witcircle.app`.
2. **NEET cards a student can trust:** checks, held cards, review screen, reports, the 396-card repair. Done. The NCERT third check is applied with Part 3.
3. **NEET Quiz complete.**
   - Built: NEET-only cups, Cup Night, challenges, leagues and gangs; class order and NEET words; per-exam owner numbers; the guest move.
   - Also done: picture letters (nephron C held), practice against the bot, the NEET Blue share card, both colours at both sizes.
   - Left: the Part 3 report (after the re-run of the regression's failed suites).
4. **The card factory and the pilot:** steps 1–10 built once. The four pilot chapters are run through it, then the pilot report, then the owner's OK.
   - Built and run (12 Dec): `plan/witcircle/v8/factory/` (collect, read, clean, dedupe, key check, explanations, sample, release), `backend/wc_factory.py`, control room *Card factory (V8)*. 461 ready, 78 held with reasons, US$4.40 (≈ $0.95 per 100 cards). Sample keys 0 wrong, every picture letter right, every card shows its source; Biology pictures 33% (target ~50%: hand crop boxes planned).
   - Waiting: the owner's approval of the pilot report.
5. **The card factory at full scale:** Biology chapters first, then Chemistry, then Physics, in batches, with a report after each batch.
6. **Biology pictures:** NCERT figure cutting, label cards, figure questions, Wikimedia and OpenStax, the picture check, pictures kept on the phone. Built alongside Parts 4–5, chapter by chapter.
7. **NEET test player:** normal online mode, optional OMR mode, saving, resuming, offline-safe submit.
8. **Results and analysis:** subject and chapter analysis, solutions, projected band, Analysis PDF.
9. **My Tests for NEET:** practice now; shelves ready for neetlive.ai.
10. **NEET practice sets** from approved cards, the long sourced questions included.
11. **NEET Rank I:** official NTA numbers 2024–2026, estimators, sources.
12. **NEET Rank II:** my expected rank, target marks, gap plan, Rank World and College World.
13. **Counselling I:** the MCC journey, rules, documents, calendar, notices.
14. **Counselling II:** MCC seat matrix, round-wise ranks, college pages, comparisons.
15. **Counselling III:** every state and UT, the 85% quota.
16. **College predictor** and choice-filling order.
17. **Beyond MBBS:** BDS, AYUSH, BVSc, Nursing, course chooser, scam warnings.
18. **NEET Stories:** editions, topper journeys, Biology wonders, counselling and exam-day stories.
19. **NEET Home complete:** countdown, today's plan, syllabus tracker, share cards, PDFs.
20. **Accounts:** one profile for both exams, shared rewards, per-exam progress, deletion, store-review account, moving NEET progress to neetlive.ai.
21. **The neetlive.ai pipeline and handoff:** two sources, the contract, NEET sign-in and tests proven against jeelive.ai, one switch, and the handoff pack and website path.
22. **Ready to publish:** full regression, one real-phone internal build, store and policy readiness, rollback plan, go/no-go report.

### Phase 2: connect neetlive.ai, then publish Witcircle
1. **Connect:** neetlive.ai's address and key go into a secure card, and every NEET flow runs live against it.
2. **Check:** NEET students sign in with neetlive.ai, earlier NEET progress moves over, and neetlive.ai's PYQ papers, mocks and series fill My Tests.
3. **Store:** the owner publishes Witcircle as a new app, `com.witcircle.app`, from the new company's Google Play (and Apple) account.
4. **JEELIVE:** the JEELIVE app stays live. A "Witcircle aa gaya" note in it is ready, off until Witcircle is in the store.

### Phase 3: later
- The Witcircle website, with the sources re-pointed to it, and the neetlive.ai/jeelive.ai merge if chosen.
- Each new NTA paper through the same card factory every year; JEE cards from real sources the same way.
- Seasons, an editable rulebook, exam-specific notifications, more languages.

## Assumptions

- **Quality is never traded for cost:**
  - no card skips a gate;
  - where a cheap check is unsure, the strong check runs;
  - where both are unsure, the card waits for the owner instead of being dealt.
- **Where money is saved:**
  - free tools do the reading, cleaning, merging, tagging, figure cutting and label cards;
  - AI writes no questions;
  - each AI step runs once per card, cheapest model first, and results are stored;
  - no AI cost per student, and no new paid services.
- **Build effort:** the card factory is built once and reused for every source, every new paper and later JEE. Each pocket's work is planned before it starts; there is no unplanned exploring or random testing.
- **Pilot first:** spending beyond the four pilot chapters waits for the owner's OK on the pilot report, with its real cost per 100 cards.
- **Sources and credit:**
  - every card and picture names its source;
  - the owner takes responsibility for using NCERT, coaching-site and Pinterest material with that credit, as he asked;
  - coaching-site text becomes the app's own card text, and pictures with another brand's logo or watermark are never used;
  - any one source can be hidden in one tap.
- **Previous-year questions:** single NTA questions are Quiz cards tagged with their year. Full PYQ papers and mocks come only from neetlive.ai.
- **Today's cards:** all 8,083 stay as gap-fillers, behind sourced cards. Nothing is deleted.
- **Pictures:**
  - "every second Biology card a student sees" is reached by dealing, as the bank grows toward half;
  - label cards are new cards made from NCERT's own labels;
  - pictures are fetched when needed, not built into the app.
- **OMR:** optional inside the online test. Normal mode is the default.
- **Language:** English first, with Hindi wherever the source has it.
- **Defaults and switches:**
  - every Witcircle part is on by default, and safe mode is off;
  - all 84 NEET chapters are open; failing cards are held, never deleted;
  - official tables open once their numbers match their documents.
- **NEET tests:** come only from neetlive.ai, from Phase 2. Until then, NEET students get practice sets labelled as practice.
- **Accounts:**
  - until neetlive.ai is connected, a jeelive.ai account works for both exams;
  - after that, NEET students use neetlive.ai, which answers sign-in the same way jeelive.ai does.
  - A guest's play moves at sign-in only in the Witcircle app; the old JEELIVE app keeps its fresh start.
- **The store:**
  - Witcircle is a new app (`com.witcircle.app`, name Witcircle, the owner's logo), published from the new company's account after Phase 2;
  - JEELIVE stays live, and students sign in with the same details;
  - one private internal build at the end of Phase 1 checks what the preview cannot.
- **The company:** shown as "Witcircle" until the owner gives the registered name.
- **Test pattern:** NTA's bulletin by default (180 compulsory questions, 180 minutes, +4 / −1); each neetlive.ai test can bring its own.
- **Counselling scope:** MCC plus all 36 states and UTs, MBBS and BDS, with AYUSH, BVSc and Nursing as guides; data 2024–2026, updated each year.
- **Numbers:** official numbers only from official documents; public analyses under their own names.
- **Not in Phase 1:** push notifications. Home shows reminders instead.
- **Fixed rules:**
  - nothing is deleted from the database, and no expiry is added;
  - JEE students' app stays as it is;
  - only the owner publishes and makes store builds.
