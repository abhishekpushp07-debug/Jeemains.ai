# Phase 126 evidence: R2 Bihar (every round) + Kerala (Phases 1–3) (28 Dec 2026)

## Bihar (BCECEB UGMAC-2025)
- **Rows by round:** {'R1': 200, 'R2': 201, 'R3': 181, 'STRAY': 50}. 29 colleges.
  - R1 (P111, from the allotment) is unchanged row-for-row (test against commit 39116e80).
  - The other rounds come from the official tables, with NEET opening/closing AIR exactly as printed: R2 = Round 1 + 2 combined (SOCRANK), R3 = revised Round 3 (TOCRANK), STRAY = stray vacancy round (SVR OCRANK).
  - MBBS + BDS only.
- **SHA-256:** each file's hash equals its P125 stored original.

## Kerala (CEE KEAM 2025)
- **Rows by phase:** {'P1': 625, 'P2': 644, 'P3': 647}. These are the final Last Rank Tables; the provisional ones are recorded in the register and never served. 60 colleges, Government + Self-financing.
- **Rank label:** "KEAM rank (state)", never AIR.
- **Categories:** shown as printed (SM + community codes + SC/ST/EW). The packed "Other Categories" column is not used.
- **Exact AIR→KEAM lookup:** 46,358 printed rows of CEE's Kerala State Medical Rank List 2025.
  - Each row stores only (NEET rank, State rank) as integers. No application numbers or names; the list does not print a category column.
  - `GET /api/rank/neet/state/lookup?state=KL&air=N` takes the printed row at or below N, shown as "Official KEAM list: AIR a → KEAM rank k".
  - A typed KEAM rank always wins and is remembered on the phone (`neet.state.rank.v1.KL`).

## Checks
- **20/20 per round, two readers:**
  - At build time: BR with pdfplumber; KL with pdfplumber text.
  - Against the served API rows with `pdftotext -layout` (`spotcheck126.py`): {"BR R2": "20/20", "BR R3": "20/20", "BR STRAY": "20/20", "KL P1": "20/20", "KL P2": "20/20", "KL P3": "20/20"}.
- **API is backward compatible:** no round parameter returns all rows as before.
  - New fields `final_round` / `legend` / `lookup` appear only for states that have them. MH answers byte-for-byte as before.
  - Q-12606 snapshot diff for MH, MCC and JEE is **0** (`snap126.py`).
- **App:**
  - A round switch lists only the published rounds, with the latest selected.
  - Kerala gets a KEAM rank box: the official lookup line or "Apna KEAM rank daalo", plus an input.
  - The legend shows as printed. Fit checks never compare AIR with a state rank.
- **Picker: 12 states + Other.**
  - **ON:** MH, BR, KL (new, after 20/20).
  - **OFF with official link + reason:** GJ (files blocked from our server) and WB (files fetched; parse + 20/20 still to do).
- **College ids:** KL 4 matched to our college pages; BR 0 (our DB has only 2 Bihar medical colleges, both abbreviated). The rest show under their official names (`college_match.json`).
- **Aggregator hints:** an internal >15 % flag only (`hint_flags.json`: {"BR": 0, "KL": 6}). Never served.
- **AI spend:** $0.

## Release (root's rule: nothing student-visible until tested)
- All P126 data shipped first behind `data/rank/neet_state/release_p126.json` (`on: false`) in commit 76e22385, as new files: `BR_p126.json.gz`, `KL.json.gz`, `KL_lookup.json.gz`, `index_p126.json`. With the flag off, the served picker and Bihar were exactly as before (test).
- **Independent tests:**
  - iteration 107: everything passed. Fixed afterwards: lookup for an AIR better than every printed row is now not_published; the round chip is kept across seat-type changes; the labels were tidied.
  - iteration 108: one medium bug: switching state could keep another state's round. Fixed with a keyed `StateRows` plus a round guard.
  - iteration 109: retest pass.
  - Also: the selected round chip now scrolls into view.
- **The flip:** one commit sets `release_p126.json` to on and updates the six superseded assertions in older phase tests (9 → 12 states; Bihar 21/26 → 24/29 colleges; KL ON).
- **Checks after the flip:** the served API vs the PDFs is 20/20 for all 6 rounds, and the MH/MCC/JEE snapshot diff is 0.
- Full suite after the flip: 1960 passed, 49 skipped, 0 failed. tsc 0.
