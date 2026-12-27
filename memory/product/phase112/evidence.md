# Phase 112 · L6 Bihar, Punjab, Delhi, MP + the state UI — evidence (26 Dec 2026)

## Data: all 4 states OFF with reasons (wrong data is worse than none)
| State | Body | Status | Why |
|---|---|---|---|
| Bihar | BCECE Board | OFF | The site reaches us, but its 2025 UGMAC allotment PDF wasn't found as a verifiable official file in this phase |
| Punjab | BFUHS | OFF | Same: the BFUHS 2025 MBBS/BDS round results weren't found as a verifiable official file (searches only turned up aggregator copies, which don't count) |
| Delhi | MCC (DU) / GGSIPU | OFF | Delhi's 85 % quota runs through MCC (DU colleges) and GGSIPU (IP colleges). The separate official 2025 state-quota files weren't verified |
| Madhya Pradesh | DME MP | OFF | `dme.mponline.gov.in` reaches us, but the 2025 allotment files weren't verified |

Each one shows "Not published" with its reason and official link. The same pipeline as Maharashtra (parse → 20/20 → flag ON) is ready for them.

## UI (REQ-11201..11209)
- **State picker** (`src/jl/rank/StateQuota.tsx`): NEET Rank gets a chip row with 9 states + Other, remembered in the student's NEET profile (`rank.neet.v1.state`). Chips are 36 pt (row rule) with a 44 pt touch area; selecting one changes only the border and text colour.
- **Results:** a "State quota 85 %" card sits beside the MCC results. For an ON state it shows:
  - the label `State quota 85 % · State CET Cell · 2025` and seat-type chips;
  - the student's AIR and every college whose closing AIR reached it, each with its official name, course · quota · seat type · round and **"Closing AIR"** (the source's own label, never converted);
  - the rule, the domicile text and the source link.

  An OFF state or Other shows "Not published" + "Official site kholo". Network failure shows a Retry.
- **College pages:** a medical college page shows the "State quota 85 % · …" card with its main seat types (MBBS · OPEN / OBC / SEBC / SC / ST / EWS / OPEN (W)), only for colleges proven to match (e.g. Seth GS MC & KEM: OPEN 971).
- **Compare:** for medical, a "State quota" row (`MH · OPEN 971 (AIR, R1)`) or "—".
- **Lazy loading (REQ-11206):** loaded per state, filtered by course + seat type on the server: **3.0 KB gz per view** (≤ 60 KB). Nothing loads until a state is picked.
- **Speed (REQ-11206):** opening a state view at **4× CPU took 357 ms (light) / 305 ms (dark)** from tap to label (≤ 600 ms).
- JEE and the MCC views are unchanged (the card is added below them).
- Shots (412 wide, light/dark): `shots/rank_state_mh_*.png`, `shots/rank_state_up_*.png`, `shots/college_state_*.png`.

## Speed Score (p106_score.mjs, median of 3, 4× CPU / Fast 4G, same hour)
| Build | Score | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 |
|---|---|---|---|---|---|---|---|---|---|
| P110 build (web_h4) | 71 | 3579 | 1405 | 48 | 1069 | 54.3 | 216 | 17.5 | 88 |
| **P111 + P112** | **74** | 3586 | 1419 | 48 | 1010 | 56.3 | 202 | 16.4 | 88 |
| points | | 68 | 83 | 100 | 59 | 88 | 73 | 22 | 100 |

No drop: S4 (route open) is not worse (1,069 → 1,010 ms). The host was faster this hour than at P110 (71 vs 65 for the same build).

## Independent tests
- **iteration_95:** backend 19/19.
- **iteration_95, 2 HIGH UI bugs, both fixed and passed in iteration_96:**
  - The seat-type chips hid OPEN (the regex `/EM/` matched "OPEN"). They now list the main types first (OPEN, OBC, SEBC, SC, ST, EWS, VJA, NTB/C/D, … (W)), with a "More seat types" chip for the rest.
  - Compare's State quota row stayed "—": the column update ignored changed rows.
- **Smaller fixes:**
  - "Sab N dikhao" now appears after 40 rows.
  - The MCC card copy now points to the State quota section.
  - The college-page rank had looked like "1": the number was clipped beside a 2-line label. It is now `flexShrink: 0` and checked: OPEN (W) = 1,361.
- **Suites:** 402 passed. The 2 order flakes (`rf_bank…byte_identical`, `phase34a…reimport`) pass alone. Goldens pass (phase91/98).
