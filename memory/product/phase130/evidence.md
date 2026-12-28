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

## Still to do in P130 (part 2)
- Names-only medical college catalog for the served state-row colleges (REQ-13015..13019).
