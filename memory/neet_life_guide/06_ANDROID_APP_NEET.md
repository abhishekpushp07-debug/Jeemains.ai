# 06 · Guide for the app team: a NEET Life Android app

**Owner ke liye:** Yeh file app wale job ke liye hai. Aap ise GitHub se app wale job tak pahunchayenge (jaise abhi karte hain).
Website ka agent app wale agent se seedha baat nahi kar sakta.

## How the JEELIVE app and website work together today
- One back end (the website's FastAPI, `https://jeelive.ai/api/...`) owns all truth: accounts (phone + PIN), papers, attempts, scores.
  The app and the website are two views of it. The app does not keep its own copy of scores.
- Contracts the website wrote for the app: `/app/handoff/website_to_app/` (README, 01_JAWAB_42_LINE, 02_TAGS_LEVEL_FORMAT,
  03_OWNER_FAISLE_30NOV, 04_FEATURE_SYNC_CHECKLIST, 05_SCORE200_CONNECTION, 06_TEST_PASS_AITS, 07_JAWAB_1DEC).
- The app also has its own app server for Rank, Mission and Dream college (`backend/tejas/app_connect.py` talks to it).

## A NEET Life app: the steps
1. New app job: import the JEELIVE app code from GitHub (branch `App`) into a new job named "NEET Life app".
   Save its work to a **new** repository or branch, never `App`.
2. Point the app at the **NEET Life** website's API (its own domain), never `jeelive.ai`.
3. New package id / Play Store listing (for example `com.<owner>.neetlife`; the owner decides). The website's Rapid Fire / QUIZ
   button and the App-first switch then open that listing (`components/BottomTabs.js` `PLAY_STORE`).
4. Repaint with NEET Life colours (07_THEME.md): baby pink + blood red.
5. Contracts that carry over unchanged in shape: accounts, papers, attempts, results, analysis, My Tests, Misfire, Student Choice,
   High Chance, All India series, tags door, Aage ke AITS. Their **content** changes (PCB, 180 questions, 720 marks).
6. Contracts that change: Rank (NEET predictor, MCC + state quota), 2027 Jan Attempt and Matched (JEE shifts; NEET has one paper),
   Score 200 (only if NEET banks exist).
7. The player: MCQ only (no numerical keypad), 180-question palette, Biology section(s).
8. Expo / React Native rules: `/app/memory/skills/skills/expo-engineering/SKILL.md`.

## What the app team needs from the NEET Life website (to be written in the NEET Life job, one file each)
- `01_ACCOUNTS.md`, `02_PAPERS_AND_PLAYER.md`, `03_RESULTS_ANALYSIS.md`, `04_SERIES_NEET.md`, `05_RANK_NEET.md`,
  `06_CHOICE_MISFIRE_HIGH_CHANCE.md`: same layout as `/app/handoff/website_to_app/`, with NEET values and example JSON from the
  NEET Life preview.
