# Phase 132 evidence: rank track close

Base: `d52ac6bc` (P132 part 1, parked) + owner LLM task `94c2df6f` (not touched here: no change to `features/llm/*` or any routed call site).

| REQ | Result |
|---|---|
| REQ-13201 | `rankcheck132.py` -> `rankcheck.json`: 9 ON states, 63 files, every served official cell full-row against its PDF (header-driven): 0 mismatches; 6 states rebuilt byte-identical from source. |
| REQ-13202 | Same script, 8 andaza states: every cell re-derived from the owner's section-7 CSV rules: 0 differing. |
| REQ-13202 (lists) | `consistency.json`: closing < opening: 0. Later round stricter than earlier: 396, each matches the printed file (kept as printed; normal for seat churn). |
| REQ-13203 | 9 seat-matrix comparisons listed in `consistency.json` (C_seat_matrix) for review; nothing changed. |
| REQ-13204 | 77 official values > 15 % away from the owner's andaza for the same cell (D_official_vs_andaza), internal list only; official stays served. |
| REQ-13205 | `snap126 check`: diffs 0 (MCC, JEE, non-rank answers byte-equal). Speed Score same-hour A/B (p106_score, 2 runs each, alternated): A prev 60 / 66 / 63, B now 62 / 63. Last paired run A3 63 vs B3 63: no drop. |
| REQ-13206 | State files ship as git-tracked repo files (30/30 in `data/rank/neet_state/` tracked; release manifest `release_manifest_p132.json`). The content bundle in `data/bundle/` already equals the DB, so it was left as committed: a plain `export_bundle` re-run strips the `release`/`sync_mark` markers the production sync needs, so that output was discarded (`git checkout`). integrity118: every collection in place; bundlecheck118: ALL EQUAL. Production-mode dev-gate tests green (in full suite). |
| REQ-13207 | Backup `research-cache/backups/rank_p132/20261228T085447Z.tar.gz` (read back + verified); ledger entry in `budget_ledger.md`; `rollback.md` names `b4452a85` and the three release flag files. |
| REQ-13208..11 | `release_notes.md`, `owner_howto_upload.md`, `gap_list.md`, `prod_checklist.md` (Hinglish). |

## iteration_137 polish (in d52ac6bc), retested in iteration_125
- City sort: rows with no city (null or "") sort last inside every band; 268/268 MH rows checked in order.
- Fling: FlatList `initialNumToRender=24`, `windowSize=21`. Wheel-burst flings 0/50 blank. Instant programmatic jumps of several thousand px can show a ~2-row strip at the top that fills within 620 ms; no fully blank viewport in 150 samples.
- Noted, not changed: a few rows print a state name in the city column (shown as printed).

## Q
- Q-13201: 0. Q-13202: 0. Q-13203: ALL EQUAL. Q-13204: 0 diffs; A/B 63 vs 63. Q-13205: full suite 2154 passed, 49 skipped, 0 failed (23m39s).

AI budget: $0.
