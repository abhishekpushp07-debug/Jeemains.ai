# Phase 124 evidence: content perfection

Budget buckets (ledger guard on each, `features/witcards/engine/core.py` LAUNCH_BUCKETS, parent $100 unchanged):
- `neet-rf-gap` = `launch-neet-rf-gap` **$21.63**: carved from the unspent leftovers (launch-rf-jee cap 30 → 16.57, launch-rf-neet 30 → 21.80, both closed at their spend).
- `bitsat` = `launch-bitsat` $10, `stories-copy` = `launch-copy` $7. Reserve: $5.68 left, untouched ($4.3243 spent, $4.80 approved, as before).
- Every call goes through `Run.ai` → `features.llm.provider.complete(..., with_usage=True)`. There is no Anthropic key, so the Emergent fallback runs, and the ledger books its real tokens (example row: tin 3,502 / tout 3,732, $0.012947).

## Bucket 1: neet-rf-gap (release `p124-neet-rf-gap`)
- **Targets:** 45 NEET Physics/Chemistry chapters under 20 live NEET RF of their own (27 Physics, 18 Chemistry). The requirement's 42 was the P115 count; 3 more fell under since. Lowest count first (`work/targets.json`).
- **Source:** only that chapter's verified NEET Wit Cards. Linked to the chapter, NEET in exams, not hidden, not an alias copy, validator-clean. One question per card. Each question stores `source_card_id` + `source_quote`.
- **$0 checks:**
  - 1,810 candidates, 1,642 clean.
  - 165 failed with "source": the quote was not found in its card, or no card id was given.
  - 3 failed the option shape check.
  - Also checked: duplicate stems, LaTeX in plain text, all/none of the above.
- **Calibration (REQ-12402, before any question was checked):**
  - Run 1 (`cal_flash`): 44/50 = 88 %, with only 4/10 "two right" caught → not accepted.
  - The checker then made a two-step pass over EVERY option. The "two right" seed was made real: the key repeated in another form (2.5 vs 2.50, a paraphrase).
  - `cal2_flash`: **50/50**, two right **10/10**, 1/50 good flagged.
  - `cal3_flash` (fresh sample): **50/50**, two right **10/10**, 0/50 good flagged.
- **Checks:**
  - Flash, with the source card: 1,642 verdicts, 1,635 pass.
  - Pro probe of 120 Flash passes: 2 flagged. So every question to be served got a second Pro pass (1,172 checked, 18 flagged).
  - Served = Flash AND Pro pass.
- **Result:**
  - **1,020 served**, stopping at 30 verified per chapter. **194 quarantined:** unserved, with `wc.removed` reason "p124 quarantine: …"; never deleted.
  - **45/45 chapters now have ≥ 30 verified live NEET RF of their own** (Q-12401 Must ≥ 35/42, Plan 42/42).
- **JRN-12402:** 10 random new questions read against their cards (seed 12402). All 10 match the card, have one correct option, and the explanation is drawn from the card.
- **JRN-12405 revert/re-apply:** 1,020 → 0 → 1,020, exact.
- **Release:**
  - Flag = `wc.served` on the staged docs (`wc.staged: p124-neet-rf-gap`). Revert: `python3 -m content_build.rfgap124 revert p124-neet-rf-gap`.
  - Bundle re-exported through `quality.export`. It keeps the content_cards `sync_mark` + `release` markers; witcards go out as R1 (`$date`, mtime 0, resync hash).
  - Diff vs before: content_cards +1,214. Witcards 29 changed, only `figure_history` audit lines; nothing a student sees.
- **Integrity:**
  - bundlecheck118 ALL EQUAL.
  - integrity118: all earlier releases in place (0 drift). The new p124 section shows on 1,020/1,020, quarantine 194 kept, 0 served.
- **Tests:**
  - `tests/test_phase124.py` 4/4, `test_phase110` 3/3. That test now fills launch-copy from its real spend.
  - `test_phase115_rf_neet_serving`: pass. Goldens `test_match_v2_rounds`: pass (86/86).
- **Speed:**
  - The frontend is unchanged.
  - The NEET thin-chapter deal takes 7 ms p50 (8 deals × 30 cards, no repeats, new questions mixed in).
  - The NEET offline bank parts are 3.7 / 3.8 / 5.0 MB (Bio / Chem / Phy).
- **Spend:** **$13.39** of $21.63. That is generation $3.00, calibration $0.58, Flash checks $2.91, Pro probe + Pro pass $6.89.
