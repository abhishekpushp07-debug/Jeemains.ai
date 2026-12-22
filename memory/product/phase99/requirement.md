# Phase 99 (Match W10): JEE content QA

Version: phase-99 (W10). Builds on phases 90–98. JEE Physics (29 chapters), Chemistry (21) and Maths (25) are live in production (release mr-5d1743ea1f21; 4,360 published sets). Product: [overview](../overview.md).

The earlier S1 draft in this folder moved to [phase102](../phase102/requirement.md).

## Goal
Every JEE Match tile a student sees is correct, belongs to its own formula/concept, and cannot fairly be matched to another anchor in the same round. The weakest chapters get enough good sets. We can see, without personal data, how real students are doing per level, so later calibration uses real play.

## Decisions (CTO, 22 Dec 2026)
- **Budget.** W10 may spend up to **$14.00** in total, funded from the Maths→Biology carry ($17.07). Biology keeps its own $50 plus the rest.
  - Of that, the audit gets ≤ $9 and coverage repair ≤ $5.
  - Hard guards are enforced by the existing spend ledger, and nothing goes beyond them.
  - The 400 MB disk rule applies.
- **Two-tier audit of every published JEE set.**
  1. **$0 gates on all sets:**
     - the current lint (notation, placeholder ellipsis, overbars, abbreviations, cramped labels);
     - within-set near-duplicates;
     - **cross-anchor ambiguity:** a fact whose wording fits another anchor of the same chapter better or equally well, by deterministic overlap of formula symbols and key terms;
     - worked-example and question-sourced flags;
     - open student reports from W9.
  2. **The strong-model audit of every published set** uses the same Pro tier that verified Maths.
     - It asks per set: (q0) is every tile a correct standard JEE/NCERT claim; (q2) does every fact belong under this anchor and not another anchor in the chapter's deck; (q4) could a well-prepared student reasonably merge it with a different anchor shown in the same round.
     - Sets are batched to cut cost.
     - **First a 150-set pilot** to measure cost per set and agreement with the $0 gates. Then scale subject by subject, inside the budget, prioritising sets with $0 flags, then L1–30 content, which is what most students see first.
     - If the budget can't cover every set, the rest is queued for W12 with an exact count.
- **Fixing.** A failed tile is rewritten from its source card through the grounded regate flow and must pass every gate. If it can't be, it is retired; a set below 2 facts retires as a whole.
  - Snapshot before every change, list every change, and keep rollback ready. The source Wit Cards are never touched.
  - Changes reach production through the Match release bundle on the next deploy.
- **Coverage repair (≤ $5).** Raise the weakest chapters with the existing all-Pro factory, lowest first:
  - Maths: Statistics 22%, Probability 29%, 3D geometry 30%, Inverse trig 32%, Sets 34%, Relations 36%;
  - Physics: the chapters below 35% (e.g. EM Waves).
  - Target ≥ 40% eligible-card coverage each. Stop when the bucket ends.
- **Anonymous play stats from production.** Add `GET /api/match/v1/stats/levels`:
  - Per exam, subject and level band (1–10, 11–20, …, 91–100): verified rounds, clear rate, median elapsed, timeouts per round, star mix.
  - Only bands with ≥ 20 rounds are shown. No user ids, names or chapters at fine grain. Cached 10 min, read-only.
  - It lets the CTO read real play without a production shell.
  - **Calibration changes to rules wait for W12**, when there is enough data. W10 only builds the stats and takes a first read.
- **No change to rules, scoring or engine.** The golden vectors stay identical.
- **The weekly JEE content health report** goes to /app/memory/product/phase99/health.md: counts per subject of published, audited, fixed, retired and queued sets, coverage per chapter, and spend.

## Functional requirements
- REQ-9901 [always] The system shall run the $0 gates over every published JEE set and record each flag with its reason.
- REQ-9902 [event] When a set is audited, the system shall record q0, q2 and q4 per tile, with the verdict and reason.
- REQ-9903 [unwanted] If a tile fails q0, q2 or q4, then the system shall rewrite it from its source card, or retire it if no grounded rewrite passes every gate.
- REQ-9904 [unwanted] If a set has fewer than 2 facts after fixes, then the system shall retire the whole set.
- REQ-9905 [always] Every content change shall be snapshotted, listed with old and new text and the reason, and reversible.
- REQ-9906 [unwanted] If the W10 spend would exceed $14.00, or a sub-bucket would exceed its limit, then the system shall stop paid work and queue the rest.
- REQ-9907 [event] When coverage repair runs for a chapter, the system shall publish only sets that pass every gate and the strong audit.
- REQ-9908 [event] When `GET /api/match/v1/stats/levels?exam=JEE` is called, the system shall return per-band aggregates for bands with at least 20 verified rounds.
- REQ-9909 [unwanted] If a band has fewer than 20 rounds, then the system shall omit it.
- REQ-9910 [always] The stats shall contain no user ids, names or per-student data.
- REQ-9911 [always] Rules, scoring, the engine and the golden vectors shall stay unchanged.
- REQ-9912 [event] When W10 finishes, the system shall have a new Match release bundle ready, so production gets the fixes on the next deploy.

## Quality
```
Q-9901 Tag: Content.Correct     Scale: % tiles a blind second Pro check marks wrong, on a 200-tile sample after fixes   Meter: tester sample   Must: ≤ 1%   Plan: ≤ 0.5%
Q-9902 Tag: Content.Fair        Scale: % sets with a fact a second check can fairly merge into another anchor of the same deck   Meter: same     Must: ≤ 2%   Plan: ≤ 1%
Q-9903 Tag: Audit.Reach         Scale: % published JEE sets audited by the strong model   Meter: health.md     Must: ≥ 70%   Plan: 100%
Q-9904 Tag: Coverage.Weak       Scale: eligible-card coverage of the repaired chapters    Meter: health.md     Must: ≥ 35%   Plan: ≥ 40%
Q-9905 Tag: Spend               Scale: $ spent in W10                                     Meter: spend ledger  Must: ≤ 14.00   Plan: ≤ 12
Q-9906 Tag: Privacy.Stats       Scale: personal fields in the stats responses             Meter: tester        Must: 0   Plan: 0
```
