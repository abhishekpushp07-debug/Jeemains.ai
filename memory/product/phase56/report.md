# Phase 56 report: engineering content v2, pilot of 5

Date: 16 Dec 2026. Pilots: IIT Bombay, IIT Delhi, NIT Trichy, BITS Pilani, VIT Vellore (`vellore-institute-of-technology-vellore`).
Release: **r-8efc3baa32ed2614** (written after the pilots were imported; double-load in the suite).
Only the 5 pilots changed. No photos (Phase 55 stays). Metro was not restarted.

## What was built (pockets a–i)
- **a) Site page finder** (`research/site_facts.py`): the home page, `/sitemap.xml`, then one page per topic (facilities,
  hostel, library, sports, health, departments, clubs/fests, placements, incubator, IT, amenities), chosen from the site's
  own links. The links on every page read go into the pool, and a topic that gave no facts gets a second try while the
  budget lasts. Limits: **≤ 10 official requests** per college (every pilot used 10, failures included), **0 web searches**
  (1 allowed). Fetching uses `research/net.py`: robots.txt, 1 request/s per host, cache, and refusals are never got
  round. TLS failures (library.iitb.ac.in, newsurveys.iitb.ac.in) were recorded and skipped, never bypassed.
  Other sources: Wikipedia `/wiki/` (robots allows it; `/w/api.php` is refused) as CC BY-SA with attribution. A host
  block list covers Reddit, Quora, aggregators and social media. BITS and VIT pages for their other campuses are left
  out by URL, and the model is told which campus counts.
- **b) Extraction + verifier + ledger**: Gemini 2.5 Flash (Emergent key) fills a FIXED 38-key schema with
  `{key, value ≤ 40, exact quote}`.
  - Long pages are read in 16k-character parts, up to 32k for official pages and 60k for Wikipedia.
  - The verifier keeps a fact only when:
    - its quote is in the page text,
    - its value is inside the quote (so every number is in the quote),
    - the value is ≤ 40 characters,
    - the value has no marketing adjective,
    - numeric keys have a number.
  - Model answers are cached by page text, so a re-run pays nothing. A re-run takes the union of verified answers for the same text.
  - Every call goes to `drafts/cost_ledger.jsonl` (kind `extract`, phase 56), with a hard stop at $0.50.
- **c) Template file**: `data/colleges/templates/engineering_copy.json`. It holds every word the v2 pages show: section
  titles, segment icons/titles, chip templates, hero templates, the claim label, and Updates links. Everything else is
  a verified fact's own value. Code rules in `eng_v2.clean` keep one value per number, remove duplicates and year
  repeats, drop fest names under Sports, and drop a residents figure that equals the students figure.
- **d) Segments + Facilities grid**: `src/colleges/viewer/Segments.tsx`.
  - A glass segment card has an icon, a title, 1–4 fact chips, and a source line (host link; "Wikipedia (CC BY-SA)").
    College claims read **"As stated by the college ·"** plus the link.
  - The Facilities grid has 10 icon tiles: on = the official site mentions it, off = not on the pages read.
  - New icons: book, food, wifi, bus, dumbbell, bank, users.
  - Server packing (`eng_v2.pack`) puts up to 3 segments on a tab while they fit, using the same height estimate as the
    app's `segHeight`, with ≤ 6 tabs per section.
- **e) Hero + in-place for engineering**:
  - `college.eng` = type chip + 3 sourced stat chips: NIRF Engg '25 #n, the most-wanted branch's Open close
    (BITSAT score for BITS; Campus area for VIT, which has no Rank data), and the NIRF median.
  - The pilot pages use the medical no-photo hero and the medical in-place reader. "▶ Stories" is kept.
  - Sections read in the template order: At a glance, Rankings, Admission & Cut-offs, Courses & Departments,
    Placements, Facilities, Campus life, Research & innovation, Fees, Updates, Contact.
  - Fees shows only official figures. Where there are none (IIT Delhi, BITS), the section is not shown.
- **f) JoSAA deep links**:
  - Each cut-off row and the hero cut-off chip carry `{exam, college, branch, category, close}` from Rank's own rows
    (`cutoffs._exam_rows`).
  - A tap opens `/rank?tool=cutoff&exam=…&college=…&branch=…&category=…` (the p39b hand-over plus branch and category).
  - In Rank:
    - JEE Main Cut off sets the category (gender-neutral, Other State) and puts that branch first (`cut-row-focus`).
    - JEE Adv sets the category after the saved details are read (this fixed a stale-category bug found in the
      check) and puts the branch first (`xcut-row-focus`).
    - BITSAT puts its branch first.
- **g) Import**: `python -m features.colleges.eng_v2 apply` writes one new version of each section for the 5 pilots
  (`file: phase56_eng_v2`, `data.v2e`). It builds from the newest non-v2 version, so a re-run never reads its own
  output. Quick facts (Compare) are kept from the source sections.

## Results (Q-534..541)
| Q | Must / Plan | Result |
|---|---|---|
| Q-534 verified quotes | 0 | **0** violations. The verifier re-run from cache passed all 293 kept facts (IITB 33, IITD 57, NITT 76, BITS 43, VIT 84). 111 facts were dropped by the verifier (quote not on page, value not in quote, > 40 characters, adjective, number missing) |
| Q-535 facility segments | ≥ 6 / 8 | median **7**: IITB 3, IITD 7, NITT 9, BITS 8, VIT 7. Plan not met. IITB is source-limited: its library and hospital sites fail TLS and its pages are script-built |
| Q-536 sections | ≥ 9 / 10 | median **10**: IITB 11, NITT 11, IITD 10 (no official fee), BITS 10 (no official fee), VIT 10 (no Rank / JoSAA data) |
| Q-537 checklist | 0 | **0**: `proof/checklist56.py` checks the hero, segment icon/title/chips/source, claim labels, the 10-tile grid, row links, raw labels / placeholders / adjectives |
| Q-538 hand-checked facts | 0 wrong | 30 random facts (`phase56/proof_handcheck_sample.txt`): **30/30** value + quote are on the linked page. Two meaning notes: "Yoga" under Sports is an activity, and "CECASE" under Departments is a centre listed on the departments page |
| Q-539 deep links | 0 | **0** mismatches. After the fix, 9/9 rows across IITD (4 categories), IITB (2) and NITT (3) opened Rank on the same branch, category and number. Earlier run: IITB ×2, NITT ×2, BITS, and the IITD hero chip (CSE Open 128). VIT has no JoSAA rows |
| Q-540 fit | 0 | **0** failing tabs: qa.py on the 5 pilots in both modes (in-place and story), 4 variants each (340/390 × light/navy). Admission lists were cut to 4 rows (3 when the names are long) and the list note was removed to fit 340×720 |
| Q-541 speed | in-place p95 ≤ 150 / 100 | in-place open p95 **59 ms** (p50 40, n 52). Cold tap → hero median **303 ms** (4× CPU + Fast 3G). First section cold median 1,099 ms (same as before) |
| Q-542 owner rating | ≥ 80 | owner (human), pending |

**Cost (ledger, kind extract, phase 56):**

| College | Ledger total | AI calls |
|---|---|---|
| IIT Bombay | $0.039 | 21 |
| IIT Delhi | $0.058 | 23 |
| NIT Trichy | $0.077 | 31 |
| BITS Pilani | $0.082 | 43 |
| VIT Vellore | $0.082 | 35 |

These totals cover all 5 tuning runs while the recipe was being set. One run of the final recipe costs about $0.01–0.02 per college. The hard cap ($0.50) was never reached; the plan target ($0.05) was passed on the cumulative tuning total for 3 of the 5.

**Non-pilot diff = 0**: the API snapshot against the Phase 55 snapshot covered 993 comparable non-pilot college-sections + both indexes, with 0 changes. The suite test `test_non_pilots_unchanged` confirms: no `eng`, no v2 data, and ORDER is unchanged for other colleges.

Other checks: `tsc` 0, eslint 0. Backend suite at nice: **645 passed, 40 skipped, 1 failed → fixed**. `test_phase51_medical::test_engineering_no_medical_parts` pinned IIT Delhi's Updates as "coming soon"; IIT Delhi is now a pilot with published Updates, so the test now checks a non-pilot (IIT Madras), and IIT Delhi still has no medical parts. Re-run of the affected files (51 medical, 56, 43c release double-load, 55 no-photos): 44 passed. Release r-8efc3baa32ed2614 + double-load passed.

## Files
- Backend:
  - new `features/colleges/research/site_facts.py`, `features/colleges/eng_v2.py`, `data/colleges/templates/engineering_copy.json`
  - `data/colleges/eng_v2/*.json` (facts + pages + dropped + cost) and `_extract_cache.json`
  - changed `router.py` (v2 title, pilot order, `eng` hero) and `v3.py` (quick facts of v2 sections)
  - new test `tests/test_phase56_eng_v2.py`
- App:
  - new `viewer/Segments.tsx`
  - changed `viewer/TabView.tsx`, `viewer/tabs.ts`, `viewer/fields.ts`, `api.ts` (`eng`, `cutLink`), `CollegePage.tsx`
    (engineering in-place), `medical/MedicalTop.tsx` (cut-off chip), `medical/InPlace.tsx` (segment preview),
    `icons/Icon.tsx`
  - Rank: `app/(tabs)/rank.tsx`, `jl/rank/Cutoff.tsx`, `CutoffList.tsx`, `XLists.tsx`
- Proof: `phase56/proof/` (checklist56.py/.json, snap56.py + snap_now.json, inplace56.mjs, timings56.mjs, qa_inplace/,
  qa_story/), `phase56/proof_handcheck_sample.txt`.

## Retest fixes (iteration_77, 9/10)
1. **Compare regression (high), fixed.** `storyData()` in `CollegePage.tsx` reads a v2 section's quick facts first:
   NIRF items, Established, median, tuition. The import keeps the old layout's quick facts, and `median_lpa` now comes
   from the NIRF median the hero shows. Without v2 data it falls back to the old layout. `CompareScreen` reads through
   the same helper.
   - Browser check, NIT Trichy | IIT Bombay | IIT Madras (non-pilot):
     - NIRF #9 · 2025 | #3 · 2025 | #1 · 2025
     - Established 1964 | 1958 | 1959
     - Median 14.3 | 19.6 LPA | —
     - Fees ₹1,25,000 | ₹2,00,000 | Not available
   - IIT Madras shows "—" for Median, as before. BITS has no founding year in its pre-v2 sources, so it showed "—"
     before too. Tests: `test_compare_quick_facts_kept`.
2. **Classification, fixed by code rules** (`site_facts.refile`, applied before the verifier):
   - A centre, lab, facility or cell never lands in Departments; it goes to Labs & centres. CECASE now shows in Labs &
     centres.
   - A bare acronym is not a department name. VIT's academic block names (MB, GDN, SJT…) were wrongly filed as
     departments; they are now dropped.
   - Wellness (yoga, meditation, counselling…) never lands in Sports; it goes to Health. Yoga now shows in IITB Health.
   - The schema descriptions say the same thing.
   - Tests: `test_schema_rules_refile`, `test_no_centre_in_departments_no_wellness_in_sports`.
   - Also: a chip no longer repeats its label ("Books: 1,40,166 Books" → "1,40,166 Books").
3. **Pager drag on web, fixed.** The in-place card's pager takes a horizontal mouse or finger drag on web (PanResponder,
   web only). Native keeps the FlatList's own paging swipe, and the dots stay in sync.
   - Browser check (mouse): drag left → Hostels, left → Library, right → Hostels, dot 3 → Sports, right → Library.
4. **Cost discipline.** Both caches are per URL and page-text hash, so a re-run costs $0:
   - page fetches (`research/net.py` cache, per URL),
   - model answers (`_extract_cache.json`, keyed by model + college + URL + text part; it now stores each answer's cost).
   - `SITE_FACTS_CACHE=<empty file>` gives a clean run.

   **One clean run per college:**

   | College | Cost | AI calls |
   |---|---|---|
   | IIT Bombay | $0.0155 | 10 |
   | IIT Delhi | $0.0180 | 10 |
   | NIT Trichy | $0.0388 | 15 |
   | BITS Pilani | $0.0319 | 19 |
   | VIT Vellore | $0.0277 | 15 |

   All are at or under the $0.05 target; the mean is $0.026. The re-run right after cost **$0 / 0 calls** for all 5
   (`test_rerun_costs_nothing`).

After the fixes:
- Q-535 facility segments median 7 (IITB 5, IITD 7, NITT 8, BITS 8, VIT 6).
- Q-536 median 10.
- Q-537 0.
- Verifier re-check 0 failing.
- Release **r-dfd46d232fda65c1**.
- Re-checks after the fixes:
  - qa.py on the 5 pilots, both modes × 4 variants: **0** failing tabs.
  - Backend suite at nice: **659 passed, 40 skipped, 0 failed**.
  - `tsc` / eslint: 0.
