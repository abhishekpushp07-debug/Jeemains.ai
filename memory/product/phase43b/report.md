# Phase 43b: report (5-college pilot, LIVE IN PREVIEW) — 14 Dec 2026

Pilot: IIT Bombay (eng #3), NIT Tiruchirappalli (eng #9 → nit-trichy), VIT Vellore (eng #16), AIIMS New Delhi (med #1),
Madras Medical College, Chennai (med #16). No AI anywhere ($0). Preview DB only.

Before anything was written: API snapshot `proof/before_43b.jsonl.gz` (383 colleges, both indexes) and a raw copy of
the two matched pilot colleges' DB documents `proof/db_before_43b.json` (2 colleges, 19 sections, 44 images).

## Pocket a: official types (`data/colleges/types_official.json`, `research/official.py`)
- Each entry = type + the official page that states it + the exact words (quote). `official check` re-reads the page
  through research.net (robots, polite, cached) and uses the type only when the quote is in its text. The engine reads it
  before Wikidata (REQ-1066); no entry / not verified → still held "type unknown" (REQ-1067).
- VIT Vellore → **Deemed** ("Deemed to be University"): UGC's list of Deemed to be Universities,
  https://deemed.ugc.ac.in/Home/ListOfDeemedToBeUniversity ("Vellore Institute of Technology Katpadi Thiruvalam Road,
  Vellore 632 014 … 19-06-2001 http://www.vit.ac.in"). VERIFIED.
- Madras Medical College → **Govt Medical** ("Government"): Tamil Nadu Directorate of Medical Education,
  https://www.tnhealth.org/tngovin/dme/dme.php ("Govt Madras Medical College - Chennai"). VERIFIED.
- AIIMS New Delhi needs no entry (type from its official name, AIIMS). IIT Bombay / NIT Trichy: our base list.
- Shown in the app: About → "At a glance" gets a **Type** tile whose source is that official page.
- Found on the way: Wikidata places VIT (Q3298919) in **Chennai** (P131), so the 43a name + city rule found no item.
  New, narrow rule: when no item of the name is in the city, the ONE item of the exact name whose own official website
  (P856) equals the website the official UGC list gives (vit.ac.in) is the college (`wikidata.find(..., site=)`).
  VIT now gets its Wikidata facts and its Official website. Tried and not used: vit.ac.in/about-vit (no "deemed" words),
  a TN health budget PDF on cms.tn.gov.in (network timeout, not retried around).

## Pocket b: official fee documents (`data/colleges/fee_sources.json`)
One document per college, every amount with its quote; `official.fee_for` re-reads the document and refuses the fee if
any quote is missing or any amount is not in its own quote. Never an aggregator (blocked by name, test). All 5 VERIFIED:

| College | Document (official host) | Year | Headline | Rows |
|---|---|---|---|---|
| IIT Bombay | acad.iitb.ac.in UG new entrants' fee circular (PDF) | 2025-26 | Tuition ₹1 lakh / semester | 3 |
| NIT Trichy | nitt.edu Institute Fee Section, B.Tech. 2025 batch (PDF) | 2025-26 | Tuition ₹62,500 / semester | 3 |
| VIT Vellore | vit.ac.in/admission/ug/fee-structure (page) | 2026-27 | — | 5 (Group A / B, cat. 1 / 5, deposit) |
| AIIMS New Delhi | docs.aiimsexams.ac.in MBBS prospectus 2022 (PDF) | 2022 | Tuition ₹1,350 | 2 |
| Madras Medical College | tnmedicalselection.net TN MBBS/BDS prospectus 2025-26 (PDF; Selection Committee, DME, Govt of TN) | 2025-26 | Tuition ₹6,000 / year | 3 |

- Amounts are stored as {"inr": n}; the viewer shows the headline in lakh style (₹1 lakh) and rows as ₹1,07,750.
- AIIMS: the newest MBBS prospectus with a fee table readable as text is 2022 (shown as "Academic year 2022").
- Dry runs after a + b: all 5 pass the v3 checker (every section ok), 0 values without a source (60 / 58 / 41 / 39 / 33),
  VIT and MMC no longer held. Never-downgrade: IIT Bombay and NIT Trichy keep their earlier Courses and Fees (richer).

## Pocket c: the 5 imports (preview DB, new versions, `pocket <list> <n>` = import + qa.py)
One college a run, in list order of the CTO brief; qa.py (numbers only, 340×720 + 390×844, light + navy) after each.

| College | action | sections published / kept | tabs | qa failing (4 variants) | values (no source) | photos | fees | AI $ | seconds (qa) |
|---|---|---|---|---|---|---|---|---|---|
| IIT Bombay | matched | 7 / 2 (Courses, Fees: earlier richer) | 29 | 0 / 0 / 0 / 0 | 60 (0) | 4 | earlier v1 Fees kept | 0.00 | 123 (90) |
| NIT Trichy | matched | 7 / 2 (Courses, Fees: earlier richer) | 25 | 0 / 0 / 0 / 0 | 58 (0) | 2 | earlier v1 Fees kept | 0.00 | 100 (81) |
| VIT Vellore | created | 8 / 0 | 18 | 0 / 0 / 0 / 0 | 41 (0) | 4 | yes (2026-27) | 0.00 | 94 (61) |
| AIIMS New Delhi | created | 8 / 0 | 19 | 0 / 0 / 0 / 0 | 39 (0) | 4 | yes (2022) | 0.00 | 96 (63) |
| Madras Medical College | created | 8 / 0 | 15 | 0 / 0 / 0 / 0 | 33 (0) | 1 | yes (2025-26) | 0.00 | 85 (56) |

- IIT Bombay's Contact imported: its cover's Contact stub now carries `website: https://www.iitb.ac.in` (the Official
  website chip). Photos went through the picture pipeline (licence re-check → thumb / mid / full WebP + blur → object
  storage, credit kept; a file already stored under the same SHA is reused, never hot-linked).
- NIT Trichy updated in place (no second NIT Tiruchirappalli: the index's only other "Tiruchirappalli" is IIIT Trichy).

## Pocket d: search + Colleges home
- Aliases (router.py): VIT → "vit", "vitvellore" (only the Vellore campus has it); Madras Medical College → "mmc",
  "mmcchennai" (+ its own initials); AIIMS New Delhi already had "aiimsdelhi" / "aiimsnewdelhi" / "aiims". "Madras
  Medical College" matches by name.
- List order (REQ-1073): `list_order` now also takes a list's "new" entry once a college exists under the list's own id
  (only the 3 pilot imports today): VIT `list_pos` 16 (engineering), AIIMS 1 and MMC 16 (medical).
- Index: engineering 383 rows (382 + VIT), medical 3 (test-medical + AIIMS + MMC).

## Pocket e: rollback + re-import on IIT Bombay (`proof/rollback_43b.py` → rollback_43b.json)
- rollback one version → the page equals the previous live version (the first pilot import) **true**;
- rollback `--to 0` → the plain page equals the page before 43b (before_43b.jsonl.gz) **exactly: true**;
- re-import → the page equals the pilot page **true** (only the sections' version numbers / dates move up);
- every version still listed **true** (nothing deleted). Exit 0. (The first attempt of the script crashed after its
  rollback + re-import on a second event loop for the version list; the version list now reads Mongo directly and the
  whole proof was run again from the live pilot page.)

## Pocket f: speed + payload + offline (`proof/coldopen_43b.py`, numbers only, no screenshots)
Tap on the Colleges-home Top-rail card → cover rendered (Dream button visible); 4× CPU slowdown + Fast 3G (DevTools
preset 562.5 ms / 1.44 Mbps / 675 kbps), each run in a fresh browser context (empty cache), 390×844 mobile.

| Build | IIT Bombay (3 runs, ms) | AIIMS New Delhi (3 runs, ms) | max | Q-422 (≤ 1500) |
|---|---|---|---|---|
| Production web export (`expo export -p web`, served locally) | 1098 / 1210 / 1161 | 1098 / 1117 / 1116 | **1210** | **pass** |
| Expo dev server (the preview's dev bundle, dev-mode React) | 1576 / 1581 / 1624 | 1660 / 1474 / 1446 | 1660 | over (dev build) |

- Plan ≤ 800 ms not reached (one Fast-3G round trip for the cover alone is ~560 ms + the slowed render): 43c speed gate.
- Q-423 cover payload, gzip KB: IIT Bombay 1.83, NIT Trichy 1.75, VIT 1.13, AIIMS 1.29, MMC 1.15 (max **1.83**, Must ≤ 8, Plan ≤ 4).
- Offline reopen (back, internet off, tap again): the cover shows **6 / 6** runs.

## Pocket g: pilot report over the LIVE preview data (`proof/pilot_43b.py` → pilot_43b.json)

| College | sections live | with real facts (Q-420) | viewer tabs (qa.py) | sourced facts | photos (campus) | fees found | AI $ | seconds (engine + qa) |
|---|---|---|---|---|---|---|---|---|
| IIT Bombay | 10 | **10** (≥ 7) | 29 | 72 | 4 (+3 in kept v1 sections) | y (earlier v1 Fees kept) | 0.00 | 123 (34 + 90) |
| NIT Trichy | 10 | **10** (≥ 7) | 25 | 67 | 2 (+3) | y (earlier v1 Fees kept) | 0.00 | 100 (19 + 81) |
| VIT Vellore | 8 | **8** (≥ 6) | 18 | 45 | 4 | y (vit.ac.in, 2026-27) | 0.00 | 94 (33 + 61) |
| AIIMS New Delhi | 8 | **8** (≥ 6) | 17 | 41 | 2 | y (prospectus 2022) | 0.00 | 96 (34 + 63) |
| Madras Medical College | 8 | **8** (≥ 6) | 15 | 34 | 1 | y (TN prospectus 2025-26) | 0.00 | 85 (29 + 56) |

- **Q-418** published values without a source URL across the 5: **0**. **Q-421** AI $: **0.00** each (ledger: 0 calls).
- **Q-419** failing tabs (fit + contrast, 340×720 + 390×844, light + navy): **0** for all 5 (AIIMS re-run after the
  photo fix below: 17 tabs × 4, 0).
- **Q-424** photos: 0 under 720 px served (all stored 1080 / 720 / thumb), 0 tall / stretched, max 1 per named sub-place
  (IIT Bombay 1 hostel; NIT Trichy library + clock tower; MMC its hospital), 0 of another campus (VIT: 1 "another city"
  file skipped). **Found and fixed:** AIIMS's first import took 2 Commons *search* hits that are not the campus
  ("Delhi Haat INA RAPIDX-RRTS station", "Rangoli1"). New rule in `commons.pick`: a search hit must name the college in
  its own title (full name, the short name, or its acronym + city); test added. AIIMS Campus re-imported (2 photos: its
  Ward Block and the new OPD building) as a new version; never-downgrade does not protect a wrong photo (that one import
  ran without `keep_richer`, Campus only changed; the old version is kept).
- Official website on every section (REQ-1071): iitb.ac.in, nitt.edu, vit.ac.in, aiims.edu, mmc.tn.gov.in.

## Pocket h: regression (in progress)
- **Q-425 API diff** (`proof/api_diff_43b.py`): 381 / 381 non-pilot plain pages EXACTLY equal to before; both indexes:
  0 non-pilot rows changed, 0 gone, new rows = the 3 pilot colleges only. **0.** (First run found 1: Vemana Institute of
  Technology lost its own initials "vit" when VIT got it. Fixed: VIT's "vit" is a SHARED form (router.SHARED), Vemana
  keeps it, and search puts the 200-list college first when two colleges match one short form exactly (search.ts
  tie-break by list_pos, only at an exact match). search.test.mjs + test_phase32_search: 8 + 3 pass.)
- Tests: 43b official (7), 43a engine (16), 42b / 42c: pass. Two index-count tests updated to 383 rows / 71 list_pos.
- tsc + eslint (src/colleges, app/colleges, XTools.tsx): clean.

## After the first pilot test (testing agent, /app/test_reports/iteration_58.json): 8 findings, all fixed
The 4 saved checks passed. Found and fixed (each re-imported as a new version, qa.py 0 failing × 4 after):
1. **MMC All-India "Open" closing rank was 293,085** (a PwD candidate): the MCC PDF wraps "Open / PwD" onto the next
   line and the reader took "PwD" as part of the institute's name. `research/mcc.py` now gives a wrapped PwD to the
   category column it sits under. MMC: **Open 695** (14 seats), Open-PwD 293,085 apart. Test added.
2. **"Not available" next to alumni / founder names** (list rows that have no value): `viewer/fields.ts` (and v3.py's
   mirror) no longer invent a value for a row without one.
3. **"Established 1,958"**: the engine stores the year as text ("1958").
4. **VIT's NIRF badge #11 (2023) instead of #16 (2025)**: the index now takes the newest year's NIRF row
   (`router.build_index`); 0 non-pilot rows changed.
5. **NIT Trichy: the same photo ("Old library") in Campus and Campus Life**: the photo picker now skips any Commons
   file the college already shows live in another section (`pocket._live_files`). NIT Trichy has no other free files,
   so its Campus went back to before 43b (**"coming soon"**; `importer --rollback nit-trichy --to 0 --story campus`, a
   new one-section rollback). IIT Bombay had the same overlap (its 4 picks were also in its v1 sections): its Campus now
   shows 4 other files of its Commons category (`--replace=campus`, a deliberate one-section replace).
6. **VIT "UCES.jpg" (an event photo)**: a title that is only a code, or names an object / event (circuit, workshop,
   exhibition, volunteers, racing …), is not a campus place. VIT Campus: hostel blocks, MBA Block, Food place, main view.
7. **Pilot photos stored under the TEST college's folder** (the pipeline reused another college's copy of the same
   bytes): reuse is now only within the same college; `proof/rehome_43b.py` copied the 5 records into the pilots' own
   folders (old objects kept, `rehomed_from` noted): 0 left elsewhere.
8. **Repeated Admission tab title**: a second tab of the same category says "(contd.)".

Numbers after the fixes (`pilot_43b.py`, `api_diff_43b.py`, `coldopen_43b.py --web` on a fresh export, rollback_43b.py).
"viewer tabs" = the tabs qa.py walks in the app (a kept v1 section shows several); pilot_43b.py's "tabs" counts stored v3
tabs + 1 per kept v1 section (25 / 20 / 17 / 16 / 14). "campus photos" = the Campus story; pilot_43b.py's "photos" counts
every live section's pictures (IIT Bombay 7, NIT Trichy 3 incl. the v1 sections). Retest: iteration_59, 8 / 8 fixed.

| College | sections live | with real facts | viewer tabs | sourced facts | campus photos | fees | AI $ |
|---|---|---|---|---|---|---|---|
| IIT Bombay | 10 | 10 | 29 | 72 | 4 | y (v1 kept) | 0 |
| NIT Trichy | 9 | 9 | 23 | 65 | 0 (coming soon) | y (v1 kept) | 0 |
| VIT Vellore | 8 | 8 | 18 | 45 | 4 | y | 0 |
| AIIMS New Delhi | 8 | 8 | 17 | 41 | 2 | y | 0 |
| Madras Medical College | 8 | 8 | 15 | 35 | 1 | y | 0 |

- Q-418 **0** · Q-419 **0** failing (4 variants each) · Q-420 10 / 9 / 8 / 8 / 8 · Q-421 **$0** · Q-422 cold open on the
  production export **1074–1193 ms** (max 1193; offline reopen 6 / 6) · Q-423 max **1.84 KB** gzip · Q-424 **0**
  problems · Q-425 **0** non-pilot changes (381 / 381 pages equal; index: only the 3 new pilot rows).
- Rollback proof re-run on the current page: one version back for every section **true**, `--to 0` equals before 43b
  **exactly true**, re-import equals the pilot page **true**, every version kept **true**.

## OPEN (for 43c / the owner)
1. Q-422 Plan ≤ 800 ms not reached (1193 ms on the production export; ~1.6 s on the dev-server preview): 43c speed gate.
2. AIIMS fee: the newest MBBS prospectus with a readable fee table is 2022 (shown as "Academic year 2022").
3. NIT Trichy Campus is "coming soon": every free Commons file of NIT Trichy is already used in its other sections.
4. IIT Bombay's Campus photos are weaker than before (its best files are in its v1 sections); an owner photo set would help.
5. 43c fixture removal must not delete storage objects of TEST colleges blindly: pilot records once pointed into
   test-max's folder (`rehomed_from`); today 0 live pilot records do.
6. From 43a: 9 colleges "type unknown" (beyond the pilot), 14 "needs match".

## Pocket h (done) + i
- Full backend suite: **537 passed, 2 skipped** (13 min). 4 earlier tests updated to the pilot (index 383 rows / 71
  list_pos; medical index has the 2 pilots; 39a "lost nothing" exempts the 2 matched pilots, which are new versions by
  design; 42c list order counts a "new" entry once its college exists).
- Saved checks (testing agent, iteration_58 + 59): p39b-compare-cutoff-rank, p32-dream-set-change-remove,
  p42-search-iitb-home-scroll, p43a-official-site-chip **all pass**. tsc + eslint clean; tabs.test.ts + search.test.mjs pass;
  /api/openapi.json 200; requirements.txt / yarn.lock / package.json untouched; mobile → frontend symlink kept.
- HANDOFF.md sections 3 and 4 updated.
