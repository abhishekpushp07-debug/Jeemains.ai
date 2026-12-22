# Phase 99 (Match W10): JEE content health

## 1. 99a baseline (22 Dec, $0, preview DB, rules 2.0.0, no content changed)

**Corpus.** 4,360 published JEE sets in 75 chapters, all dealable:

| Subject | Chapters | Sets |
|---|---|---|
| Physics | 29 | 1,008 |
| Chemistry | 21 | 2,127 |
| Mathematics | 25 | 1,225 |

Sets by level:

| L1–20 | L21–40 | L41–60 | L61–80 | L81–100 |
|---|---|---|---|---|
| 1,004 | 2,163 | 999 | 188 | 6 |

The top of the ladder is thin.

Content ceilings by chapter: 2 at 50s, 23 at 60s, 35 at 70s, 13 at 80s, 2 at 90s. No chapter reaches L100.

**$0 gates** (`python -m features.match.w10 gates`, about 3 s; one row per flagged set in `match_w10_flags`; summary in `gates_99a.json`). A flag never changes a set.

| Gate | Sets | What it means |
|---|---|---|
| any gate | 1,188 (27 %) | 1,082 if the "question-sourced" group is left out |
| cross_anchor (NEW) | 787 | a tile fits another anchor of the same chapter at least as well as its own (look-alike partners skipped); **136 are strong**: the other anchor's whole name is inside the tile |
| near_dup | 352 | 334 anchor pairs that are the same or nearly the same (e.g. "Paramagnetism of O₂" and "O₂ Paramagnetism"); 22 tiles repeated in another set |
| question_sourced | 138 | built from Rapid Fire questions (a group check, not a fault) |
| worked_example | 2 | anchors that are worked calculations (both Maths definite integrals) |
| lint | 1 | one placeholder ellipsis |
| open reports / paused | 0 / 0 | preview DB (production reports arrive only after deploy) |

Flagged sets by subject:

| Subject | Flagged | cross_anchor | near_dup |
|---|---|---|---|
| Chemistry | 641 / 2,127 | 504 | 112 |
| Mathematics | 401 / 1,225 | 178 | 163 |
| Physics | 205 / 1,008 | 105 | 77 |

The cross-anchor screen is deliberately wide: chapter-common words are ignored, but the symbol tokens (x₁, a²) still overmatch. Its precision gets measured against the strong-model audit in 99b, which is the reason the pilot is half flagged and half random.

**Weakest coverage** (ceiling, sets): the 99d candidates.

| Chapter | Ceiling | Sets |
|---|---|---|
| phy-12 EM waves | 55 | 14 |
| math-11 3-D geometry | 55 | 20 |
| phy-12 dual nature | 60 | 17 |
| phy-11 units | 60 | 29 |
| phy-11 straight line | 60 | 30 |
| math-11 probability | 60 | 32 |
| math-11 sequences | 60 | 36 |
| math-11 relations | 60 | 37 |
| phy-12 ray optics | 65 | 21 |
| phy-11 kinetic theory | 65 | 23 |

**Level stats.** `GET /api/match/v1/stats/levels` (tag `match-v1-stats`, cached for 10 min) currently returns `bands: []`. The preview has 181 verified rounds, almost all from tscheck testers, which are excluded, so no band reaches 20 real rounds yet. Production fills it after deploy.

**Spend.** Bucket `match-jee-w10`, $14.00, split as:
- `match-jee-w10-audit`: $9.00
- `match-jee-w10-cov`: $5.00

Both are carried from `match-jee-math`, and both carries are booked in `data/match_carries.json`.

| Item | Amount |
|---|---|
| Maths cap now | $26.31 |
| Maths spent | $21.24 |
| Maths left (the $2.00 Maths repair reserve plus $3.07 that goes to Biology later) | $5.07 |
| W10 spent so far | $0.00 |
| Parent cap (unchanged) | $190 |
| All Match spend (ledger) | $75.19 |

## 2. 99b audit pilot (22 Dec; strong model gemini-3.1-pro-preview, default thinking; bucket match-jee-w10-audit)

**Sample.** 150 sets, all distinct, seed 99 (`w10.pick`):
- 75 flagged by the $0 gates, stratified: 20 strong cross-anchor, 25 other cross-anchor, 20 near-dup, 3 worked/lint, 7 question-sourced.
- 75 random unflagged sets from L1–30.
- Results are in `match_w10_audit` (tag `pilot`); the report is `audit_pilot_99b.json`.

**Cost.**
- $1.11 in total. That includes $0.22 for a first try at 6 sets per call, which cost $0.018 per set.
- Now 16 sets per call (each set carries its own deck: the anchors within ±15 levels in its chapter, up to 30, plus its source card): **$0.0066 per set**.
- The cost is mostly the model's thinking output, about 6k tokens per call; input is about 5k.

**Verdicts.**
- 49 of 150 sets fail (33 %): 40 % of the flagged half and 25 % of the random half.
- By stratum:

| Stratum | Sets failing |
|---|---|
| strong cross-anchor | 8 / 20 |
| other cross-anchor | 8 / 25 |
| near-dup | 10 / 20 |
| question-sourced | 2 / 7 |
| worked | 2 / 3 |

- Per tile (349 tiles):

| Check | Fails |
|---|---|
| q0 wrong | 6 (1.7 %) |
| q2 better elsewhere | 14 (4 %) |
| q4 ambiguous | 56 (16 %) |
| anchor not ok | 7 sets (the 2 worked integrals among them) |

**What fails is ambiguity, not correctness.** The main cause is synonym or duplicate anchors in one deck:
- "Continuity at c" / "Continuity at x = c"
- "f-block" / "f-Block Elements"
- "Range of x²" / "f(x) = x²"
- "Galvanic Cell" / "Daniell Cell"
- "Degree" / "Degree of a DE"

On those, every tile of one also answers the other. A smaller part is generic tiles that fit a neighbour ("μ is linear mass density" beside "μ = m/L"; "Secant slope: average rate" beside "Secant slope").

**$0 gates vs the audit (ambiguity, on this sample).**
- Both flagged: 23. Gate only: 42. Audit only: 16.
- Gate precision 0.35, recall 0.59.
- The gates find the right neighbourhoods, but they cannot replace the audit.

## 99c — scale audit + fixes (Dec 2026)

**Failing-only validation** (16 of 48 sets before the $0.20 cap guard stopped it): the cost was the same as per-tile output at default thinking (~$0.0077/set; thinking, not JSON, is the cost), so it saved nothing. Path 3 taken: default per-tile output, 24 sets per call (~$0.0054/set).

**Audit coverage:** 1,047 of 4,313 published JEE sets audited, plus 37 audited sets that are now retired (24.3%, target was ≥70%; the $8.00 audit cap was reached).
- audited: flagged 309 · L1–30 387 · L31–60 325 · L61+ 26
- **queued exactly 3,266:** flagged 846 · L1–30 1,163 · L31–60 1,143 · L61+ 114
- Ordering defect: `audit()` re-sorted each worker's batch by subject/chapter, so the scale pass went chapter by chapter instead of tier by tier. That is fixed now, and the next pass keeps the priority order.

**Fails (2,685 tiles audited):** q0 wrong 11 · q2 belongs elsewhere 40 · q4 also answers another dealt anchor 301 · anchor not a concept 19 · failing sets 249.

**Fixes** (snapshot before each change, all logged in changes_99.jsonl):
- new q4/q2 conflict pairs 196 (now 766 active pairs: 570 from gates, 196 from audit). This resolves the 270 paired q4 tiles at no cost.
- 47 tiles sent for rewrite from their source card: 5 passed q0/q2/q4 and every gate on the recheck and were kept; 42 were dropped, plus 1 that failed the gates.
- 37 sets retired: 19 bad anchors (worked calculations or examples) and 18 left with fewer than 2 facts. Separately, 99c dedupe retired 10.
- Source Wit Cards are untouched.

**Spend:** W10 audit bucket $7.897 of $11 (audit $7.77 + rewrite/recheck $0.13). The coverage bucket has $3 unspent.

## 99c second pass (root 22 Dec): rest of the audit bucket + the coverage $3, flagged sets first, then L1–30
- **Ledger:** match_carries.json has a new carry: match-jee-w10-cov → match-jee-w10-audit, $3.00. The W10 audit bucket is now $14.00 (coverage $0). The W10 total is unchanged at $14.00.
- **99d coverage repair is DEFERRED to W12** (root: correctness before coverage, and the weakest chapters are still playable). The candidates are the "Weakest coverage" table above, plus the requirement's Maths list (Statistics, Probability, 3D geometry, Inverse trig, Sets, Relations) and the Physics chapters below 35% (EM waves).
- **Pass result:** 760 more sets audited. Flagged sets cost more per set (~$0.0084 vs $0.0054, because they are larger and have more deck rivals). So the money ended inside the flagged tier, and no unflagged L1–30 set was reached.
- **Fix-pass defects found and fixed:**
  - A Run's cap is per name and cumulative, so the second rewrite pass saw the first pass's $0.23 as already spent. The first run of the second pass therefore rewrote nothing. It dropped 10 q0 tiles, which the rules allow, and queued the q2/q4 tiles.
  - The one rewrite that missed its recheck was rechecked separately. It passed and was kept.
  - Every pass now has its own Run name. A rewrite that is not rechecked is now dropped automatically.

## Final W10 audit state (deviation: Q-9903, ≥70% audited, is NOT met)
- **Audited:** 1,926 sets = **44.2% of the 4,360** (1,845 of the 4,271 sets still published = 43.2%). By tier: flagged 1,107 · L1–30 387 · L31–60 325 · L61+ 26.
  - By subject (audited / published): Chemistry 1,336 / 2,078 · Mathematics 386 / 1,193 · Physics 204 / 1,000.
  - Chemistry is over-represented. That comes from the 99c ordering defect (each worker re-sorted its batch by subject) and from Chemistry holding the most flagged sets.
- **Queued for W12 (exact): 2,426 published sets.** Flagged 6 · unflagged L1–30 1,163 · L31–60 1,143 · L61+ 114. W12 can finish this with a separate budget decision. At ~$0.0054/set for the unflagged sets, it would cost about $13.
- **Measured error rates over the 4,662 audited tiles:**
  - q0 wrong: 24 (0.51%)
  - q2 belongs to another anchor: 97 (2.08%)
  - q4 also answers a co-dealt anchor: 620 (13.3%). Each of these became a conflict pair, so they are contained at deal time.
  - anchor not a concept: 47 sets
  - The audited set is biased toward flagged sets. For the unaudited unflagged sets, the pilot's random L1–30 stratum (q0 0.4%, q2 1.5%) is the better prior. That gives about 23 wrong and about 87 misplaced tiles expected among the ~5,800 unaudited unflagged tiles (2.4 tiles per set). Their q4 overlaps are not contained until audited.
  - The W9 student Report flow stays the live safety net for those tiles.
- **Fixes in total** (each snapshotted under phase99/snapshots/ and logged in changes_99.jsonl):
  - conflict pairs: 971 active (gates 590, audit q4 415, audit q2 62; pairs whose set was retired are deactivated)
  - rewritten from the source card and passed the recheck plus every gate: 6
  - dropped: 76
  - retired: 79 (99c fixes: bad anchors, or fewer than 2 facts) + 10 (99c dedupe)
  - q2/q4 tiles queued for a rewrite: 43. These are already contained by their conflict pairs.
  - Source Wit Cards are untouched.
- **Spend:** W10 bucket $13.85 of $14.00 (audit and rechecks $13.42, rewrites $0.43). Coverage $0, deferred.
- **Counts per subject (published / retired in W10):** Chemistry 2,078 / 49 · Mathematics 1,193 / 32 · Physics 1,000 / 8.

## 99e — release (22 Dec)
- **Bundle mr-9bc7473ce2ae** (`backend/data/match_release/`, ~2.9 MB, `release check` all true): 75 chapters · 75 packs · 4,442 sets (4,271 published) · **1,054 conflict pairs (971 active)** · portal unchanged {JEE: true, NEET: false}. Dealable chapters: Chemistry 21 · Mathematics 25 · Physics 29.
- **Slow-CPU dry runs** (phase99/dryrun_99e.py on the phase-98 harness: one core, 25% duty cycle; scratch DB only; results in dryrun_99e.json):

| | (b) production today (bootstrap + phase-98 release mr-5d1743ea1f21) → new release | (c) restart of (b) |
|---|---|---|
| start → /api/health 200 | 5.3 s | 3.7 s |
| full load | 100.9 s (Match release part 7.9 s) | 32.7 s (1.2 s) |
| peak RSS | 187 MB | 130 MB |
| /api/health max / p95 | 117 / 90 ms | 101 / 96 ms |
| loop lag max | 158 ms (the known single spike, as in phase 98) | 55 ms |
| packs / sets / conflicts / chapters applied | 46 / 121 / 1,054 / 46 | **0 / 0 / 0 / 0** |
| published JEE sets · active conflicts vs bundle | 4,271 · 971 = bundle | same |
| 60 solo decks over the 6 chapters with the most pairs (L5–80) | 0 pair violations, deck sizes 3/3/3/4/4/5 = cap_for | same |
| solo finish verified · Open card missing · RF routes · Cup Night · stories | ok · 0 · all 200 · JEE 200 · 6 rings | same |

- **Tests:** Match suite (`-k match`, includes the golden vectors) 137 passed (`test_match_release_r1` was updated for the conflicts file and now asserts conflicts load once and 0 on reload). /app free after the runs: 725 MB.
- **Deployment health check:** compile, ports, env, Expo config and the release files all pass. It reports 1 BLOCKER and 2 WARNs in files phase 99 did not touch:
  - BLOCKER: backup74 deletes its own `job_locks` row (delete_one), and only once Supabase is configured.
  - WARN: unused redis/Flask lines in requirements.txt.
  - WARN: `.env*` in the root .gitignore.
  - All three were present at the phase-98 deploy.
