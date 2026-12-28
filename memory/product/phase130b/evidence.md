# Phase 130b evidence: never blank (official first, andaza second) + Rajasthan ON

Built 28 Dec 2026. Everything is behind the P130 release flag (`data/rank/neet_state/release_p130.json`, absent = OFF; preview test window = `/tmp/wit_p130_preview_on`, never honoured in production).

## Owner's CSV import (REQ-13051, REQ-13059, Q-13052)
- Script: `phase130b/andaza130b.py`. Output: `data/rank/neet_state/andaza_p130b.json.gz` (a separate source kind, `andaza`).
- Section 7 is a wide CSV with wrapped lines. It is parsed two ways:
  - Reader A: the owner's .txt. Lines are re-joined (a hyphen, comma or 80+ char line = a mid-token wrap; a short line = a wrapped space).
  - Reader B: the owner's PDF (`pdftotext -raw`), joined with no spaces, compared space-blind.
- Result:
  - 193 rows, each with 24 fields in both readers.
  - Raw cell diff: 0.
  - **740 imported cells. Differing cells after the rules: 0.**
- The doc's rules are applied exactly:
  - Low-end factors: x0.88, x0.85, x0.6.
  - High-end factors: x1.35 for UR/OBC/EWS and x1.10 for SC/ST.
  - Other factors: x2.0, x1.4, x1.2, x1.15.
  - Derived numbers are rounded to 100.
  - The OBC column takes the state's own label: BR BC, TN BC, WB OBC-B, GJ SE, PB Backward Area.
  - The EWS column takes cat3 (TN MBC, BR EBC).
  - TN STATE rows keep the state rank. They also carry the doc's AIR conversion (x11 / x14.5, rounded to 100), labelled "Andaza AIR (state rank se convert kiya gaya)".
  - 431 cells had a rule applied.
  - Tiers: T3 661, T1 56, T1+T5 21, T5 2.
- Section 5 rejects are never imported. A cell-by-cell check runs against:
  - Amritsar 32,397
  - Patiala R3 393
  - Parbhani 42,320
  - Sartha KA 79,056
  - Sartha GJ 1,79,936
  - v4edu SMS 2,989
  - Section 7 has no v4edu AIQ-2026, Vedantu or collegedunia-WB-SC rows.
  - Rejected cells: 0.
- No 2024 or 2026 table is used. Section 7 is the doc's 2025 table, and the src keys map to section 2 (38 keys, 0 unknown).

## Official always wins, never in the same cell (REQ-13052, REQ-13066)
- Doc names are joined to official college codes only through the reviewed table `data/rank/neet_state/andaza_match_p130b.json`. It was built by hand against every official name of each state and is never automatic. `null` means the official file has no such college.
- An andaza cell is shown only if the official file has **no** value for that college + course + category over the doc's round span (R1-final, R1-R3, final …).
- A doc category with no state equivalent in an official state is never guessed (dropped).

| state | doc cells | shown as andaza | why |
|---|---|---|---|
| UP | 226 | 226 | no official file |
| GJ | 34 | 34 | no official file |
| KA | 27 | 27 | no official file |
| RJ | 27 | 26 | official lists are only stray / R5 / special stray; 1 cell (Tonk) has an official stray value |
| TN | 170 | 9 | GQ R3 cells the official file lacks |
| MH | 14 | 3 | the doc's state-wide "ANY GOVT (last seat)" lines |
| PB | 27 | 2 | Backward Area cells the official file lacks |
| WB | 68 | 1 | ESIC Joka OBC-B R1 |
| MP / BR / KL | 70 / 56 / 21 | 0 | official covers every cell |

- Official snapshot diff = **0** (`tests/test_phase130.py::test_official_snapshot_diff_zero`). Every official MH/BR/KL/WB/TN/MP/PB answer keeps every key and value; P130 only adds keys. Kerala's lookup line now reads "Official Kerala list" (REQ-13006), with the same numbers.

## Labels (REQ-13054..13058, Q-13051)
- Every andaza cell carries:
  - `chip` "Andaza · official nahi"
  - `tier`, `conf` and the site names
  - `tap` "Yeh official PDF se nahi hai. Owner ki research (<sites>) se range hai. Official file milte hi badal denge."
- The UI (`StateAndaza.tsx`) shows these cells with a dashed outline and no official source line.
- Bands come from low/high (Safe below low, Possible within, Reach above high), each labelled "andaza":
  - an AIR range is compared only with the AIR;
  - a TN state-rank range only with a typed TN merit rank;
  - the doc's converted AIR only with the AIR, labelled "andaza (converted AIR)".
- API scan over the 12 states × MBBS/BDS: every andaza value is labelled, so unlabelled = **0**.

## No state blank (REQ-13060, Q-13053)
- Meta `source_kind`: official for MH/TN/RJ/BR/PB/DL/MP/KL/WB, andaza for UP/GJ/KA.
- A state with neither would answer "Abhi data nahi mila" + the official link. No such state exists today.

## Marks → AIR (REQ-13011, REQ-13061)
- `phase130/marks130.py` builds the official points from the KEAM 2025 Kerala State Medical Rank List (SHA-256 = register). That list prints NEET score + NEET rank on every row.
- 46,358 printed pairs give 611 marks points, each with its best and worst printed AIR.
- Two independent readers agree (0 mismatches). There are 0 order conflicts and no curve.
- The doc's section 3 ranges appear only for marks with no official point (680, 670, 660, 650 …), marked andaza.
- Label: "NEET 2025 marks → AIR (2025 paper only)".

## Rajasthan (REQ-13062, REQ-13063, Q-13055)
- Provenance: the board site's own home page (Wayback 2025-08-14) says "Office of the Chairman, NEET UG Medical & Dental Admission/Counseling Board-2025 SMS Medical College, JLN Marg Jaipur".
  - It is stored through the P125 intake (`phase130b/intake130b.py`).
  - The old P129 "rejected" rows were moved to `register.superseded`.
- Files on the archive: stray vacancy round (17.11.2025), round 5 BDS only (16.12.2025), special stray vacancy round (26.12.2025). Each is SHA-256 checked and stored. The domain is now parked, so only Wayback was used.
- `phase130b/rj130.py` runs two readers over every printed row:
  - Reader 1 is header-driven (column x positions).
  - Reader 2 is right-anchored tokens.
  - Result: **260 printed rows, 0 mismatches, 0 unparsed.** 20/20 supplementary spot check.
- Served: 93 cells (college + course + seat type + allotted category + round, highest AIR allotted). No names, Reg.IDs or roll numbers.
- Label: "NEET UG Medical & Dental Admission/Counseling Board, Rajasthan (rajugneet2025.in, archived)". The R1–R3 gaps show the doc's andaza ranges.

## Owner uploads (REQ-13064)
- GJ / KA / UP / TN-GQ-R1 official files go through `phase125/ingest_upload.py` (2025 cycle, official title, SHA-256), then a state parser + full-row check.
- The official file then becomes the state's official source. The engine's rule "official wins per cell" removes the andaza cells it covers automatically, with no code change.
