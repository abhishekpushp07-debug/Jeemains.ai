# Phase 113 · L7 Match launch quality: evidence (26 Dec)

## Part 1: state retry (P111 addendum)
- Searched web.archive.org (CDX) captures of the official domains for the 8 OFF states, plus the web search tool. Only **Bihar** had an
  official 2025 file: BCECE Board `https://bceceboard.bihar.gov.in/pdf_Result/UGMAC25_FALT.pdf` (first-round UGMAC-2025 allotment,
  printed 24-08-2025), Wayback capture `20250828194250`, SHA-256 `3a71343865e74a7a…`, stored privately in Object Storage
  (`witcards/state-quota/2025/BR/…`), with the label "Official (archived capture 2025-08-28)".
- Bihar parse (`phase111/br_build.py`): 3,028 rows, 2,888 allotted, 140 not allotted, 0 bad rows, 0 duplicate ids, 26 institutes,
  200 cells. Rank label as printed: **"NEET AIR"**. **20/20 spot-check** with a second reader (pdfplumber word positions; the
  parse used poppler). BR flag is now **ON**. No names or roll numbers are stored.
- Still OFF, with a reason each: UP, KA, RJ (no reachable official file, no 2025 capture), TN (only 2026 files, no 2025 capture),
  PB, DL, MP (no official 2025 allotment file, no capture). UP's 2025 Wayback entries are 2024-cycle files.
- MCC matching (`phase111/mcc_match.py`): accepted only when exactly one MCC 2025 institute in the same state matches (both
  medical or both dental, every distinctive word in the MCC name, at most one town only in the address). MH: 25 of 94 matched to
  MCC, BR: 10 of 26. Pages: only colleges that also exist in our list get rows (MH 3, BR 0), because MCC maps just 77 institutes to
  our ids. **"GMC MUMBAI" maps to MCC's "Government Medical College, Mumbai" (a separate MCC institute), not Grant.**
- Tests: `tests/test_phase111.py` 4/4.

## Part 2: Phase 113
| Item | Result |
|---|---|
| W12 audit ($13 bucket, Run.guard) | **$12.50 spent.** Flash and Pro batch-48 calibrations rejected (they missed most faults). Pro at W10's setting audited **1,752 of 2,426** unaudited sets: 427 fail. Every level 1–30 set now has a verdict. Overall JEE coverage is **84.2 %**; **674 sets (L31+) still have no verdict**: the money ran out (Pro ≈ $0.0071/set). Verdicts are in /tmp and Object Storage, not in the DB (`audit_w12.json`). |
| Content fixes | W10 rewrite queue (47 + 12 tiles; 43 at W10): **6 rewritten and re-audited, 53 dropped** (failed the quote check or the recheck). W12 verdicts: 41 tiles dropped, 422 q4 tiles became conflict pairs. **153 sets quarantined** in total (22 anchor faults, 131 left with < 2 sound facts); 4,118 JEE sets stay live. Nothing deleted: quarantine = status "quarantined", with a before-image snapshot in Object Storage. Smallest chapter now has ≥ 9 sets, so **no chapter turned "Coming soon"**. |
| 3 malformed fact ids | Renamed `.fN-w10` → `.fNw10` (3 published + 2 retired sets); the rewrite suffix no longer has a hyphen. Test: 0 malformed ids. |
| Badges | `p113_badges.mjs`: every badge on Home (Match bubble) and Match setup (tabs, chapter rows, history), 320/360/412 px, light and dark, checked against every glyph box of its own layer: **64 checks, 0 overlaps**. |
| Low-end board | Smooth Mode level 2 (the low-end tier): tiles drop shadow, specular cap, glints and inner light; splashes drop their droplets. Slide, merge and fill stay Reanimated (UI thread). |
| Feel | Haptics (Light on a match, Soft on a mismatch), native only, **on** by default, Match setting "Haptics". Sounds are **off** by default, Match setting "Sounds"; local files correct/wrong/win = **27 KB** total; they never play in silent mode. |
| First-time guide | 3 cards (How to match, Levels, Duels), shown once, Skip on cards 1–2 and on the scrim. It replaces the in-round tips for new players. |
| Results open (4× CPU, production web export, real server round) | **169 / 172 ms** round end → results first frame (was 378–454 ms). The screen opens from the phone's own replay ("Checking with the server…"); the server's answer replaces it. Next and Replay wait for that answer. |
| Server checks | The replay was already server-side. Added: a range check (score ≥ 0, stars 0–3, completed sets in the deck, no negative time, lives in range) → 422 `out_of_range`, no booking. An identical duplicate submit returns the first answer (`duplicate: true`), books nothing twice, gives no error. A different log for a finished session is still 409. |
| Rules | Goldens **86/86** (`test_match_v2_rounds`), JS suite ALL PASS, no rule change. |
| Tests | `tests/test_phase113.py` 4/4. |

## Independent test (iterations 97–99)
All backend checks pass (state meta, BR data, ETag/304, duplicate finish). Fixed after the test: the guide was under the Play dock; Bihar defaulted to MH's "OPEN" seat type; there was a stale-answer race when switching states. Retest passed. The testing agent also fixed `/api/rf/daily` (500 → 200).
