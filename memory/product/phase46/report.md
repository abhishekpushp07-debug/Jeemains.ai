# Phase 46 report — engineering 51–75 (preview)

## 0. Phase 45 bug (iteration_60): IIT Mandi landscape photos — FIXED first
- **Cause:** "Burnt Pine Forest Salgi Himachal" and "Uhl Below IIT Mandi Himachal DSC" passed every rule: no event/animal word, and the title names the college (Uhl) or no place the picker knew.
- **Fix (`research/commons.py`, reason `landscape_other_place`):** reject when the title **or the file's categories** show a forest / river / stream / hill / mountain / valley / lake / pond / waterfall / sunset / sky / road / village (…), or when the title names a place Wikidata knows (`wikidata.is_place`: an item labelled the word, or "<word> River / Lake / Hill …", with a P131) that is not the college's city or in it (`same_place`, P131) — unless the title or the file's own category names a campus building (building, block, hall, library, department, hostel, gate, campus, tower, centre …). Cached in `research_cache/wikidata_places.json`. No other rule loosened.
- **Re-pick** (`--replace=campus`, outage-safe) for all 49 engine colleges of 1–50 with content + AIIMS + MMC (51). **Live campus photos 105 → 107**; **50 candidates rejected by the new reason**. Changed colleges (removed photos):
- iit-madras: 4 → 4; removed: Forest iitm
- iit-delhi: 4 → 4; removed: IIT New Delhi, signboard circa, Garden at IIT Delhi
- iit-bombay: 4 → 4; removed: IITBombayMainGate
- iit-kanpur: 3 → 2; removed: National Aerosol Facility at IIT Kanpur
- iit-hyderabad: 3 → 3; removed: Civil Engineering block IIT Hyderabad, Scrap Art Amphitheatre at IIT Hyderabad
- iit-guwahati: 4 → 4; removed: F-type Quarters Southeast IITG Assam, IIT Guwahati Hill View
- nit-rourkela: 4 → 4; removed: The Biju Patnaik Central Library(BPCL) o
- iit-ism-dhanbad: 3 → 2; removed: Oval garden of Indian School of Mines, D
- vellore-institute-of-techn: 2 → 3; removed: —
- anna-university-chennai: 3 → 4; removed: SFD Anna university, A road in AU
- nit-calicut: 2 → 3; removed: —
- jamia-millia-islamia-new-d: 4 → 4; removed: Abul Kalam Block, Faculty of Fine Arts, , An outer view of the Sports Complex, Jam
- iit-gandhinagar: 3 → 4; removed: Path Central Arcade IIT Gandhinagar
- iit-mandi: 4 → 2; removed: Burnt Pine Forest Salgi Himachal, Uhl Below IIT Mandi Himachal DSC
- nit-warangal: 4 → 4; removed: Nitw main gate
- aligarh-muslim-university-: 3 → 4; removed: Maulana Azad, AMU Malappuram Centre law Department
- mnit-jaipur: 2 → 3; removed: —
- Note: three colleges (MNIT Jaipur, UPES, Symbiosis) lost photos in the first pass because Commons search returned fewer files that hour (not a rule); a second pass brought them back (included above).
- SSN (#47): **HELD — "no longer admits students (official site ssn.edu.in)"** via the new `data/colleges/held_official.json` (source page + its line "ssn college of engineering is no longer accepting applications"); pocket holds any college listed there. Not replaced by Shiv Nadar University Chennai.
- batch_workflow.md standing rules: + landscapes / other places, + no longer admitting.

## 1. Batch 51–75
Snapshot `proof/before_46.jsonl.gz` (after the Mandi re-pick, before any 51–75 write). `pocket engineering_top200 51-75`: 19 done, 6 held, 0 failed, 0 AI, $0, 1,722 s. Holds settled from official sources only:
- Graphic Era (Dehradun), Sathyabama (Chennai), Banasthali Vidyapith: **Deemed** (UGC lines, `types_bulk_44.py`).
- Manipal Institute of Technology: **Deemed** — its own official page (www.manipal.edu/mit.html): "… a constituent unit of the Manipal Academy of Higher Education (MAHE)"; MAHE is on the UGC deemed list (CTO rule: a constituent / affiliated college's own home-page line).
- IIIT Bangalore: list said "needs match"; settled **new** (none of its 7 candidates is this college: different names, no record carries NIRF id IR-E-U-0221) → **Deemed** (UGC line "international institute of information technology iiitb, 26/c, electronics city …").
- **Still HELD: PSG College of Technology (#68)** — its official site psgtech.edu refuses the connection (SSL error; honest online, no bypass) and it is on no UGC university list (affiliated, Anna University).
All 5 imported singly. Website chip: `sites_44.py` found 7 more (Wikidata P856: MNNIT, NIT Jalandhar, NIT Srinagar, BIT Mesra, IIIT Delhi, IIIT Bangalore, NSUT — matched once "(NSUT)" is dropped from the name; UGC row: Banasthali banasthali.org) → re-run → 0 without the chip.

| college | live | with facts | photos | chip | qa failing |
|---|---|---|---|---|---|
| bit-mesra | 9 | 8 | 2 | yes | 0 |
| nit-patna | 9 | 8 | 3 | yes | 0 |
| iiest-shibpur | 9 | 8 | 1 | yes | 0 |
| nit-jalandhar | 9 | 8 | 2 | yes | 0 |
| iit-jammu | 9 | 8 | 4 | yes | 0 |
| iit-tirupati | 9 | 8 | 4 | yes | 0 |
| manipal-university-jaipur-jaipur | 7 | 6 | 0 | yes | 0 |
| madan-mohan-malaviya-university-of-technolog | 8 | 7 | 2 | yes | 0 |
| indian-institute-of-space-science-and-techno | 8 | 7 | 1 | yes | 0 |
| mnnit-allahabad | 8 | 7 | 0 | yes | 0 |
| iiit-delhi | 9 | 8 | 3 | yes | 0 |
| iit-palakkad | 9 | 8 | 4 | yes | 0 |
| nit-delhi | 9 | 8 | 4 | yes | 0 |
| svnit-surat | 8 | 7 | 0 | yes | 0 |
| nsut-delhi | 8 | 7 | 0 | yes | 0 |
| iit-bhilai | 9 | 8 | 1 | yes | 0 |
| nit-srinagar | 9 | 8 | 2 | yes | 0 |
| university-of-hyderabad | 9 | 8 | 4 | yes | 0 |
| m-s-ramaiah-institute-of-technology | 9 | 9 | 2 | yes | 0 |
| graphic-era-university-dehradun | 7 | 6 | 0 | yes | 0 |
| manipal-institute-of-technology-manipal | 8 | 7 | 3 | yes | 0 |
| sathyabama-institute-of-science-and-technolo | 7 | 6 | 0 | yes | 0 |
| international-institute-of-information-techn | 8 | 7 | 1 | yes | 0 |
| banasthali-vidyapith-banasthali | 7 | 6 | 0 | yes | 0 |

**Search:** BIT Mesra, Graphic Era, NIT Patna, IIEST, NIT Jalandhar, IIT Jammu, IIT Tirupati, Manipal Jaipur / MUJ, MIT Manipal, MMMUT, IIST, MNNIT, IIIT Delhi, IIT Palakkad, NIT Delhi, SVNIT, Sathyabama, IIIT Bangalore / IIITB, NSUT / NSIT, Banasthali, IIT Bhilai, NIT Srinagar, University of Hyderabad / UoH / HCU, MSRIT → the right college first (aliases added: mitmanipal, iist, iiitb / iiitbangalore, nsit, uoh / hcu). **Top rail:** 73 of positions 1–75 with content, NIRF order (SSN #47, PSG #68 held).
**Release r-d01ac92ba3a5c05c**: 409 colleges, 769 versions, 0 test, 0 keys in test folders; scratch double-load: counts = manifest, live equal, 0 missing keys (537 checked), second load "already applied", 0 changed.
**API diff** (`proof/api_diff_46.json`): 338 / 338 colleges outside the batch and the re-pick identical, index rows outside them changed 0; engineering index 410 rows.

| Q | Result | Must |
|---|---|---|
| Q-448 values without a source | 0 | 0 |
| Q-449 failing tabs | 0 (4 variants, 24 colleges) | 0 |
| Q-450 sections with real facts | min 6, median 8 | ≥ 6 |
| Q-451 imported | 24 / 25 (PSG held) | ≥ 18 |
| Q-452 $/college | 0.00 | ≤ 0.50 |
| Q-453 photo problems | 0 (automated); 7 colleges with no photo passing → honest fallback | 0 |
| Q-454 non-batch changed | 0 (outside the batch and the CTO-ordered re-pick) | 0 |

## Regression
- **Full backend suite: 565 passed, 1 failed, 2 skipped** → the 1 was `test_phase42c_lists` (IIIT Bangalore's settlement used `settled_by`; the list rule wants `evidence`) → fixed (`evidence`, settled_on 2026-12-15) → 4 passed. Expectations updated by design: index 402 → 410, list rows 90 → 98, the 51–75 batch + 5 singles in 39a's imported set; 43a picker test ("Forest iitm" is now a landscape).
- Saved checks: p32-dream-set-change-remove, p42-search-iitb-home-scroll, p39b-compare-cutoff-rank PASS; p43a-official-site-chip failed once right after the frontend restart (popup wait 15 s on a cold bundle: "no-popup"), then PASS 2 of 2 (opens nitt.edu / aiims.edu).
- tsc + eslint clean, /api/openapi.json 200.
