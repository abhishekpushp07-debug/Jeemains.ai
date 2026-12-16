# Phase 57: Engineering v2 rollout: positions 1–50

Version: phase-57. Same rules, design and checks as the [Phase 56 pilot](../phase56/requirement.md) (official site ≤ 10 pages + Wikipedia, AI extracts only with verified exact quotes, templates only, "As stated by the college" for claims, segmented sections, Facilities with 10 segments + grid, in place + "▶ Stories", JoSAA rows → Rank, no photos). It covers every live engineering college in top-200 positions 1–50 that is not a pilot, in 2 background batches of 25 (1–25, 26–50). One clean run per college; cached re-runs cost $0.

## Functional requirements
- REQ-1232 [event] When the v2 batch runs for engineering 1–50, the system shall rebuild every live non-pilot college in that range with v2 content, keeping all earlier versions.
- REQ-1233 [unwanted] If a college's official site refuses access or yields fewer than 3 verified facility facts, then the batch shall keep its v2 sections that do have facts and record the reason. It never fills with guesses.
- REQ-1234 [always] Compare, Dream and search shall read v2 facts for every v2 college.
- REQ-1235 [always] Medical colleges and engineering colleges outside 1–50 shall stay unchanged.

## Quality requirements
```
Q-543  Tag: Trust.VerifiedFacts   Scale: shown website facts without a verified quote   Meter: verifier + 30 hand-checked facts   Must: 0   Plan: 0
Q-544  Tag: Content.Facilities    Scale: facility segments with facts per college   Meter: count   Must: >= 5 median   Plan: >= 7
Q-545  Tag: Content.Coverage      Scale: published sections per college   Meter: count   Must: >= 9 median   Plan: >= 10
Q-546  Tag: Looks.Segmented       Scale: checklist failures   Meter: script + visual check on 6 random   Must: 0   Plan: 0
Q-547  Tag: Cost.PerCollege       Scale: AI $ per college (one clean run)   Meter: ledger   Must: <= 0.50   Plan: <= 0.03
Q-548  Tag: Trust.Connected       Scale: JoSAA rows opening a different college / branch / number in Rank   Meter: browser check, 2 rows × 6 random colleges   Must: 0   Plan: 0
Q-549  Tag: Trust.Fit             Scale: failing tabs   Meter: qa.py, both modes, 4 variants   Must: 0   Plan: 0
Q-550  Tag: Data.NoLoss           Scale: colleges outside the batch changed   Meter: API diff   Must: 0   Plan: 0
```
