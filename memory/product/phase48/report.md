# Phase 48 — Vision pass + Medical colleges 1–25 (first medical batch), live in PREVIEW

## 0. The vision pass first (Phase 47 test iteration_62: UoH bicycle-on-a-path photo; CTO decision — the ONE AI use)
- `features/colleges/research/vision.py`: Gemini 2.5 Flash (the cheapest vision-capable Flash-class model on the Universal
  Key) via emergentintegrations `ImageContent`, the image shrunk to ≤ 384 px JPEG (low detail), JSON-only reply parsed
  strictly (exactly label / campus / bright / room, values from fixed sets; anything else = unchecked). Keep only
  building or campus area that shows a campus; an interior only when bright AND a library / lecture hall. A photo the
  brightness rule calls dark stays only when labelled "building" (COEP Main building, luminance 81: "building" → OK).
- No AI text enters college data: the label only decides; it lives in `data/colleges/vision_cache.json` (by file
  title, paid once) and the proofs. Every call is in `drafts/cost_ledger.jsonl` (kind vision, tokens, $). Cap $0.05 per
  college per run; outage / cap / bad answer → unchecked → no new photo and (pocket) the live campus photos are kept.
  Tests never call the model (`tests/conftest.py`); `tests/test_phase48_vision.py` covers parse, keep, outage, cap, dark.
- Live pass (`proof/vision_pass_48.py`): every live photo of engineering 1–100 + AIIMS + MMC (98 colleges, 127 engine +
  v1 photos). Rejected: **sign 6, interior 5 (1 a v1 slot), people 2, nature 2, other 1** — incl. UoH "Academic Building at
  HCU" (nature) and "CIS Library" (sign: the notice board). v1: IIT Bombay admission ("Hall of collage", interior)
  withdrawn (live False + note, record kept; `test_phase31b` counts it). Then an outage-safe re-pick (vision on) of the
  78 colleges with a rejected photo or fewer than 2 photos.
- **Before / after:** live engine photos 126 → 121; engineering colleges with ≥ 1 photo **60 → 62** (Q-468 ≥ before).
  All verdicts so far (161 photos): kept 137; rejected sign 8, interior 7, nature 2, people 2, other 1.
- **Total vision $: 0.0727** (163 calls incl. 4 calibration probes, 2 errors = unchecked, 0 unparsed); max per
  college $0.0036 (IIT Bombay); ~$0.00045 a call (≈1.23k input tokens — the proxy bills the image at that size even at
  384 px; a "low" media-resolution param is refused by the provider).

Per college (changed or with a rejection):

| # | college | before | after | rejected (label) |
|---|---|---|---|---|
| 3 | iit-bombay | 3 | 1 | sign, people |
| 5 | iit-kharagpur | 4 | 4 | interior |
| 8 | iit-guwahati | 4 | 3 | nature |
| 14 | s-r-m-institute-of-science-and-technology-chennai | 1 | 2 | - |
| 15 | iit-ism-dhanbad | 1 | 2 | - |
| 16 | vellore-institute-of-technology-vellore | 1 | 2 | - |
| 20 | anna-university-chennai | 3 | 1 | sign, other |
| 23 | amrita-vishwa-vidyapeetham-coimbatore | 1 | 2 | - |
| 28 | nit-warangal | 4 | 3 | sign |
| 30 | dtu-delhi | 3 | 2 | sign |
| 42 | mnit-jaipur | 2 | 1 | people |
| 43 | upes-dehradun | 0 | 1 | - |
| 60 | madan-mohan-malaviya-university-of-technology-gorakhpur | 0 | 1 | - |
| 65 | nit-delhi | 4 | 4 | interior |
| 74 | university-of-hyderabad | 4 | 4 | sign, nature |
| 82 | nit-jamshedpur | 3 | 2 | sign |
| 1 | aiims-delhi-new-delhi | 2 | 1 | interior |
| 16 | madras-medical-college-and-government-general-hospital-chenn | 1 | 0 | interior |

## 1. Medical 1–25
Snapshot `proof/before_48.jsonl.gz` → batch: 19 done, 4 held (type), 2 failed (short name > 60). Settled (official only):
- Types — UGC lines (`types_bulk_44.py medical`): BHU Central University; KGMU "Govt Medical" (UGC: state university);
  Amrita, DY Patil, Datta Meghe, Sri Ramachandra, KIIT Deemed; Saveetha / SOA / SRM copied from their engineering
  records (same institution, same line). Wikidata P31 "Institute of National Importance" → PGIMER, NIMHANS (new
  medical P31 rule). VMMC Govt Medical (own home page, Government of India). KMC Deemed (own page: "the flagship medical
  institution of mahe"). AIIMS ×5 + JIPMER by the official-name rule.
- MCC: the MCC 2025 R1 PDF's own institute name for 10 universities whose medical college MCC lists under another name
  (`mcc_institute` in the list: "INST.OF MED.SCIENCES, BHU", "KGMC, LUCKNOW", "JLN Medical College, Datta Meghe" …).
- NIMHANS short name "NIMHANS" from its own home page ("… | nimhans bangalore").
- Medical list ids that were engineering records get `-medical` (own record); ids > 60 letters were cut by the
  importer (Saveetha, KIIT) → list ids set to the created ones (`id_was` kept).
- AIIMS New Delhi + MMC same-or-richer: AIIMS OBC 206 + OBC-PwD row present; MMC Open 695 present; qa 0/4 each.

| Q | Result | Must |
|---|---|---|
| Q-462 values without a source | 0 | 0 |
| Q-463 failing tabs | 0 (18 colleges × 4 variants) | 0 |
| Q-464 sections with real facts | min 6 (VMMC 5: no Wikidata item, the ≥ 5 exception), median 6 | ≥ 6 |
| Q-465 imported of 25 | 18 | ≥ 18 |
| Q-466 vision $ per college | max 0.0013 (batch), 0.0036 (any) | ≤ 0.05 |
| Q-467 photos | 0 automated problems; independent check pending | 0 |
| Q-468 eng 1–100 with ≥ 1 photo | 60 → 62 | ≥ before |
| Q-469 changed outside batch + photo pass | 0 (329 / 329 identical) | 0 |

Held: #3 CMC Vellore (no official type line: home page is script-only; not in MCC), #5 SGPGI (Act 1983 / "autonomous
body" — no line says government), #17 Sree Chitra (robots.txt disallows its site; short name 65 letters), #23 IPGMER
(no type line on its home page); withdrawn "too thin (5 sections with a Wikidata item)": #2 PGIMER, #10 KMC, #24 KIIT.
VMMC: no website chip — no structured official source gives its site (its type line is from vmmc-sjh.mohfw.gov.in).
Medical photos are sparse (8 photos on 18 colleges; the vision check + positive rule keep only campus buildings).

Search: KGMU, IMS BHU, NIMHANS, SCTIMST, VMMC, IPGMER, DMIHER, SRIHER, DY Patil aliases added (JIPMER, CMC, MAMC, PGI,
KMC, SGPGI, MMC existed); "AIIMS Jodhpur" etc. are the short names. NEET Top rail = list order (17 of 1–25 with content).
Proof rows refreshed from live data after every change (REQ-1136): batch_44 … batch_48 re-run (RGIPT row now 7 / 6).

## 2. Release
`r-97f8bbb7a90923b9` — 442 colleges, check ok. Scratch DB: first load counts + live equal the manifest, 0 missing
picture keys, 0 test colleges; second load "already applied", 0 changed.

## 3. Regression
Saved checks 4 / 4 PASS. Full backend suite: 574 passed, 2 failed, 2 skipped (13 min 32 s) — both planned expectation updates (the medical
index now has the batch; the pocket report's "ai" block gained vision fields); the two files re-run: 18 / 18 pass.

## 4. Owner priority change (16 Dec 2026): ENGINEERING FROZEN
Nothing was running when it arrived (the vision pass + re-pick had finished). No rollback. Engineering changes made in
this phase (all by the vision pass + its outage-safe re-pick; older versions kept, nothing deleted):

| # | college | photos before → after | withdrawn | added | v1 slot withdrawn |
|---|---|---|---|---|---|
| 3 | iit-bombay | 3 → 1 | Hostle6entrance.jpg; Sudhakar Nadkarni at IDC School of Desig | - | admission |
| 5 | iit-kharagpur | 4 → 4 | Carlos RP Hall.jpg | Vikramshila V1 Auditorium.JPG | - |
| 8 | iit-guwahati | 4 → 3 | Beautiful IIT Guwahati Campus,Assam,Indi | - | - |
| 14 | s-r-m-institute-of-science-and-technology-chennai | 1 → 2 | - | SRM University Auditorium.JPG | - |
| 15 | iit-ism-dhanbad | 1 → 2 | - | Opal hostel at IIT Dhanbad.jpg | - |
| 16 | vellore-institute-of-technology-vellore | 1 → 2 | - | VIT main building.jpg | - |
| 20 | anna-university-chennai | 3 → 1 | Anna university entrance.jpg; Anna university regional campus college  | - | - |
| 23 | amrita-vishwa-vidyapeetham-coimbatore | 1 → 2 | - | Amrita School of Engineering, Coimbatore | - |
| 28 | nit-warangal | 4 → 3 | Nitw main gate.JPG; NITW 1K Hostel.JPG | NITW Renovated Hostels.JPG | - |
| 30 | dtu-delhi | 3 → 2 | DELHI TECHNOLOGICAL UNIVERSITY, (East De | - | - |
| 42 | mnit-jaipur | 2 → 1 | Life of Hostel in mnit,jaipur.jpg | - | - |
| 43 | upes-dehradun | 0 → 1 | - | UPES Campus.jpg | - |
| 60 | madan-mohan-malaviya-university-of-technology-gorakhpur | 0 → 1 | - | Madan Mohan Malaviya University of Techn | - |
| 65 | nit-delhi | 4 → 4 | Academic block inside.jpg | NITD Hostels.jpg | - |
| 74 | university-of-hyderabad | 4 → 4 | Centre for Integrated Studies (CIS ) Lib; Academic Building at HCU.jpg | CIS Library Hyderabad Central University; Centre for Nanotechnology.JPG | - |
| 82 | nit-jamshedpur | 3 → 2 | NIT Jamshedpur Gate.jpg | - | - |
| 90 | coep-technological-university-pune | 1 → 1 | COEP Terrace 2.JPG | COEP Main building.JPG | - |

48q not started; no engineering re-pick will run. No backend / Metro restart after the instruction.
