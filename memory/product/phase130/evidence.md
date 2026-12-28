# Phase 130 evidence (part 1: Delhi + one rank-type engine)

## Delhi (REQ-13001, Q-13001)
- `phase112/dl_build.py` (re-checked from stash `p120a-states-paused`, not merged blindly). It reads the MCC 2025 rows for DU / IP University / CW DU / CW IP quotas.
- **SHA-256:** all 5 MCC round PDFs (R1, R2, R3, Stray, Special stray) were fetched again from the official URLs recorded in mcc_2025.json, and the hashes are equal (`/tmp/sq/dl/sha_check.txt`, `full_row_check.sha256_vs_official_url`).
- **Full-row check:** a second, header-driven reader (poppler layout text) reads the last allotment group of every row in every round layout.
  - The rows are R1 single-group, R2 two-group and R3 three-group; R3 has no S.No.
  - The quota column is wrapped ("Delhi / University / Quota") and is read by its x position.
  - PwD is printed on the wrap line.
  - **Result: 130 served rows, 0 mismatches, 0 printed groups not served.** 20/20 spot check.
- Served from `DL_p130.json.gz`, only while the P130 flag is ON. Label: "MCC · Delhi quota (DU / GGSIPU) · AIR". Rounds run R1 → Special stray; the final is marked.

## One engine (REQ-13002..13014, Q-13002, Q-13006)
- `features/rank/neet_state_engine.py` defines the rank types:
  - AIR: MH, BR, WB, MP, PB, DL, RJ, UP, GJ, KA
  - KEAM: KL
  - TN_MERIT: TN (GQ). TN 7.5 % and MQ are STATE_MERIT (own lists).
- Fit bands are computed only between same-type ranks:
  - a typed TN merit rank is compared only with GQ;
  - the KEAM rank is either typed or the exact official Kerala lookup;
  - no code path converts.
- TN asks "Apna Tamil Nadu merit rank daalo". Kerala asks "Apna Kerala merit rank daalo".
- Profile category → each state's own names comes from a reviewed table. With no equivalent, all categories are shown with no default pick (e.g. OBC in BR/KL/TN, where several state categories exist).
- `/meta` lists 12 states with flag, rank type, rounds (final marked), quotas, courses, category map and source kind.
- ETag + 304 on meta / views / marks.
- The largest view, MH MBBS, is 24.9 KB gz (limit 60 KB).
- The old client's calls keep every key and value (contract + snapshot tests).

## Part 2: names-only medical college catalog (REQ-13015..13019, Q-13003 / Q-13004 / Q-13007)
- Built by `phase130/catalog130.py`, output `data/rank/neet_state/catalog_p130.json`. Served from `features/rank/neet_catalog.py` behind its own flag (`release_p130c.json`).
- The catalog covers 439 served state-row colleges (MH 97, BR 30, KL 43, WB 39, TN 95, MP 47, PB 24, DL 8, RJ 13 … all codes in the 9 served files). **Every one of them has a page. Silent unmatched: 0.**
- How each college was joined:
  - 13 use the state file's own link (set in its phase).
  - 6 use the exact name table, matched to an existing medical college page in the same state with the same normalised name. Example: GMC MUMBAI → government-medical-college-mumbai.
  - 6 use a reviewed fuzzy match.
  - 414 have their own names-only page, `sq-<state>-<code>`.
- Fuzzy review: the catalog proposed 16 candidates, below the 50 in Q-13004's sample size, so **all of them** were reviewed by hand (`catalog_review130.json`).
  - Accepted (6): Chengalpattu, Omandurar, Kilpauk, Madras MC, Thanjavur, CMC Ludhiana.
  - Rejected (10): every dental-vs-medical pair (GDC Mumbai, Nair DC, KTD Kottayam, CSI DC Madurai, Christian DC, MAIDS), Coimbatore MC vs PSG, Velammal vs Madurai MC, and the D Y Patil college vs its university page.
  - Wrong merges after review: 0.
- No two state names ever share one page. The build asserts this; the review table's `join_ok` is empty.
- City comes from the MCC name where an exact MCC match exists, or where the state name prints ", City". Govt/private appears only where the printed name or quota says so.
- No logo and no photo (P108 rule).
- Each served row in the state view links to its page through the added `pages` map: the existing page, or `/colleges/med/sq-…`.
- A names-only page shows the official name as printed, the state, city and type as printed, the MCC name where it differs, and the state rows by round, quota and category, with each round's own source line.
- Existing pages are unchanged:
  - `snap126` diff 0 (MCC, JEE, KEM).
  - `/api/colleges/<id>` is byte-equal with the flag ON and OFF for IIT Bombay, NIT Agartala, Madras, KEM and MAIDS (iteration 120).
  - A reviewed join only **adds** that state's block to the existing medical page (Madras now shows its TN rows with quota and round; iteration 121).
