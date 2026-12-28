# Phase 131 evidence: NEET "Meri chances"

Released by the P131 flag (`data/rank/neet_state/release_p131.json`). Preview window used while building: `/tmp/wit_p131_preview_on`.

## What was built
- **Backend:** `features/rank/neet_chances.py`, `GET /api/rank/neet/chances?state&course&category`. One list:
  - MCC AIQ rows (All India, Open Seat, Deemed/Paid; tagged AIQ, rank type AIR). Each has its rounds R1 → Special stray and the final round's source.
  - The state's official rows (tagged State, with the state's or the TN group's rank type, the catalog page, city and type).
  - The P130b andaza cells (official wins per cell). Each carries its chip, tier, sites and tap text.
  - The Sources card (each official document, body, date and link; andaza sites listed separately), the Domicile card, and the rule text.
  - Answers carry an ETag. An invalid course returns 400. With the flag OFF it returns 404, and `/meta` has no `ux131`.
- **Frontend:** route `/rank-neet-chances` (`src/jl/rank/chances/ChancesScreen.tsx`, `band.ts`). The entry is the "Meri chances dekho" button in the NEET State quota card, shown only when `meta.ux131` is set. It contains:
  - A searchable state picker (12 + Other) with official / andaza / not found tags, saved in the NEET profile.
  - The rank sheet. It asks for the AIR, plus a KEAM or TN merit rank where the state uses one, offering the official Kerala lookup line. It opens by itself until a rank is typed.
  - The rule line and rule sheet.
  - Safe / Possible / Reach sections with counts.
  - Filters: Govt / Private (rows with no printed type show only under "Sab", with a note) and quota as printed. Sort by closing rank or city; no fee sort.
  - The rounds sheet per college, with official cells plain and "Not published" where missing; andaza cells chipped. It links to the college page.
  - The Sources and Domicile cards.
  - An offline copy ("Offline · last saved <time>").
  - The share card: state, band counts, top 3, and an "AIR 20k–25k" band only.
- **The one band rule** (REQ-13104, root):
  - Official single value: Safe ≤ 0.9 × closing, Possible ≤ 1.1 ×, Reach ≤ 1.3 ×, else not listed.
  - Andaza: Safe < low, Possible ≤ high, Reach ≤ 1.3 × high.
  - One printed value: Possible ≤ 1.1v, Reach ≤ 1.3v, never Safe.
  - The same rule now drives the State quota card's andaza bands.
  - Bands compare only the same rank type: AIR with AIR, KEAM with a typed or official-lookup KEAM rank, and TN merit only with a typed TN rank. TN 7.5 % and MQ rows use their own lists, so they get no band, with a note saying so.

## Checks
- `tests/test_phase131.py` (5) covers: flag OFF = 404 and no `ux131`; every one of the 12 states answers, with every andaza item chipped (Q-13103 = 0 unlabelled); rank types never mixed and no conversion arithmetic (Q-13104); the share card has no exact rank, name or phone (Q-13105); no fee sort.
- The tester's `tests/test_phase131_public.py` (20) passes against the public URL.
- Independent tests:
  - Iteration 122 (all journeys): 1 HIGH, 2 MEDIUM and 4 LOW issues, all fixed.
  - Iteration 123: retest passed, with 1 MEDIUM, 1 LOW and 2 design issues, all fixed.
  - Iteration 124: all pass. The last cosmetic item (card row order) is fixed.
- The band counts on screen equal an independent Python version of the rule (Bihar at AIR 20000: 253 / 94 / 37).
- Speed: state pick → list painted in 320 ms (UP) and 508 ms (MH), inside Must ≤ 600 ms (Q-13101).
- Rows have a fixed height and `getItemLayout`. A fast fling over 424 MH rows showed no blank rows (Q-13102).
- Width 673 px: no white gaps. The texts use `numberOfLines`, so at very large font sizes they are cut short with "…" rather than clipped.
- Outside NEET Rank nothing changed (JRN-13112):
  - The new screen is its own route.
  - The State quota card only adds the button when the flag is on.
  - `snap126` diff 0 (MCC, JEE and MH answers byte-equal).
- Official snapshot diff 0 (tests/test_phase130.py).
