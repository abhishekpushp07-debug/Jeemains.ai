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

## Bucket 2: bitsat (release `p124-bitsat`, commit bd46c9db)
- **Order:** most-played first (JEE sessions dealing BITSAT cards). No BITSAT item carries a figure: 0 figure checks; an item that needs an unseen figure is judged ambiguous.
- **Calibration:** verify114 method with BITSAT seeds, 40/40 caught, 0/40 good flagged.
- **Checks:** all 3,094 pending, Flash: 49 faults. Pro probe of 100 passes: 1 flagged (two defensible odd-ones-out), also quarantined.
- **Result:** 3,044 verified, 50 quarantined (kept). BITSAT 5,372 served = verified, 0 pending (Q-12403 100 %). After follow-up (a): 5,371.
- **Release:** revert/re-apply exact. Sync mark bumped on every verified item. Spend **$5.05** of $10 (ledger).

## Root fixes (ceabf154, 63eafdfb, 9093a691)
- **Fix 1:** the chapter page rendered "Soon" while the cards were loading. It now shows a loading state. Scan of 157 chapters: 0 with linked cards but none served.
- **Fix 2, formula give-aways:** `gives_away()` now also catches:
  - the formula's right-hand side inside the key only (+83);
  - matches where only brackets, spaces, + or − differ (+55).
  - 3,858 live cards now show their formula after answering.
- **Fix 2, stem give-aways:** 103 code flags, all reviewed by hand. 10 quarantined (`p124-giveaway`); 93 kept with reasons (`work/giveaway_review.json`).

## Root follow-ups (release `p124-followups`)
- **(a)** c3bf200d, an AP question under BITSAT LR: there is no BITSAT Maths chapter, so it is quarantined.
- **(b)** Chapter page: a Retry button (`chapter-cards-retry`) on the "Connect once to load this chapter" state.
- **(c)** `letter_map_gives()`: a letter→number map in the formula over a key made of those letters. 1 live hit (9dae9c50), a true give-away, fixed by the formula waiting.
- **(d)** Per-chapter `subtopic_for` on witcards; the chapter API uses it for that chapter only:
  - Thermodynamics JEE s10 → NEET s01 "Thermal equilibrium" (9 cards).
  - System of particles JEE s11 → NEET s02 "Motion of centre of mass" (10 cards).
  - Left as is: Motion in a straight line JEE s05 "Position, Displacement and Average Velocity" (9 cards), which has no clear NEET subtopic.

## Bucket 3: stories-copy (release `p124-stories`)
- **$0 code checks** on all 556 served slides (14 rings): LaTeX renders, both SVGs made from this LaTeX (`name_of`) and served, text present, source card present and not hidden. **0 faults.**
- **Calibration:**
  - First seeding fell back to one kind too often (29/40 swapped text), so it was redone.
  - Redone as 10 per kind, each on slides where it can be made (wrong value, wrong formula, negated claim, swapped text): **40/40**, 1/40 good flagged.
- **Fact check:** 556 slides vs their source Wit Card, 13 flags.
  - **10 hidden** (a new ring version without them; older versions kept): Mg combustion ×2, Group 13 IE ×2, "anions = primary valency" ×2, m_o typo, mid-point "geometric average", magnet geographic N-S, Big Bang 13.8 vs NCERT 20 billion.
  - **3 kept as NCERT prints them:** Meloidogyne incognitia spelling, the PSII quinone PYQ key, the Si 8N states.
- **Release:** revert/re-apply exact (546 → 556 → 546). Served now: 14 rings, 546 slides, code checks 0 faults. Spend **$1.17** of $7.
- **Follow-up for the Wit Cards themselves:** several of those source cards carry the same slip (they feed the slides). Not changed here.

## Totals
- **$:**
  - neet-rf-gap $13.39 / 21.63
  - bitsat $5.05 / 10
  - stories-copy $1.17 / 7
  - total **$19.61**
  - reserve untouched ($5.68 left)
- **Counts:**
  - +1,020 NEET RF served (45/45 chapters ≥ 30 own verified).
  - BITSAT 3,044 newly verified, 0 pending.
  - Quarantined, all kept: 194 + 50 + 10 + 1 = 255.
  - 138 more formula waits (3,858 total).
  - 19 cards re-filed to NEET subtopics.
  - 10 story slides hidden.
- **Tests:** iteration_126, 127, 128 PASS. integrity118 0 drift on every release, including the p124 ones. bundlecheck118 ALL EQUAL.

## Root follow-ups 2 (after acceptance, iteration_138)
1. **NEET-own first** (`rapid.router`):
   - Pool rows carry `own` = a verified NEET-own question in the NEET pool. `choose()` deals inside every tier: fresh own → fresh other verified → fresh pending → seen own → … (the recent-seen rule kept).
   - Applies to everything that deals through `choose()`: solo sprints/practice, the Battles Replay fill, duels and rooms (one deck, so both players get identical cards).
   - Daily / All India are unchanged (own seeded per-subject draw, not per-chapter `choose`). JEE pool rows never carry `own` (test).
   - The phone's offline deal (bank parts `o: 1`, `src/rapid/bank.ts`) follows the same rule.
   - Measured: Biomolecules / Atoms / Oscillations NEET 30-card rounds for a new player deal 30/30 NEET-own (before: 1–3).
   - Tests: `test_phase124::test_neet_own_first_in_thin_chapter_rounds` (≥ 20 own when ≥ 20 exist), `test_jee_pool_has_no_own_flag`. Goldens pass.
2. **Card slips** (release `p124-cardslips`, `content_build/cardslips124.py`): 10 NCERT fixes on the 7 source Wit Cards behind the hidden slides.
   - Old values are kept in `text_history` and in the log. Formulas re-typeset to SVG. Revert/re-apply run once (exact).
   - The list is in `phase110/releases/p124-cardslips.md`.
   - Mg combustion formula → 2Mg + O₂ → 2MgO.
   - Group 13 formula → the ΔiH₁ order B > Tl > Ga > Al > In.
   - Werner formula → [Co(NH₃)₄Cl₂]Cl primary 3, secondary 6.
   - mₒ → mₖ (core, gist).
   - Mid-point title → "The Average of the Endpoints".
   - Magnet gist → "along Earth's magnetic field, approximately the geographic north-south".
   - Big Bang core / gist / shortcut → NCERT's ~20 billion years (modern 13.8 noted).
3. **PinLock flake:**
   - The class picked its phone from the shared 60000002xx pool at collection time. `test_p117_t1_public` runs earlier, draws from the same pool and created that account first → 409 → the wrong-PIN cascade.
   - Fix in the test only: its own 6071xxxxxx range via `phones.free_phone`, picked when the class runs. Production rate limits unchanged.
4. **Reset-cap flakes** (found on the next full run): forgot-pin is capped at 10 a network and 3 a number per day.
   - `test_phase118_public::TestPinReset`, `test_iter11_quick::test_forgot_pin` and `test_phase3::test_forgot_pin_simple` all reset from the pod's shared address, and every run reset the same fixed test numbers. So a few runs a day used up the cap → 429, but only in the full run.
   - Fix in the tests only: own test networks (X-Real-IP, which is read on local calls only) and a clean reset count for their numbers. Production limits unchanged.
   - Also: the public chapter payload no longer carries the audit trails (`text_history`, `numfix_prev`, `relabel_history`, `figure_prev`). Two card figures drawn from the old text were rebuilt at $0 (iteration_129).
   - **FULL suite: 2,210 passed, 53 skipped, 0 failed (24 m 18 s).**
5. **Security check (root): X-Real-IP is test-only.**
   - The X-Real-IP branch of `accounts.client_ip` dates from P117 (40aade58), not from 96661d05; that commit only changed tests.
   - Now it is honoured only when `colleges.mode.dev_routes()` is true: NOT production AND DEV_ROUTES=1, the preview's supervisor test flag. Anywhere else the address comes from X-Forwarded-For (read from the right, edge/private hops skipped) or the socket, exactly as before P117.
   - Preview public path measured: a spoofed X-Real-IP through the ingress was already ignored (key = the real egress address).
   - Tests: `tests/test_p124_client_ip.py`. In production mode (even with a stray DEV_ROUTES) a spoofed X-Real-IP on a local call gives the socket address, and the real `forgot_pin` handler books `reset_ip:<socket>`, never the spoofed key.
   - Dev gates + all PIN/reset/create test files: 119 passed, 5 skipped, 0 failed.
