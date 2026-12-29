# Budget ledger: launch track (P107–P136)

Owner, 26 Dec 2026: **"AI budget capped at $100 in total."** That is a hard cap. It is enforced in code (`features/witcards/engine/core.py`, `Run.guard`):
- **Bucket cap:** each `launch-*` bucket stops at its own cap. The estimate is reserved in `wc_spend` *before* the call, so two jobs running at once can never both pass the cap.
- **Parent cap:** all `launch-*` spend together stops at **$100**. It counts only from 26 Dec; the $452.80 spent before belongs to the earlier programme, which has its own $500 cap.
- **Reserve:** `launch-reserve` can spend only what root has approved. Each approval is a row `{kind: "approval", bucket: "launch-reserve", usd: X}` in `wc_spend`, made by root per use.
- **Disk:** no paid call runs while /app is low on disk (the existing `_disk_wait`).
- **Proof:** `tests/test_phase110.py::test_launch_bucket_and_parent_caps_stop_a_job`.

Rule for every new AI job in P111–P136: create a `core.Run(chapter, cap, bucket="launch-…")` and call `run.guard(kind, est)` before each model call. Then record it with the existing ledger write (`wc_spend`, which carries kind, model, tokens and usd). A job that doesn't use the guard must not run.

## Buckets (from launch_plan.md)

| Bucket | Cap | Phase | Spent | Left |
|---|---|---|---|---|
| launch-match-w12 (Match W12 audit + 43 rewrites) | $13 | P113 | $12.50 | $0.50 |
| launch-rf-jee (RF JEE pending review) | $30 | P114 | $0.00 | $30.00 |
| launch-rf-neet (RF NEET unverified + NEET Wit Cards gaps) | $30 | P115 | $0.00 | $30.00 |
| launch-bitsat (BITSAT pending) | $10 | P124 | $0.00 | $10.00 |
| launch-copy (Stories/Formula + college copy checks) | $7 | P124/P125 | $0.00 | $7.00 |
| launch-reserve (root approves each use) | $10 | any | $0.00 | $10.00 (approved $0) |
| **Total** | **$100** | | **$0.00** | **$100.00** |

Spent in P107–P112: **$0** (the quality gate and the state-quota parsing are mechanical, with no AI).

| Date | Bucket | Approved by root | Used | Note |
|---|---|---|---|---|
| 2026-12-26 | launch-reserve | up to $6 (P111+P112, messy tables) | **$0.00** | Maharashtra parsed in code; no LLM call. The approval lapses unused |

## Exact estimate per bucket (items × tokens × price)
`cd /app/backend && python3 -m content_build.budget` rebuilds this block from today's database. Token sizes are measured from the stored items (characters ÷ 4) plus each job's fixed prompt share at the stated batch size. Prices come from `core.PRICE`.

<!-- estimate -->
| Bucket | Job | Items | Tokens in / out per item | Est. gemini-3-flash-preview | Est. claude-sonnet-5-5 | Bucket cap |
|---|---|---|---|---|---|---|
| launch-rf-jee | RF JEE pending review (batch 10) | 9,234 | 141 / 70 | $2.59 | $13.60 | $30 |
| launch-rf-neet | RF NEET unverified review (batch 10) | 3,207 | 173 / 70 | $0.95 | $5.03 | $30 |
| launch-bitsat | BITSAT pending review (batch 10) | 3,094 | 136 / 70 | $0.86 | $4.51 | $10 |
| launch-match-w12 | Match W12 audit (published sets) (batch 5) | 4,271 | 657 / 90 | $2.56 | $14.18 | $13 |
| launch-match-w12 | Match W12 rewrites (batch 1) | 43 | 2500 / 900 | $0.17 | $0.90 | $13 |
| launch-copy | Stories/Formula slide copy check (batch 10) | 1,506 | 260 / 40 | $0.38 | $2.08 | $7 |
| launch-copy | College story copy check (batch 10) | 1,438 | 420 / 40 | $0.47 | $2.67 | $7 |

| Bucket | Total est. (flash) | Total est. (sonnet) | Cap | Fits? |
|---|---|---|---|---|
| launch-match-w12 | $2.73 | $15.08 | $13 | yes (flash) / NO (sonnet) |
| launch-rf-jee | $2.59 | $13.60 | $30 | yes (flash) / yes (sonnet) |
| launch-rf-neet | $0.95 | $5.03 | $30 | yes (flash) / yes (sonnet) |
| launch-bitsat | $0.86 | $4.51 | $10 | yes (flash) / yes (sonnet) |
| launch-copy | $0.85 | $4.75 | $7 | yes (flash) / yes (sonnet) |
| launch-reserve | $0.00 | $0.00 | $10 | yes (flash) / yes (sonnet) |
<!-- /estimate -->

## Phase 111 retry + 112 + 113 (26 Dec)
- P111/P112 + the state retry: **$0.00** (all parsing in code; the $6 reserve allowance was not used).
- P113 W12 (bucket launch-match-w12, $13, Run.guard on): **$12.50 spent** (wc_spend rows, bucket launch-match-w12).
  Flash calibration on the 150 W10 pilot sets $0.15 (caught 8 of 49 Pro fails, rejected); Pro batch-48 failing-only calibration
  on 96 sets $0.41 (caught 2 of 31, rejected); Pro audit of 1,752 sets at W10's setting ~$11.85; rewrites + recheck $0.10.
  The estimate above ($2.73 flash) was not usable: Flash does not find the faults. Pro costs ~$0.0071/set, so $13 covered 1,752 of
  the 2,426 unaudited sets; 674 (all at level 31+) still have no verdict.

## Reserve, root 26 Dec (after P113)
- The $6 approved for states was unused and is released. **$4.80 approved** from launch-reserve (approval row in wc_spend) for the last 674 Match sets (L31+).
- Spent **$4.32** (Pro, W10 setting): all 674 now have a verdict, so the JEE Match audit is at **100 %**. /tmp/w12 was wiped mid-run; the 1,752 earlier verdicts came back from the Object Storage backup.
- **Reserve left: $10 − $4.32 = $5.68** (root's plan said $5.20, i.e. the whole $4.80; $0.48 came back unused).
- Deferred (root): the web start-up JS route split is now **P122** ("lighter screens"), about 110 KB br.

## P114 / P115 (27 Dec)
- **launch-rf-jee ($30): $16.57 spent.** Flash calibration $0.14, Flash screen of 9,103 text items, a vision pass on 116 picture items, and a Pro probe of 120 passes ($0.6).
- **launch-rf-neet ($30): $21.80 spent.** Calibration (text + picture), a text screen of 3,207 items, and a vision pass on 2,310 picture items. About $5 of the first picture pass was text-only by mistake (the projection dropped `picture`); it was re-run with the images and the text-only picture verdicts were discarded.
- Reserve: $5.68 left (see above).

## Earmark, root 27 Dec (after P114/P115)
- **Earmarked for P124 (post-launch): $21.63** = unspent launch-rf-jee $13.43 ($30 − $16.57) + unspent launch-rf-neet $8.20 ($30 − $21.80). Purpose: RF questions for the 42 NEET Physics/Chemistry chapters under 20, built only from verified NEET Wit Cards. **$0 spent now.**
- `/api/rf/daily` fix committed: 5a5fcb20c2c2f69f756636fe558b9dc356c786bd.

## P116 + P117 (27 Dec): $0 spent (no AI calls). Reserve unchanged at $5.68; P124 earmark $21.63 unchanged.

## P130 + P130b + P131 + P132 (28 Dec): $0 spent (no AI calls). Reserve unchanged at $5.68; P124 earmark $21.63 unchanged.
- Release ledger, rank track close (P132): state data release manifest `backend/data/rank/neet_state/release_manifest_p132.json`; backup `research-cache/backups/rank_p132/20261228T085447Z.tar.gz` (sha256 12a5b950c9c4…, read back + verified); rollback note `phase132/rollback.md`.

## P124 content perfection (28-29 Dec): $19.61 spent, all through provider.complete (Emergent fallback, tokens booked)
- neet-rf-gap (launch-neet-rf-gap, cap $21.63 carved from the rf-jee/rf-neet leftovers): $13.39. bitsat (launch-bitsat $10): $5.05. stories-copy (launch-copy $7): $1.17.
- Reserve unchanged at $5.68 (spent $4.3243 of $10). Launch parent cap $100 unchanged.
