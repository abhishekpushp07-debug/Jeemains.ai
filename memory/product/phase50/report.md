# Phase 50 report: medical colleges made presentable, in-place reading, NEET Cut off in Rank (15 Dec 2026)

Medical stream only. Engineering, the JEE Rank tools, Home, Rapid Fire, Chapter Stories and Dream are unchanged
(Q-494: 0 differences over 100 engineering colleges). No AI text, no content or photo changes in the database.

## Numbers (Q-488..494)
| Q | What | Must | Result |
|---|---|---|---|
| Q-487 | owner's score | ≥ 80 | owner, after the phase |
| Q-488 | medical tabs missing headline / big number / visual, raw label, placeholder | 0 | **0** (18 colleges, 143 tabs: 135 presented + 8 photo; every sentence matches the template file) |
| Q-489 | NEET Cut off rows not matching their MCC PDF line | 0 | **0**: 8,961 rows re-found on their page by a second reader (pdftotext); hand check 30 random rows: 30/30 agree |
| Q-490 | MCC institutes with MBBS closing ranks, per round | R1 ≥ 95 % | **100 % every round**: R1 477/477, R2 497/497, R3 502/502, Stray 290/290, Special stray 40/40 |
| Q-491 | Admission rows whose Rank link opens a different college or number | 0 | **0**: browser, 112 chips tapped over 16 colleges; API, 163 links (chips, See all, hero chip) |
| Q-492 | tap a section → in-place card fully shown (export, 4× CPU, Fast 3G) | p95 ≤ 150 ms | **p95 86 ms**, p50 40 ms, 39 taps, 6 colleges |
| Q-493 | failing tabs (fit + contrast), 18 colleges × 4 variants | 0 | **0**: story mode 642 tab checks, in place 572 tab checks |
| Q-494 | engineering colleges / screens changed | 0 | **0**: API diff over 100 engineering colleges (full, cover and all 1,200 sections); `present()` returns each engineering document untouched; the tester re-ran JEE Dream / Compare / Cut off pill / Home: unchanged |

**Dataset coverage:** MCC NEET-UG 2025, Round 1, Round 2, Round 3 (the revised = final list), Stray Vacancy and Special
Stray Vacancy, MBBS + BDS, every quota; 591 institutes, 8,961 closing rows; 16 of our 18 live medical colleges tied to
their MCC institute (Amrita and NIMHANS are not in the MCC lists). Every table row was read: Round 1 serials 1–26,608 and
Round 2 serials 1–35,551 all present, none missing.

**Release:** `r-74fcc3295d29e2a4` (the dataset and the template file ship in it, sha256-checked; `release check` ok).

## What was built (pockets)
- **a) Dataset + verifier.** `research/mcc_tables.py` reads each PDF page's ruled table cell by cell (pdfplumber), because
  the later-round PDFs centre multi-line cells and put several rounds side by side, so a line reader loses rows.
  The Phase 43a rules are unchanged: a seat counts when allotted / upgraded / retained, PwD candidates get their own
  "<category>-PwD" row, and closing rank = the highest AIR allotted in that round. `research/neet_build.py` builds
  `data/colleges/neet/mcc_2025.json`. Short names come from the later rounds' own short-name columns, joined by the
  candidate's rank; a name wrapped mid-word is joined back; quota spellings that wrap are unified.
  `proof/neet_verify_50.py` is the verifier (every row re-found on its page, plus the 30-row hand check).
  **Finding:** the Phase 48 line reader got 5 of 105 Round 1 tab numbers wrong, all too low:
  - JIPMER Internal OBC: 37,117 → 41,317
  - JIPMER Internal SC: 114,371 → 125,675
  - NRI Open at SOA, Datta Meghe and Sri Ramachandra

  The reason is that it missed rows where columns are only one space apart. I checked each against the PDF text
  (e.g. R1 serial 10860, AIR 41317, Internal-Puducherry, JIPMER, OBC, Allotted). The college pages now read the dataset,
  so these show correctly.
- **b) Rank → NEET Cut off** (`src/jl/rank/Neet.tsx`). Choose a college, then MBBS or BDS, then a quota; you get
  category rows (PwD rows separate) with the closing AIR per round. It reuses the JEE tools' Strip, Switch, Toggle,
  Chooser, CollegeSearch sheet, RowCard and Cells, so it has the same JEELIVE look. The state quota line and the
  state's official link (when known) are shown.
- **c) Rank → NEET College world + saved NEET rank.** Enter your AIR, category and PwD. You get, quota by quota, the MCC
  colleges whose closing rank was at or beyond your AIR in any round (your own category and General). The rank is saved
  (`rank.neet.v1`) for "Your chance". Rank shows the same two JEE tiles (ToolGrid `only=`).
- **d) Template file + medical tab redesign.** `data/colleges/templates/medical_copy.json` is the one reviewed file
  that holds every sentence. `features/colleges/medical_present.py` fills it with sourced numbers. A sentence with a
  missing value is dropped; a section with nothing sourced to show (15 × "Fees: Not available") is not shown at all. Its
  stored tabs stay in the database, and the official site is still on Contact. Each tab has a headline, 1–3 big numbers
  and one visual: an NIRF sparkline, category chips, a parts bar or icons. Raw labels are cleaned
  ("UG [5 Years Program(s)]" → "UG · 5-year course").
- **e) Hero + Your chance.** The hero has a type chip and 3 sourced chips: NIRF Medical 2025, MCC Round 1 MBBS seats,
  and the General AIQ AIR (which opens Rank). "Your chance" shows Safe / Close / Reach / Tough for your category and
  General on the AIQ and Deemed quotas. It uses the latest round read, with a fixed footnote. With no saved rank it shows
  "Apna NEET rank daalo", which opens NEET College world.
- **f) In-place reading** (`src/colleges/medical/InPlace.tsx`). Each section is a row with its headline. Tapping it
  opens a glass card right there with the same tabs as story mode. You swipe between tabs or use the dots. Swiping down
  on the top bar or tapping ✕ closes it, and the page returns to the same scroll position. "▶ Stories" keeps the
  full-screen story mode. Sections load early, so a card opens at once.
- **g) Deep links.** Admission chips, "Saare cut-offs dekho", the hero chip and the Your chance rows open
  `/rank?tool=cutoff&exam=neet&college=…&quota=…&category=…` with all three picked. The numbers on both sides come from
  the same dataset rows.
- **h) LQIP.** The cover carries a 24-px WebP data URI (183 bytes for AIIMS) of the hero and of the first section's first
  photo. It is shown at once and then the real photo replaces it.
- **i) Checks.**
  - `qa.py --mode inplace` (new walker `phase50/fit50_inplace.py`) and story mode on the 18 colleges.
  - `proof/medical_check_50.py` covers Q-488, the Q-491 API side and Q-494.
  - `proof/deeplink50.py` covers the Q-491 browser side.
  - `proof/inplace50.mjs` covers Q-492.
  - `proof/neet_verify_50.py` covers Q-489 and Q-490.
  - The new tests are in `tests/test_phase50_neet.py`. The two stale Phase 47 pinned tests were updated to the medical
    rows (by design).

## Speed (Phase 49 budgets)
Q-481, first photo cold on the medical pages: **1,148 ms** (≤ 1200; it was 1,388 in Phase 49), thanks to the inline preview.

The other Phase 49 timings came out higher on this run than in Phase 49 (cold open 1,146 ms, cached 431 ms, photo repeat
450 ms). An A/B on the same machine shows this is not caused by Phase 50:
- Phase 49's colleges path (Phase 50's page and tab changes taken out): cold 1,142 / cached 448 ms.
- Phase 50: cold 1,147 / cached 452 ms. The difference is noise.

The container restarted several times (see Restarts); afterwards Lighthouse had to be reinstalled and the old exports
were gone, so the Phase 49 figures were measured in a different environment. The 30-college soak shows heap +9.7 MB (≤ 20) and 0 crashes.
Recommendation: the tester re-measures the Phase 49 budgets in one environment.

## Restarts
- **Backend:** I restarted it 11 times (`supervisorctl restart backend`), each to load new code or the template file
  (cached in memory): about 12:2x (LQIP), 12:47, 12:49, 12:56, 13:04, 13:55, 13:56, 14:05, 14:06, 14:11 and 14:40 UTC.
- **Container:** the whole container (supervisord, so backend + Metro) started 9 times between 12:52 and 13:50 UTC: at
  12:52, 13:03, 13:11, 13:18, 13:27, 13:34, 13:40, 13:47 and 13:50. I did not issue these. The first came while my first
  verifier run held the 3,237-page Round 2 PDF in memory (pdfplumber), which very likely ran the container out of memory.
  The verifier now uses pdftotext and is light. I could not find the cause of the later ones, and there have been none
  since 13:50. The owner may have seen these as crashes in Expo Go.
- **Metro:** I did not restart it myself.

## Self-test (testing agent, /app/test_reports/iteration_64.json)
Backend 12/12 + ad-hoc validation; UI flows all pass at 390×844 and 340×720 (in-place, deep links 206 / 207, College
world, Your chance, story mode, engineering unchanged, JEE Dream / Compare / Cut off pill). Its findings, all fixed:
- **Bug (fixed):** NEET Cut off → BDS while an MBBS-only college was chosen spun forever. Now the choice is cleared (or
  "no BDS seats" is said).
- **Minor (fixed):**
  - College world now marks quotas with their own eligibility (NRI, ESI, minority, domicile).
  - The Your chance row reads "(Round 2, 2025)".
  - The hero stat chips are one sideways row, so they never push the text into the initials on a page without a photo.
  - A medical college with no sections yet keeps the plain page.
  - MCC's split last letters are joined back ("AHMEDABAD").
- **By design:** Kasturba and KIIT have no Rank link because they are held (not live); only live colleges are tied.

## Backend suite
`tests/` (the Phase 49 suite, now incl. `test_phase50_neet.py`), at nice: **588 passed, 2 skipped, 0 failed** (12 min 10 s). The 107 tester files in
`e1_tests/` were not part of the Phase 49 suite: 21 of them fail with older-phase pinned expectations (counts 379 → 424,
batch report rows, release pins, Phase 48 vision engineering picks), none about Phase 50; I left them (the two Phase 47
pinned ones the CTO named were updated).

## Notes for the tester
- These saved checks expected the old NEET screens and are now stale by design:
  - `rank-neet-soon` and `p28-placeholders-layout-340`: NEET Rank is no longer "jald aa raha hai".
  - `p39b-neet-medical-dream`: a medical page now shows Your chance + in-place sections instead of the quick facts +
    rings. The rings are behind "▶ Stories".
- The state quota links were checked from our server (200). Uttar Pradesh's upneet.gov.in did not answer, so it shows
  the line without a link.
- Not done: no Expo Go device check here; the owner should check on his phone.
