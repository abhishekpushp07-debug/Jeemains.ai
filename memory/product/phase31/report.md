# Phase 31 report: Colleges pipeline (backend only, no screens)

Builder: fresh builder, 12 Dec 2026. Scope: REQ-800..805. No student screen. Home's Colleges tile is unchanged ("Jald aa raha hai"); no frontend file was touched.

## What was built (all inside `backend/features/colleges/`, `backend/data/colleges/`, the bundle entry and tests)
- **Base list** (`base.py`, REQ-800):
  - **Contents:** one college per institute in our Rank data, de-duplicated with the handoff rule: same city and the same name, short name or consonants. Two colleges from one exam's own list are never merged.
  - **Counts:** 379 colleges from 380 exam entries (JoSAA + JAC 115, JEE Adv 24 including IISc, WBJEE 87, COMEDK 151, BITSAT 3). The only merge is GKCIET Malda, under JEE Main and WBJEE.
  - **Fields:** stable slug id, name, short, city, state, type (IIT / NIT / IIIT / GFTI / State Govt / Private / Deemed / BITS), `stream: "engineering"`, exams, `rank_ids` and sources.
  - **Types:** each type follows the Rank data's own kind, with these mappings: JAC Delhi → State Govt, IISc → Deemed, WBJEE Govt / Private → State Govt / Private, COMEDK → Private.
  - **Export:** `data/colleges/base_v1.json` plus `base_v1.sha256`. The bundle gets `colleges.jsonl.gz` in `manifest.json` (key `id`) and the checksum in `files.json`. Bootstrap inserts missing colleges only. Rebuild with `python -m features.colleges.base`.
- **Checker** (`check.py`, REQ-802):
  - **Reading files:** reads JSON, or JSON inside ChatGPT ``` blocks, with several objects per block or file. It cleans smart quotes, trailing commas, a BOM and non-breaking spaces.
  - **Normalising values:** `₹1,20,000`, `Rs. 45,000`, `2.5 lakh`, `12 LPA`, `88%`, `#9`, bands such as `101-150`, and `"Not found"`, which is stored and shown as "Not available". It never guesses: ranges, "approx", per-semester fees and dollars are refused with a plain reason.
  - **Rules:** the schema and the 10 sections, and exactly 3 rankings. Every number needs a year and a source link. It checks value ranges, text length (summary ≤ 280), 3–8 points with no blanks or duplicates, http(s) links only (no example.com), and placeholder or AI text (lorem, TBD, "as an AI", "I cannot browse", "[insert…").
  - **Section by section:** a bad section stays "coming soon" and the others still publish.
- **Importer** (`importer.py`, REQ-801):
  - **Command line only**, not a public route: `python -m features.colleges.importer [--check] FILE...`.
  - **Matching:** each college is matched to an existing one by the base-list keys or created as new. It refuses an ambiguous match, or one whose type differs from our list.
  - **Versions:** each section is published as a new version; the old version is kept with `live: false` and nothing is ever deleted. Importing the same file again reports "unchanged".
  - **Records:** every run is logged in `college_imports`, and a plain-words report is printed for the owner.
- **Cut offs and fees from Rank data** (`cutoffs.py`, REQ-803):
  - **Source:** the Rank tools' own functions.
    - JEE Main, COMEDK and BITSAT use Cut off, college-wise, per category.
    - JEE Advanced and WBJEE use their college list.
  - **Seat path:** gender-neutral, no PwD. JEE Main is shown without a home state, so these are Other State / All India seats.
  - **Fees fallback:** COMEDK's official per-course yearly fees are used when the owner's file has none (RVCE: ₹3,22,000, from the COMEDK seat-matrix & fee PDF).
  - **Precedence:** owner cut-off rows are used only for colleges with no Rank data.
- **Read API** (`router.py`, REQ-804, registered in `server.py`):
  - **`GET /api/colleges/index`:** returns id, name, short, city, state, type, exams, NIRF (once a rankings section is published) and has_content, with an ETag (repeats get 304) and `Cache-Control: public, max-age=300`. The preview ingress rewrites Cache-Control on the public URL; the server sends it.
  - **`GET /api/colleges/{id}`:** returns the base row plus all 10 sections with status, source (owner or rank_data), version, sources and last_updated.

## Quality results
| Q | Result |
|---|---|
| Q-270 List.Correctness | 0 duplicates or wrong merges in the tests. The 50-row sample against our Rank data (seed 50) found 50/50 correct name, place, type and exam, with no wrong merges. |
| Q-271 Checker.Strength | **44/44** seeded bad kinds caught; 0 bad values published. The files are in `tests/fixtures/colleges/bad/`. In every section-level case, the good sections of the same file still published. |
| Q-272 Import.Tolerance | 0 failures. The ChatGPT markdown file with 3 colleges (one existing, two new, with "Not found", ₹ / Rs / lakh / LPA / % / "#9", smart quotes and a trailing comma) imports fully. So does a plain JSON array full of smart quotes and trailing commas. |
| Q-273 Cutoff.Accuracy | **0 differences** in 300 random college / exam / category picks covering 1,930 branch rows, against `POST /api/rank/cutoff` and `/api/rank/x/{exam}/college`. |
| Q-274 Lightness | The index padded to 500 colleges is **16.3 KB gzipped** (plan ≤ 60 KB). The real 379-college index is 12.3 KB. |
| Q-275 Isolation | Changes are limited to `features/colleges/*`, `data/colleges/*`, the bundle (`colleges.jsonl.gz` plus one entry each in `manifest.json` and `files.json`), 2 lines in `server.py` that register the router, and the new tests and fixtures. No frontend, Rank, Home, theme, app.json, symlink, requirements or deploy change. Full suite: see the end of this report. |

Tests: `tests/test_phase31_pipeline.py`, 12 tests. Importer and checker tests run in a scratch database (`witcards_p31_scratch`), so preview data is untouched. The read-API tests use the public URL.

**Notes from the sample:**
- *Koshys Institute of Technology:* COMEDK gives no city for it, so the city is left empty with a note. We don't guess.
- *Types follow the data:* IIIT Bhubaneswar is typed GFTI and IIEST Shibpur is typed NIT, because that is how JoSAA lists them in our data.
- *Long slugs:* some COMEDK slugs are long, because their short names are full names. The cap is 60 characters.

## Sample of the base list (15 rows)
| id | short | place | type | exams | Rank ids |
|---|---|---|---|---|---|
| iit-bombay | IIT Bombay | Mumbai, Maharashtra | IIT | adv | adv:1 |
| iisc-bengaluru | IISc Bengaluru | Bengaluru, Karnataka | Deemed | adv | adv:23 |
| iit-ism-dhanbad | IIT (ISM) Dhanbad | Dhanbad, Jharkhand | IIT | adv | adv:13 |
| nit-trichy | NIT Trichy | Tiruchirappalli, Tamil Nadu | NIT | jee | jee:25 |
| iiit-lucknow | IIIT Lucknow | Lucknow, Uttar Pradesh | IIIT | jee | jee:45 |
| iiitdm-kancheepuram | IIITDM Kancheepuram | Chennai, Tamil Nadu | IIIT | jee | jee:41 |
| niftem-thanjavur | NIFTEM Thanjavur | Thanjavur, Tamil Nadu | GFTI | jee | jee:81 |
| dtu-delhi | DTU Delhi | Delhi, Delhi | State Govt | jee | jee:111 |
| gkciet-malda | GKCIET Malda | Malda, West Bengal | GFTI | jee, wb | jee:78, wb:9 |
| jadavpur-university | Jadavpur University | Kolkata, West Bengal | State Govt | wb | wb:8 |
| adamas-university | Adamas University | Barasat, West Bengal | Private | wb | wb:65 |
| r-v-college-of-engineering | R V College of Engineering | Bengaluru, Karnataka | Private | comedk | comedk:E095 |
| koshys-institute-of-technology | Koshys Institute of Technology | (no city in COMEDK list), Karnataka | Private | comedk | comedk:E221 |
| bits-pilani | BITS Pilani | Pilani, Rajasthan | BITS | bitsat | bitsat:Pilani |
| bits-goa | BITS Goa | Goa, Goa | BITS | bitsat | bitsat:Goa |

## One checker report (plain words), `--check` on a seeded bad file
```
File: 17_fee_range.md  (sirf check, kuch badla nahi)
• Amrita Vishwa Vidyapeetham: naya college banega [amrita-coimbatore]
    ✓ about: theek hai
    ✓ rankings: theek hai
    ✓ admission: theek hai
    … fees: coming soon rahega: fees.tuition_per_year_inr: '1-2 lakh' saaf ek saal ka rupaye ka number nahi (range / approx / semester). Ek pakka number likho ya "Not found".
    ✓ cutoffs: theek hai
    ✓ courses: theek hai
    ✓ placements: theek hai
    ✓ campus_life: theek hai
    ✓ scholarships: theek hai
    ✓ special: theek hai
Kul: 1 college, 9 section theek, 1 section coming soon, 0 college skip.
```

## For the owner (how to import)
`cd /app/backend && python -m features.colleges.importer --check myfile.md` checks only. Run it again without `--check` to publish.

## Full backend suite (run alone)
`python -m pytest tests` (run alone): **310 passed** in 12 min 44 s (298 earlier tests + 12 new), 0 failed. Browser checks afterwards: `p29-home-unchanged-soon-340` (Colleges tile still "Jald aa raha hai"), `p27-rank-fixed-look-tiles` and `p30-cutoff-comedk-bitsat` all PASSED with 0 page errors.
