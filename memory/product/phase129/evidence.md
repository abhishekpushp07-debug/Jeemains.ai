# Phase 129 evidence: Rajasthan, Madhya Pradesh, Uttar Pradesh, Punjab

Release: `release_p129.json` (`on: true` in the flip commit). Before the flip, MP was tested only through the preview-only `/tmp` marker; production never honours it.

## Discovery (REQ-12901): pod → Wayback CDX (with retries; the archive answered 503 often) → 3-way intake (`intake129.py`, every URL on `register.json` with its outcome)
- **MP (DME, dme.mponline.gov.in, government):**
  - The CDX of `DMEUG/2025/` listed DME's own **official opening/closing reports**:
    - R1 `…Opening Closing _FR_V001_30` and its revision `…Revised First Round Allotment Opening Closing _FR_V002_34` (20.08.2025)
    - R2 `…Second Round Allotment Opening Closing … SR_REPORT_65` (22.09.2025)
    - Mop-up `DISPLAY_OPENING_CLOSING MOPUP ROUND V2_93` (05.11.2025)
  - All were fetched by the pod and stored with sha256.
  - The R1 candidate-wise allotment list from P125 (198 pages) was parsed as a cross-check (`mp129.py`) but is not served: the official report is the better source.
  - V001_30 is superseded by V002_34.
  - The 2-page Guru Gobind college allotment (`_110`) is a single-college special list and is not used.
- **RJ:**
  - `rajugneet2025.in` (the 2025 counselling site; the domain is now parked) held allotment lists R1–R6 (CDX).
  - **REQ-12902:** it is not a government domain, and no official Rajasthan government page naming it as the 2025 site could be stored. The medicaleducation.rajasthan.gov.in / rajmedical.org captures were unreachable, redirected, or say nothing of it.
  - Its 3 fetched lists are on the register as **rejected** (REQ-12902). RJ is **Not published yet**.
- **UP:**
  - The 2025 news pages (Wayback, Aug–Nov 2025) link only schedules, notices, merit lists and seat matrices; the allotment results were on the online result page (`resultuG.aspx`). No 2025 allotment / opening-closing PDF was found.
  - The candidate merit-list PDFs found have no Wayback capture.
  - UP is **Not published yet**, with the exact titles to look for.
- **PB:** the BFUHS live site has no 2025 MBBS/BDS round files, and the Wayback CDX for bfuhs.ac.in / bfuhsonline.ac.in returned 503 on every retry. PB is **Not published yet**.

## MP data (REQ-12903..12907)
- **Rank:** NEET AI rank, as printed, so AIR fit bands compare on the same scale.
- **Rows:** institute + course + institute type + MP-domicile status + the **seat's** allotted category/class, as printed (e.g. UR/X/OP, SC/FF/OP).
- **Mop-up two-row groups (root, 29 Dec):** the Mop-up report prints 129 seat groups on two adjacent rows with no column telling them apart. They are **never combined**: both printed values are shown as-is ("Closing: 268,665 · 229,261 (do rows printed)"), the fit band uses the larger closing AIR, and an info note explains it. Full-row check of the SERVED API (`fullcheck_mp_served.py`): R1 489, R2 392, Mop-up 287 (129 two-row), 0 mismatches.
- **Privacy:** aggregates only; no names, roll or application numbers (test).
- **Rounds:** each round's source line carries its printed date.

## Checks
- **Full-row check** (`fullcheck.json`): R1 489 / 489, R2 392 / 392, Mop-up 287 / 287, **0 mismatches**.
  - Build reader: pdfplumber cells, columns named by the rotated header, decoded.
  - Second reader: poppler `-raw` header order with `-layout` row values, independent of pdfplumber.
  - One second-reader fix: R2 prints TOTAL and the domicile flag without a gap ("5Y").
- **20/20 samples** ×3 (`spot_mp.json`).
- **Independent test, iteration 116:** the tester's own reader (header word positions) matched every served row, 0 mismatches. The merge was verified on all 129. UI, API and speed pass; median 384 ms at 4× CPU; 13.1 KB gz.
  - Fixed: MP's main seat types now lead the chip list, the printed dates are shown, and the merge has its info note.
  - Open: MP colleges have no catalog id, the P130 names-only catalog pocket.
- **Snapshot:** `snap126.py diff` = 0.
- **Memory:** niced, prlimit, 0 pod restarts.

## Punjab: found after all (REQ-12901 retry)
- A later Wayback CDX retry for bfuhs.ac.in answered (4,867 captures). `MBBS2025/` holds BFUHS's official 2025 allotment lists. They were fetched and stored with sha256 (`intake129pb.py`):
  - R1 `1stRoundFinalAllotmentNEETUG-2025_Final14.08.2025`
  - R2 `RevisedProvisionalAllotmentList2nd` (26.09.2025; supersedes the 25.09 provisional list)
  - R3 `FinalAllotmentR3AfterWeedingOut03.11.2025` (supersedes `AllotmentR3`)
  - Stray `ProvisionalResultStrayVacancyRound18.11.2025`
- **How a row is built (`pb129.py`):** the seat held is the "Shifted College/Course/Quota/Category" when printed, else the "Allotted ..." one. Closing = the highest NEET AIR per college + course + quota + allotted category (the seat's category, as printed). The default round is R3; the stray list has only 26 groups.
- **Full-row check:** R1 271, R2 197, R3 152, Stray 26, all **0 mismatches**. 20/20 per round.
  - Build reader: pdfplumber cells, header-named. Second reader: poppler `-bbox` words in the ruled cells, columns named by each page's header words.
- **Iteration 117:** the tester's own character-level reader also found 0 mismatches. It caught one HIGH bug that both my readers shared: the course map. "B.D.S" is printed without the final dot, so BDS rows were stored as "B.D.S" and BDS showed nothing.
  - Fixed: "B.D.S" now maps to BDS, and the build asserts that served course codes ∈ {MBBS, BDS}. The tester's BDS test passes (BDS Open R3: 93 rows).
  - PB's main seat types (Open, Backward Classes, Scheduled Caste) now lead the chips.
- **Result:** PB is ON. RJ and UP stay Not published.
- **Full suite after the flip:** all passed (0 failed), 49 skipped. snap126 diff 0.
