# Phase 44: report (engineering colleges 1–25, the first real batch, live in PREVIEW) — 14 Dec 2026

## Pocket 0: Compare "Established"
`quickFacts` (CollegePage.tsx, used by Compare) read the year only from a v1 About's cards; a v3 About (the engine's)
keeps it in its tabs as {label, value}. It now also reads the newest published v3 About tab facts ("Established" /
"Founded"), same look. NIT Trichy: 1964 (checked by the testing agent, pocket 6).

## Pocket 1: official types in bulk (`proof/types_bulk_44.py`)
Two official UGC documents, one cached download each (research.net): the consolidated list of all universities (PDF,
ugc.gov.in, each line "n. name, address year (category university)") and UGC's Deemed-to-be-University list. A college
gets a type only when ONE line names it AND its city; the quote stored = that line. `official check`: 18 / 18 OK.
AICTE (affiliated colleges) and NMC lists are online searches, not documents: not used.

| Held before | Now | Type (source line) |
|---|---|---|
| 43a 1-25: SRM (#14), Anna University (#20), SOA (#22) | **typed** | Deemed (UGC deemed list) / State Govt / Deemed |
| 43a 1-25: Jamia Millia Islamia (#24) | held | UGC: "(central university)"; engineering types have no Central University (owner decision) |
| 43b: VIT, MMC | typed in 43b | Deemed / Government |
| 43a medical: PGIMER, D.Y. Patil (#160), B.S.A. (#70) | held (medical batch, not in this phase) | — |
| 43c 26-50: Thapar, Kalasalingam, KL, IIIT Hyderabad, SASTRA, ICT Mumbai, Saveetha, Symbiosis | **typed** | Deemed (UGC consolidated list / deemed list) |
| 43c 26-50: AMU (#34) | held | UGC: central university (no engineering type) |
| 43c 26-50: Amity Noida (#37) | held | no UGC line names Amity with Noida / Gautam Budh Nagar |
| 43c 26-50: SSN (#47) | held | an affiliated college (Anna University): not on UGC's university lists; AICTE is an online search |

**13 of the 20 held are unheld** (5 of the 9 + 8 of the 11); 7 stay held with the reason.

## Pocket 2: fees
No new official fee document was added in this phase: IIT / NIT group notices sit on education.gov.in (refuses our
fetcher, 43a) and each institute's own notice needs a per-college look-up. Colleges without an entry in
fee_sources.json show "Not available" + the Official website link (the 43a rule). The 43b documents (IIT Bombay, NIT
Trichy, VIT) stay.

## Pocket 3: the import
API snapshot first: `proof/before_44.jsonl.gz` (386 colleges + both indexes). Then
`pocket engineering_top200 1-25` (real) in the background, one college at a time, qa.py after each.

## Pockets 0–5 results (2026-12-14)

**Pocket 0 – Compare "Established".** `quickFacts` (src/colleges/CollegePage.tsx) now also reads the v3 About tab facts when the v1 cards have none. Same look; NIT Trichy → 1964 (lazy cover stub already carried it; the full v3 page did not).

**Pocket 1 – bulk official types** (`proof/types_bulk_44.py`, one cached download each: UGC consolidated list of universities PDF + UGC deemed list; quote = the matching line, name + city rule). 11 new entries in types_official.json, `official check` = all OK.
- Unheld: 1–25: SRM (Deemed), Anna University (State Govt), SOA (Deemed). 26–50: Thapar, Kalasalingam, KL, IIIT Hyderabad, SASTRA, ICT Mumbai, Saveetha, Symbiosis (all Deemed). With VIT + MMC (43b) → **13 of the 9 + 11 held are now unheld**.
- Still held: Jamia Millia Islamia + AMU (UGC says *Central University*; the engineering type list has no such type → owner decision, not mapped to GFTI), Amity Noida (not found in the UGC list text), SSN (affiliated college; AICTE/NMC lists are dynamic dashboards, no cacheable document), PGIMER / D.Y. Patil / B.S.A. (medical, left for the medical batch).

**Pocket 2 – fees.** No new fee_sources.json entries. SOA's own IQAC page (iqac.soa.ac.in/fee-structure) lists B.Tech fees but states no academic year → not used (the engine needs the year; we do not guess). Everything else: "Not available" + Official website (unchanged 43b rule).

**Pocket 3 – real import** `pocket engineering_top200 1-25`: done 24, held 1 (Jamia: type), failed 0, AI calls 0, $0.00, 2,323 s. Pilots IIT Bombay / NIT Trichy / VIT kept (10 / 9 / 8 sections, index rows identical) → same-or-richer.

**Pocket 4 – QA.** qa.py 4 variants on all 24: first pass IIT Delhi + IIT Roorkee failed 1 tab each (contrast 4.18 / 4.37 of the "Official website" chip on a bright photo). Fix: the chip on photos uses the solid panel fill (TabView.tsx, the Official-website link only). Re-run: 0 failing in 4 variants. Search: IITD, IIT Madras, IITM, IIT KGP, NIT Surathkal, NITK, IITB, IITK, IITR, IITH, NITR, IIT ISM, SRM, SOA, Anna University, Amrita all find the right college first (SHARED aliases added: srm/srmist, soa). Top rail = NIRF 1–25 in order (Jamia #24 absent).
Photos: 21 colleges with 2–7 photos, automated photo problems 0; no free Commons photo passed for NIT Surathkal and SOA (photo tabs show the existing no-photo fallback).

**Pocket 5 – release** r-8afbc710aa4c88aa (re-exported after the SOA name fix below; first export r-ee4f4ee37274b82f): 386 colleges, 274 versions, test colleges left out, 0 keys in test folders, `release check` ok. Scratch double-load (`proof/dryrun_44.json`): counts = manifest, live equal, 0 missing keys (342 checked), second load "already applied", 0 changed; never-downgrade, tamper refusal, missing-key report and production 404 for test colleges re-proved.

**API diff** (`proof/api_diff_44.json`): 366/366 non-batch colleges identical, index non-batch rows changed 0, 4 new batch rows.

| Q | Result | Must |
|---|---|---|
| Q-434 values without a source | 0 | 0 |
| Q-435 failing tabs | 0 (after the chip fix) | 0 |
| Q-436 live sections with real facts | min 5 (SOA), median 8 | ≥6 each — **missed for SOA** (no Wikidata item → no Established/Contact/photos; fee page undated) |
| Q-437 imported | 24 / 25 | ≥18 (plan ≥23) |
| Q-438 $/college | 0.00 | ≤0.50 |
| Q-439 photo problems | 0 (automated) | 0 |
| Q-440 non-batch changed | 0 | 0 |

**Pocket 6 – regression.** Independent tester `/app/test_reports/iteration_61.json`: 6/6 pass (Compare NIT Trichy 1964 / IIT Bombay 1958, search IITD / NIT Surathkal / SRM / SOA, IIT Delhi Official-website chip + tab taps, SOA no-photo fallback, p39b-compare-cutoff-rank, index 387 + health preview + openapi 200). A first, broader tester run timed out without a report. Cosmetic finding fixed: SOA's NIRF name had backticks ("Siksha `O` Anusandhan", monogram "S`") → name/short set to "Siksha ‘O’ Anusandhan" (list + college row, display only) and `monogram` ignores quote marks (→ "SO"); release re-exported, scratch double-load again 0 changes.
Backend college suites (39a … 43c, 14 files): 151 passed, 2 skipped — after updating 3 expectations for the batch by design (index 383 → 387 rows, 71 → 75 list rows, imported colleges excluded from the 39a "lost nothing" snapshot compare). tsc + eslint clean, /api/openapi.json 200, API diff 366/366 non-batch identical.

## CTO decisions applied (2026-12-14)
- **Accepted exception (CTO):** a college with no Wikidata item may go live with ≥5 sourced sections. SOA stays live with 5 (nothing fake, fits).
- **Type "Central University"** added to the engineering type set (v2.py, base.py, check.py, Colleges home type sheet; medical already had it). Jamia entry in types_official.json: UGC consolidated list PDF, quote "1055. jamia mallia islamia university, maulana mohammad ali jauhar marg, 1988 jamia nagar, okhla, new delhi-110 025 (central university)" (UGC's own spelling), `official check` OK. AMU left for its own batch position.
- **Jamia imported** through the normal pocket (`pocket engineering_top200 24`): 8 live sections, 7 with facts, 44 sourced facts, 4 photos, 0 without source, qa.py 0 failing / 4 variants, $0, 104.8 s. → Q-437 **25 / 25**.
- API diff after Jamia: 366/366 non-batch identical, index non-batch changed 0, engineering index 388 rows.
- **Release r-2962e2d985df8a27**: 387 colleges, 282 versions, 0 test colleges, 0 keys in test folders, check ok. Scratch double-load: counts = manifest, live equal, 0 missing keys (354 checked), second load "already applied", 0 changed.
- **Full backend suite: 560 passed, 2 skipped** (one tester-written count 387 → 388 updated; first run 1 failed / 559 passed on that count only).
- Saved checks (independent tester iteration_62): p32-dream-set-change-remove, p42-search-iitb-home-scroll, p43a-official-site-chip, p39b-compare-cutoff-rank **4/4 pass**; Jamia page / search / Central University filter pass. tsc + eslint clean, /api/openapi.json 200.

| Q | Final |
|---|---|
| Q-434 | 0 |
| Q-435 | 0 |
| Q-436 | min 5 (SOA, accepted exception), median 8 |
| Q-437 | 25 / 25 |
| Q-438 | $0.00 |
| Q-439 | 0 |
| Q-440 | 0 |

## Independent test iteration_58 (14 / 3, 2 bugs) — fixes (2026-12-14)

**BUG 1 – Official website chip missing on 6 colleges.** Cause: those colleges' Wikidata items were not matched (city rule), so the engine's Contact had no website, and `batch_44.py` hard-coded `website_on_every_section: true`. Fixes:
- Flag now computed from live data (`website_on_every_section` = the live Contact names the site; `sections_with_chip`). Before the fix it listed the 6 truthfully.
- New `data/colleges/sites_official.json` built by `proof/sites_44.py` (order: Wikidata P856 of the only item whose label / alias is the college's list name or short name → the UGC list row; own domain .ac.in / .edu.in / .edu only). `research/official.py site_entry()` re-checks every entry at draft time (P856 still says it / the quote is in the official text); `engine.py` uses it for Contact + "Not available" fee links when Wikidata gave none. Contact's source is the official source.
- Scan of ALL live engine colleges (28 with content): 21 had a site, 7 found, **0 held**: IIT Kanpur iitk.ac.in, IIT BHU iitbhu.ac.in, NIT Rourkela nitrkl.ac.in, BITS Pilani bits-pilani.ac.in, SRM srmist.edu.in (all Wikidata P856), SOA soauniversity.ac.in (UGC deemed list row), RVCE rvce.edu.in (older v1 sample, entry ready, no chip until it is an engine import).
- SOA now also has Contact → 6 sections with facts (Q-436 Must met without the exception).

**BUG 2 – photo quality.** `research/commons.py` tightened for every college:
- other campuses of the brand: title **and categories** naming another list city, a branch place (Goa, Dubai, Hyderabad, Bhopal, Amaravati, Chennai, Bengaluru, Kochi …) or "<X> campus" with X not this college's city / name → `another_city`;
- `panorama_or_low`: aspect > 2:1 or source height < 700 px (or unknown);
- `event_people_animal`: celebration / anniversary / sprint / workshop / conference / meetup / seminar / audience / backdrop / voxpop / fever / screening / selfie / group photo / Wikipedia / Wikimedia / Debian / open source / hackathon / fest names (Techfest, Techkriti, Tathva …) / racing / exhibitions / pro show / "'24"-style editions / temporary campus / animals / flowers / ponds / food — on title + categories;
- `no_subject`: a bare title that names neither the college, a place word nor a campus subject ("Thomas smith");
- a town's church / temple not named as the college's → `not_a_place`; campus subjects (building, campus, library, aerial, block, department, gate, hall …) ranked first; hostels still 1 max; caption = the cleaned file title.
- Safety: a Commons outage or an empty answer (nothing fetched) never replaces / withdraws live photos (`pocket.py`); a replaced section the new draft no longer has is set not-live (versions kept, `importer.py`). Found the hard way: in the first re-run AIIMS got an empty Commons answer and its campus was withdrawn → guard added, AIIMS re-run → 2 photos back.
- NIT Trichy (pilot): its only candidates (Old library, Clock Tower) are already live in its older v1 Campus Life → campus = honest no-photo fallback. The v1 "Orion block" picture (957×350 panorama, v1 fees slot shown in NIT Trichy's older v1 Campus Life) is NOT engine-picked; withdrawing it broke the v1 sample invariant (33 slots, test_phase31b), so it was restored → **1 photo problem left, owner decision** (re-pick NIT Trichy's v1 slots, or an engine Campus Life for it).
- Re-picked with `pocket … --replace=campus` for the 25 + 2 medical pilots (IIT Bombay / NIT Trichy / VIT are in the 25). **76 live campus photos on 27 colleges**; no-photo fallback: NIT Trichy, SOA. Rejected over the 27 (read-only `proof/photos_44.py`, `photos_44.json`): portrait 119, event/people/animal 113, unsafe 45, panorama/low 45, no_subject 40, near-duplicate 33, another campus/city 19, same sub-place 15, search not named 11, not a place 2, scan 1.

| college | live campus photos | rejected by reason (research rules + picker) |
|---|---|---|
| iit-madras | 4 | portrait_shape 3, panorama_or_low 1, same_sub_place 1 |
| iit-delhi | 4 | portrait_shape 8, event_people_animal 1, no_subject 1 |
| iit-bombay | 4 | portrait_shape 5, panorama_or_low 5, event_people_animal 30 |
| iit-kanpur | 3 | portrait_shape 5, panorama_or_low 3, event_people_animal 8, near_duplicate 1, not_a_place 1, another_city 3, search_not_named 5, no_subject 7 |
| iit-kharagpur | 4 | portrait_shape 6, panorama_or_low 1, event_people_animal 1, near_duplicate 1 |
| iit-roorkee | 4 | portrait_shape 1, panorama_or_low 1, not_a_place 1 |
| iit-hyderabad | 3 | portrait_shape 2, panorama_or_low 7, event_people_animal 1, no_subject 3 |
| iit-guwahati | 4 | portrait_shape 5, panorama_or_low 3, near_duplicate 4 |
| nit-trichy | 0 (fallback) |  |
| iit-bhu-varanasi | 1 | panorama_or_low 1, near_duplicate 1, search_not_named 1 |
| bits-pilani | 1 | portrait_shape 14, panorama_or_low 3, another_city 2, search_not_named 1 |
| iit-indore | 4 | portrait_shape 1 |
| nit-rourkela | 4 | portrait_shape 2, panorama_or_low 3, event_people_animal 2, same_sub_place 2, near_duplicate 3, another_city 1 |
| s-r-m-institute-of-science-and-tec | 4 | portrait_shape 2, panorama_or_low 1 |
| iit-ism-dhanbad | 3 | portrait_shape 2, panorama_or_low 1, no_subject 4 |
| vellore-institute-of-technology-ve | 2 | portrait_shape 5, panorama_or_low 1, event_people_animal 13, another_city 6, no_subject 11 |
| nit-surathkal | 1 | unsafe 1, search_not_named 1 |
| jadavpur-university | 4 | portrait_shape 14, panorama_or_low 5, event_people_animal 24, near_duplicate 8 |
| iit-patna | 4 |  |
| anna-university-chennai | 3 | portrait_shape 6, panorama_or_low 1, same_sub_place 7, near_duplicate 5, no_subject 6 |
| nit-calicut | 2 | portrait_shape 2, panorama_or_low 3, event_people_animal 23, same_sub_place 1, near_duplicate 1 |
| siksha-o-anusandhan-bhubaneswar | 0 (fallback) |  |
| amrita-vishwa-vidyapeetham-coimbat | 2 | portrait_shape 2, event_people_animal 4, another_city 2, search_not_named 1, no_subject 4 |
| jamia-millia-islamia-new-delhi | 4 | unsafe 44, portrait_shape 27, panorama_or_low 3, event_people_animal 1 |
| iit-gandhinagar | 3 | portrait_shape 3, panorama_or_low 1, event_people_animal 4, near_duplicate 7, another_city 4, no_subject 1 |
| aiims-delhi-new-delhi | 2 | portrait_shape 4, near_duplicate 2, another_city 1, search_not_named 2 |
| madras-medical-college-and-governm | 2 | scan 1, panorama_or_low 1, event_people_animal 1, same_sub_place 4, no_subject 3 |

**Checks after the fixes.** qa.py 0 failing / 4 variants on all 27 (pocket QA). Q-434 script (`batch_44.py`, now also counting panoramas): 0 without source, no_website_chip [], photo problems 1 (the v1 Orion panorama above), $0. API diff: 364/364 non-batch identical (batch = 25 + the 2 medical pilots). Tests: `test_phase44_sites_photos.py` (4) + updated 43a/42b picker expectations. Independent tester iteration_63: both bugs fixed, 4 saved checks pass (p32-dream-set-change-remove, p42-search-iitb-home-scroll, p43a-official-site-chip, p39b-compare-cutoff-rank) + new saved check p44-official-chip-six.
**Release r-7f8376c6c3473e19** (re-exported after restoring the v1 picture; r-1534834334bc345c superseded): 387 colleges, 323 versions, 0 test, 0 keys in test folders; scratch double-load: counts = manifest, live equal, 0 missing keys (318 checked), second load "already applied", 0 changed.
**Full backend suite:** 561 passed, 3 failed, 2 skipped → the 3 were (a) 2× test_phase31b (the v1 picture withdrawal → restored) and (b) test_phase42c_pocket's fake `_import` (new `replace` argument → fake updated); those files + the touched ones re-run: 97 passed, 2 skipped.

## CTO decision: NIT Trichy's v1 panorama (2026-12-14)
- Applied the new picker rules to NIT Trichy's v1 Campus Life slots only: the v1 "fees" slot picture (Orion block, 957×350 > 2:1) set not-live with a `withdrawn` note; record kept; no other v1 slot touched. Campus Life still shows 3 pictures (1080×715, 1024×768, 1080×740) — no panorama.
- test_phase31b updated by design: 33 → 32 live slots, NIT Trichy "fees" slot excluded with a comment (8 passed).
- qa.py nit-trichy: 0 failing in 4 variants (23 tabs). Q-434 script: 0 without source, no_website_chip [], photo problems **0**, $0.
- Saved checks: p32-dream-set-change-remove, p42-search-iitb-home-scroll, p43a-official-site-chip, p39b-compare-cutoff-rank 4/4 PASS (tester's runner). Note: p39b failed once on the first run of the batch (cutOk/rankOk false, cold load), then passed 3 of 3 re-runs.
- **Release r-df3e924430d503cd** (supersedes r-7f8376c6c3473e19): 387 colleges, 323 versions, 0 test; scratch double-load: counts = manifest, live equal, 0 missing keys (315 checked), second load "already applied", 0 changed.
