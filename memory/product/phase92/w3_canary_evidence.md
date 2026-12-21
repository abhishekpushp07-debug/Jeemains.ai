# Phase 92 · W3 canary evidence (Physics 11 batch A, first 3 chapters), 21 Dec 2026

**Status: STOPPED at the canary.** The projection exceeds the $12 bucket cap (rule: stop and report). Bucket `match-jee-phy` has spent **$2.2259** of $12. Parent `match`: $6.08 of $100.

## Results (stored, all verified; Q-9204 = 0 lint, fit, schema or verify failures over 90 factory sets)
| Chapter | Live cards | Cited | Coverage | Sets (Q↔A) | L1–30 / L31–70 / L71+ | Ceiling | Full cap at L20 / L50 | Traps |
|---|---|---|---|---|---|---|---|---|
| Units and Measurement | 55 | 28 | 50.9% | 27 (0) | 21 / 6 / 0 | 60 | yes / yes | 0 |
| Motion in a Straight Line | 62 | 28 | 45.2% | 25 (0) | 22 / 3 / 0 | 55 | yes / yes | 0 |
| Motion in a Plane (clean final pipeline) | 63 | 42 | **66.7%** | 39 (1) | 28 / 11 / 0 | 60 | yes / yes | 0 |

Straight Line's stored sets are still from the first writer. Its pass under the final pipeline was refused by the budget cap at the verifier, so nothing unverified was stored.

## $/set
- **Clean pass, final pipeline (Motion in a Plane):** $0.530 for 63 cards and 38 sets, so **$0.0084 per card and $0.0139 per set**.
  - Flash writer: 7 calls, $0.098 (low thinking).
  - Pro verifier: 7 calls, $0.432 (81%; output and thinking 30.9k tokens).
- **Canary total, $2.2259, including rework:**
  - Units: 4 passes, $0.88.
  - Straight Line: 2 passes plus a refused one, $0.56.
  - Plane: $0.53.
  - Two writer fixes (label rule, low thinking, $0 card-id repair).
  - Two cache and spend bugs, found and fixed:
    - **(a)** The verifier's "other anchors" read factory sets a previous pass had stored, so the cache key changed on every re-run. Now it uses this run's drafts plus pilot anchors only (deterministic).
    - **(b)** The plan's declared budget was re-declared on every lane restart, so the canary overran its declared $1.25. The budget is now cumulative since the plan's `since` (it refuses at zero), and the per-chapter cap counts the all-time ledger.
- **Projection:** 2,073 remaining live cards × $0.0084 = **$17.4**, more than the $12 − $2.23 = $9.77 left. **STOP.**

## Reject reasons, Motion in a Plane (final pipeline)
| Reason | Count |
|---|---|
| tile_fit | 6 |
| verifier_this_anchor | 6 |
| under_2_after_lint | 5 |
| under_2_after_verify | 3 |
| verifier_teaches | 3 |
| quote_not_verbatim | 2 |

The writer fixes cut label losses 18 → 7 on Units, and the $0 source-card repair recovered 11 facts.

## Gaps against the requirement
- **Traps: 0.**
  - Card traps rarely resolve to another anchor, because the cards' trap lines name a misconception, not an anchor.
  - The Rapid Fire distractor mining found no correct option equal to a stored fact: Physics answers are values and expressions, while facts are statements.
- **Q↔A: 1 in 3 chapters.** Only 1 of 167 served, verified Rapid Fire prompts in Units fits a tile as written (REQ-9207 / the W1 rule), e.g. "Dimensional formula of Planck's constant h?" is too long.
- **L71+: 0 sets.** That's honest: ceilings are 55–60. Full cap at L20 and L50 deals in all 3 chapters (Q-9203 is met for the canary).

## Sample sheets (20 sets per chapter)
- `phase92/sample_jee-phy-11-units-and-measurement.md`
- `phase92/sample_jee-phy-11-motion-in-a-straight-line.md`
- `phase92/sample_jee-phy-11-motion-in-a-plane.md`

## Options to bring the full run under $12 (root's decision)
- **A. Pro verifier at low thinking.** Measured in W1 as about half the cost ($0.004/card), but it passed 2 facts that default thinking rightly rejected. Estimate for the full run: about $0.0050/card × 2,073 = **$10.4**. Over the remaining $9.77.
- **B. Cap each chapter at its 40 highest-value cards** (formula, asked_in and trap cards first), keeping default thinking: 26 chapters × 40 × $0.0084 = **$8.7**. Coverage falls to roughly 40–55% on large chapters, below Q-9202's 60% Must.
- **C. Raise the cap** to about $20 for the full default-quality run (projection $17.4 + $2.23 spent), with the canary's quality.
- **D. Run Class 11 only now** (11A remainder + 11B: about 13 chapters, roughly 1,000 cards × $0.0084 ≈ $8.4), then Class 12 under a new bucket.

**Recommended: C or D.** Both keep the strong verifier at default thinking, which is the quality bar Q-9201 needs.
