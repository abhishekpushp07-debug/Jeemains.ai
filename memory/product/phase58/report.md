# Phase 58 report: engineering v2 rollout, positions 51–100

Date: 16 Dec 2026. Scope: every live engineering college at positions 51–100: **47 colleges**.
- Batch 3 (51–75): 24 colleges.
- Batch 4 (76–100): 23 colleges.

Engineering v2 now covers 96 colleges (5 pilots + 44 + 47). Medical is untouched. No photos. Metro was not restarted.
Per-college rows: `phase58/batch3.md`, `phase58/batch4.md` (+ `.json`).

## First pocket: the cited page (iteration_79 trust rule)
- **Cause:** the facts were stored right. IIT Kanpur "Psychiatric Consultation" was stored with
  `https://iitk.ac.in/cmhw/`, and its quote is on that page. The **segment's source line** collapsed sources by host,
  so that chip showed the IITK home page.
- **Fix:** `eng_v2.src_of` now lists the EXACT page of every chip in the segment, one link per page. A second page on
  the same host is labelled with its first path part (e.g. `iitk.ac.in/cmhw`).
  - The height estimate (Python `seg_h` = app `segHeight`) counts a source line that wraps.
  - Spelling duplicates such as "Health Center" / "Health Centre" are merged.
- **Re-verify (new `site_facts.reattribute`):** every v2 fact is checked against its own cited page's cached text only.
  - Rule: a fact whose quote is on another fetched page of the same college moves there; otherwise it is dropped.
  - Engineering 1–50 + pilots (49 colleges, 2,539 facts): **0 re-attributed, 0 dropped**.
  - All 96 colleges (4,633 facts), run again after the 20 live re-fetches: **0 / 0**.
- Tests: `test_segment_sources_are_the_chips_own_pages` (IITK Health cites `iitk.ac.in/cmhw`; every segment source is
  a page one of its facts came from) and `test_every_fact_cites_its_own_page`.

## How the batches ran
- `ENG_V2_PHASE=58 python -m features.colleges.eng_v2_batch prep | run 3 | run 4 | report 3|4`.
- One clean run per college, each with its own answer cache. 6 `http://` homes that timed out or failed TLS were
  retried once over https; this is recorded per college.
- Import: `eng_v2 apply` (ids appended to `rollout`).

New code rules:
- A section with no verified facts is **not shown**, never shown half-old. Before this, MIT Manipal Campus life and
  Ramaiah Fees fell back to the old layout.
- COMEDK colleges get a v2 Fees from COMEDK's official fee per course (Rank data, the same as before). Admission uses
  the GM category and the COMEDK route (Ramaiah).
- About "The basics" cites the college's own site when the old tiles had no source.
- Rupee amounts keep 2 decimals (₹3.22 L, not ₹3.2 L).

## Refusals (recorded, never guessed)
Whole official site unreadable, so Wikipedia only:

| College | Reason |
|---|---|
| IIIT Delhi | TLS error |
| Sathyabama | HTTP 500 |
| IIT Bhilai | TLS error (http failed, https retried once) |
| Vignan | TLS error (http failed, https retried once), and no English Wikipedia either |
| NIT Raipur | TLS error (http failed, https retried once) |
| NIT Puducherry | TLS error (http failed, https retried once) |
| COEP | robots.txt refuses |
| SR University | HTTP 403 |
| DIAT Pune | HTTP 403 |

No English Wikipedia: Manipal Jaipur, MIT Manipal, Vignan.

Fewer than 3 verified facility facts (only the sections with facts are v2): NIT Jalandhar, MIT Manipal, Vignan,
NIT Jamshedpur, Vel Tech, COEP, SR University, DIAT, PDEU.

## Results (Q-551..558)
| Q | Must / Plan | Result |
|---|---|---|
| Q-551 cited page | 0 | **0**. `reattribute` over all 96 v2 colleges: 4,633 facts, 0 moved, 0 dropped. 20 random shown facts were re-fetched live (`proof/links20.txt`): 19/20 value and quote are on the live cited page. The 20th (IIT Palakkad home) could not be fetched now; it is on the cached copy |
| Q-552 facility segments (51–100) | ≥ 5 / 6 median | **5** (batch 3: 5, batch 4: 5). Plan not met: 9 sites refuse whole and 9 have < 3 facility facts |
| Q-553 sections | ≥ 9 / 10 median | **9** (batch 3: 10, batch 4: 9). Plan not met: sections with no verified fact are now hidden, not shown old |
| Q-554 checklist | 0 | **0**. `checklist57.py` over all 96 v2 colleges. Visual: the 6 deep-link colleges + Compare / Home screenshots |
| Q-555 $ per college (one clean run) | ≤ 0.50 / 0.03 | Batch 3 **$0.4696** (avg $0.020, max $0.044). Batch 4 **$0.3754** (avg $0.016, max $0.059). 12 of 47 cost more than $0.03 |
| Q-556 deep links | 0 | **0**: 12/12. 2 rows (Open + OBC-NCL) each at NSUT, SVNIT, NIT Kurukshetra, IIT Tirupati, MANIT, NIT Srinagar opened Rank on the same branch and number |
| Q-557 fit | 0 | **0** failing tabs: qa.py on all 47 colleges, in-place + story × 4 variants (340/390 × light/navy) = 376 variants |
| Q-558 medical | 0 | **0**. API snapshot before / after (kept-alive sessions, 0 fetch errors): 90 medical colleges + the medical index, 0 changed |

JRN checks:
- List / search index: the engineering index rows are unchanged apart from preview fields, and NIRF stays on every
  v2 college (BIT Mesra #51 … NIT Patna #53).
- Compare BIT Mesra | NSUT | IIT Madras shows NIRF #51 / #70 / #1 and Median 9.5 / 16.5 / 17.5 LPA. Established is
  "—" for BIT and NSUT, as it was before.
- Dream: set NIT Patna; Home shows "Mera Dream · NIT Patna".

## Checks
- `tsc` 0. eslint was not re-run for this phase.
- Backend suite at nice (`tests/` + `e1_tests/test_tscheck_p56_classification.py`): **942 passed, 40 skipped, 1 failed**.
  The failure was `test_phase20_t1_public` (friends; 409 "number already has an account" from test-data state,
  unrelated). It passed on re-run.
- Release **r-ed197ab6d4b54287** + double-load (`test_phase43c_release` in the suite).
- Files changed:
  - `eng_v2.py`: source line per page, spelling duplicates, hidden empty sections, COMEDK fees/route, About source, 2-decimal ₹.
  - `research/site_facts.py`: `reattribute`, batch config from any `_batch5*.json`.
  - `eng_v2_batch.py`: `ENG_V2_PHASE`.
  - `viewer/tabs.ts`: `segHeight` counts the source line.
  - `templates/engineering_copy.json`: rollout, `route_comedk`, `chip_fee_all`.
  - `tests/test_phase57_rollout.py`: 1–100, cited page, medical untouched.
