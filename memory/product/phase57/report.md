# Phase 57 report: engineering v2 rollout, positions 1–50

Date: 16 Dec 2026. Scope: every live engineering college at list positions 1–50 except the 5 pilots: **44 colleges**
(47 is not live; 49 are live in 1–50). Batch 1 = positions 1–25 (20 colleges), batch 2 = 26–50 (24 colleges).
Medical and engineering 51–100 untouched. No photos. Metro not restarted.
Per-college rows: `phase57/batch1.md`, `phase57/batch2.md` (+ `.json`).

## First pocket: chips that repeat their label (iteration_78, low)
- `eng_v2.seg()` drops any chip equal to, or contained in, its segment label, and drops the segment when no real chip
  is left. NIT Trichy "Transport: Transport" is gone. Applied to pilots + rollout.
- `e1_tests/test_tscheck_p56_classification.py::test_chips_do_not_repeat_label` passes, and
  `test_phase57_rollout.py` checks the same rule on every rollout college.

## How it ran
- `features/colleges/eng_v2_batch.py`:
  - `prep`: the official site comes from the college's live Contact section. The Wikipedia article comes from the
    sitelink on its Wikidata item's HTML page (robots.txt allows `/wiki/Q…`; it refuses `Special:EntityData` and
    `/w/api.php`). No item or no sitelink: recorded, not searched.
  - `run 1|2`: one clean run per college, 4 at a time, each with its own answer cache (`eng_v2/_cache/<id>.json`).
  - `report 1|2`.
- One fix during the run: when a site's home page refuses, the college still gets its Wikipedia facts. The refusal is
  recorded (REQ-1233).
- 9 colleges whose `http://` home **timed out / failed TLS or connection** were retried **once over https** (same host).
  This is recorded per college and is not a bypass. A 403 or robots refusal was never retried.
- Import: `python -m features.colleges.eng_v2 apply <ids>`. The ids are listed in `rollout` in
  `templates/engineering_copy.json`. Each import is a new version of each section, and earlier versions are kept.
- New code rules from this phase's hand check:
  - A "Sports Fest" is not a technical fest.
  - A generic word ("Research center", "Labs") is not a centre's name.
  - The hero falls back to the newest other NIRF rank and then to the students count when an NIRF Engineering rank or
    cut-off is missing. It shows 1–3 sourced chips and never invents one. 4 colleges show 2: SOA, KL, UPES, Symbiosis.
- Regression found and fixed: the list / search **index** read NIRF only from the old layouts, so v2 colleges (incl.
  pilot IIT Delhi) lost their NIRF in the list. It now also reads v2 `quick.items`. Test: `test_index_keeps_nirf_for_v2_colleges`.

## Refusals (recorded, never guessed)
Whole official site unreadable, so Wikipedia only:

| College | Reason |
|---|---|
| IIT Gandhinagar | HTTP 403 |
| Jadavpur | TLS error |
| DTU | HTTP 403 |
| IIT Ropar | HTTP 403 |
| KIIT | HTTP 403 |
| ICT Mumbai | HTTP 403 |
| Amity Noida (auup.amity.edu) | HTTP 404 |
| Symbiosis | robots.txt refuses, and no Wikidata item |
| IIT Jodhpur | TLS error on https, and on http |
| AMU | TLS error on https, and on http |
| VNIT | TLS error on https, http timed out |

Partial (sub-sites): library.iith 403, library.nits robots, library/pic TLS errors (IITP, NITC, IITR), timeouts (IIT
Mandi, MNIT), and 404 / 502 pages. No Wikipedia: SOA, KL (no Wikidata item); UPES (item has no English article).
Fewer than 3 verified facility facts (only the sections with facts are v2): SOA (1), DTU (2), KIIT (1), Amity (0),
Symbiosis (0).

## Results (Q-543..550)
| Q | Must / Plan | Result |
|---|---|---|
| Q-543 verified facts | 0 | **0** unverified. Verifier re-run (`test_kept_facts_reverify`, 44 colleges) has 0 failing. 30 random hand-checked facts (`proof/handcheck57.txt`): **30/30** are on the linked page. Meaning notes fixed by code rules: IIT Madras "Sports Fest" filed as tech fest, and LPU "Research center" (a generic word). "51 LPA" at NIT Durgapur is a college claim and is labelled so |
| Q-544 facility segments | ≥ 5 / 7 median | **6** overall (batch 1: 6, batch 2: 5). Plan not met: 11 sites refuse whole |
| Q-545 sections | ≥ 9 / 10 median | **10** overall (batch 1: 10, batch 2: 9) |
| Q-546 checklist | 0 | **0** (`proof/checklist57.py` over 44). Visual check: 6 random colleges in the deep-link run plus Compare/search screenshots |
| Q-547 $ per college (one clean run) | ≤ 0.50 / 0.03 | batch 1 **$0.4785** (20 colleges, avg $0.024, max $0.045). Batch 2 **$0.3784** (24, avg $0.016, max $0.049). 9 of 44 are above $0.03, none above $0.05. The https retries are included |
| Q-548 deep links | 0 | **0**: 12/12 rows (2 × IIT Patna, NIT Silchar, DTU, NIT Surathkal, NIT Rourkela, IIT Jodhpur) opened Rank on the same branch + number (Open and OBC-NCL) |
| Q-549 fit | 0 | **0** failing tabs: qa.py on all 44 colleges, in-place + story modes × 4 variants (340/390 × light/navy) = 352 variants, 8,320 tab checks |
| Q-550 outside the batch | 0 | **0**. API snapshot before / after (kept-alive sessions, 0 fetch errors): 140 colleges outside the v2 set, 0 changed. The engineering index differs only in the NIRF of v2 colleges, which is now restored (see the regression above) |

JRN-700: Compare IIT Madras | NIT Surathkal | IIT Bombay shows NIRF #1 / #17 / #3, Established 1959 / 1960 / 1958,
and Median 17.5 / 14 / 19.6 LPA. Search "NITK" → NIT Surathkal.

Other checks:
- JRN-701 regression in the browser: AIIMS New Delhi, IIIT Trichy (engineering outside 1–50), Home, Rank, Colleges and
  Chapters all open, with **0 page errors**.
- Backend suite at nice (`tests/` + `e1_tests/test_tscheck_p56_classification.py`): **797 passed, 40 skipped, 2 failed**,
  both fixed or cleared:
  - `test_phase51_medical::test_engineering_no_medical_parts` pinned IIT Madras's Updates as "coming soon". IIT Madras
    is now v2, so the test uses IIIT Trichy (outside 1–50).
  - `test_phase20_t1_public::test_friends_look_and_block` failed on test-data state ("this number already has an
    account"). It is unrelated to colleges and passed on re-run.
  - The two files re-run: 29 passed.
- Release **r-e98ebc0c8eb53cf8** (exported after the import) + double-load (`test_phase43c_release`, in the suite).

Files:
- New: `features/colleges/eng_v2_batch.py`, `tests/test_phase57_rollout.py`, `data/colleges/eng_v2/_batch57.json`,
  `eng_v2/<44 ids>.json`, `eng_v2/_cache/`.
- Changed: `eng_v2.py` (label-repeat rule, generic-name and sports-fest rules, hero fallbacks, route by exam, `pilots()` =
  pilots + rollout), `research/site_facts.py` (a refused home page still reads Wikipedia; batch config), `router.py`
  (index NIRF from v2 quick), `templates/engineering_copy.json` (`rollout`, `route_wb`, hero fallbacks).
- Proof: `phase57/proof/` (snap57.py + before/after, checklist57.py/.json, handcheck57.txt, qa_inplace/, qa_story/).
