# Phase 58: Engineering v2 rollout: positions 51–100

Version: phase-58. Same rules, design and checks as [Phase 57](../phase57/requirement.md) and the [Phase 56 pilot](../phase56/requirement.md). It covers every live engineering college in top-200 positions 51–100, in 2 background batches (51–75, 76–100). After this phase, engineering 1–100 is fully on v2.

## First pocket: the cited source must be the quote's own page (iteration_79)
IIT Kanpur's Health chip "Psychiatric Consultation" cited http://www.iitk.ac.in/, but the word is not on that page. The fact came from a deeper page. Standing rule: every fact keeps the exact URL of the page its quote was found on, and the verifier checks the quote against **that URL's** cached text only. Re-verify every v2 fact (engineering 1–50 + pilots). Re-attribute a fact when its quote is found on another fetched page of the same college; drop it otherwise.

## Functional requirements
- REQ-1236 [always] Every v2 fact shall cite the exact page URL its quote was found on.
- REQ-1237 [unwanted] If a fact's quote is not in its cited page's text, then the verifier shall re-attribute it to the fetched page that has the quote, or drop it.
- REQ-1238 [event] When the v2 batch runs for engineering 51–100, the system shall rebuild every live college in that range with v2 content, keeping all earlier versions.
- REQ-1239 [unwanted] If a college's site refuses or yields fewer than 3 verified facility facts, then the batch shall keep the v2 sections that have facts and record the reason.
- REQ-1240 [always] Medical colleges shall stay unchanged.

## Quality requirements
```
Q-551  Tag: Trust.CitedPage      Scale: v2 facts whose quote is not on their cited page   Meter: re-verify all v2 facts (1–100) + 20 hand-checked links   Must: 0   Plan: 0
Q-552  Tag: Content.Facilities   Scale: facility segments per college (51–100)   Meter: count   Must: >= 5 median   Plan: >= 6
Q-553  Tag: Content.Coverage     Scale: published sections per college   Meter: count   Must: >= 9 median   Plan: >= 10
Q-554  Tag: Looks.Segmented      Scale: checklist failures   Meter: script + visual check on 6 random   Must: 0   Plan: 0
Q-555  Tag: Cost.PerCollege      Scale: AI $ per college (clean run)   Meter: ledger   Must: <= 0.50   Plan: <= 0.03
Q-556  Tag: Trust.Connected      Scale: JoSAA rows opening a different college / branch / number   Meter: 2 rows × 6 random colleges   Must: 0   Plan: 0
Q-557  Tag: Trust.Fit            Scale: failing tabs   Meter: qa.py both modes, 4 variants   Must: 0   Plan: 0
Q-558  Tag: Data.NoLoss          Scale: medical colleges changed   Meter: API diff   Must: 0   Plan: 0
```
