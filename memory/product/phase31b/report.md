# Phase 31b report: college pictures pipeline + 3 sample colleges

Backend only, no screens. Home's Colleges tile is unchanged ("Jald aa raha hai"), and no frontend file was touched.

## What was built (all inside the colleges files)
- **Storage** (`features/colleges/storage.py`): Emergent Object Storage, following the integration playbook.
  - The key is `EMERGENT_LLM_KEY` from the environment; no env file or config changed.
  - Every path starts `witcards/colleges/`, and nothing is hot-linked or stored as base64. The one exception is the tiny inline preview (≤ 2 KB) that REQ-810 allows.
- **Fetcher** (`features/colleges/pictures.py`): a resumable command-line tool.
  - Commands:
    - `python -m features.colleges.pictures --drawings` stores our drawings.
    - `python -m features.colleges.pictures ID …` or `--all` fetches photos; `--refresh` fetches again, keeping old records with `live: false`.
  - Searching:
    - It searches Wikimedia Commons through the MediaWiki API: the college's own Commons category (its whole name must match) plus sub-categories one level down, then File-namespace text search.
    - It sends a descriptive User-Agent and makes at most 1 API request per second.
  - Licences and credits:
    - Only CC0, public domain, CC BY and CC BY-SA are accepted. NC, ND, NonFree, GFDL-only and unknown licences are refused.
    - It also refuses a photo with no author. Author, licence, licence link and source page are kept.
  - Skipped: logos, maps, documents, people, events and animals; ≥ 1200 px is preferred, with an 800 px minimum.
  - Processing: each photo is downloaded once and turned into WebP. The full image is 1080 px wide and ≤ 150 KB, the thumb 360 px and ≤ 25 KB, plus a 24 px preview. Tall photos are cut to 4:5.
  - Fallbacks: real photos stored for another college of the same type come first, captioned "Representative photo, not this campus (…)" with their own credit. After that come our drawings.
  - By-eye review: `data/colleges/pictures_review.json` lists rejected photos, with reasons, and the chosen hero for each college.
- **Drawings:** 11 of our own section-theme drawings (hero + 10 sections; the plan allows ≤ 12), generated once.
  - They are imaginary scenes in navy, gold and pearl, never a real campus, captioned "Illustration" and credited "Wit Cards".
  - The source list is `data/colleges/drawings/sources.json`, and they are stored in object storage.
- **API:**
  - `GET /api/colleges/{id}` now returns `hero` plus a `picture` for every section. Each picture has a thumb URL, a full URL, the inline preview, its average colour, width/height, kind, caption and credit (author, licence, licence link, source page).
  - `GET /api/colleges/index` adds `hero_thumb` and a `preview` colour for colleges that have pictures. A colour keeps the index tiny.
  - `GET /api/colleges/img/{key}` serves only keys that belong to a picture record, as WebP with `public, max-age=31536000, immutable`. As in Phase 31, the preview ingress rewrites Cache-Control on the public URL; the server itself sends the long cache header.
- **Contact sheet tool:** `python -m features.colleges.contact_sheet OUT.jpg ID …`.

## The 3 samples (`data/colleges/samples/samples_v1.md`, imported with the Phase 31 importer)
Written in the owner's exact college.v1 format. Every number has a year and a source. Where I could not reach an official figure, the file says "Not found", which the API shows as "Not available".

| College | Published sections | Figures (source) |
|---|---|---|
| IIT Bombay | about, rankings, admission, fees, cut offs, courses, campus life, scholarships, special (9/10) | Established **1958** (iitb.ac.in/about, read) · NIRF 2025 Engineering **3** (nirfindia.org, read: score 83.65) · tuition **₹2,00,000/yr**, 2025 (JoSAA fee details page)* · cut offs from Rank data |
| NIT Trichy | same 9/10 | NIRF 2025 **9** (nirfindia.org, read: score 68.14, the top NIT) · tuition **₹1,25,000/yr**, 2025 (JoSAA fee details page)* · cut offs from Rank data |
| RVCE | about, rankings, admission, fees, cut offs, courses, special (7/10) | NIRF 2025 band **101–150** (nirfindia.org EngineeringRanking150.html, read) · fees **₹3,22,000/yr** CSE from the official COMEDK seat matrix & fee PDF (our Rank data) · cut offs from Rank data |

\* These two are the national 2025-26 IIT tuition (₹1,00,000 per semester) and NIT tuition (₹62,500 per semester). I cross-checked them in the 2025-26 fee documents of IIT Delhi, IIT Roorkee, IIT Kanpur and NIT Jamshedpur. IIT Bombay's and NIT Trichy's own fee pages could not be opened by script, so **please confirm on the JoSAA fee details page** linked as the source.

Still "coming soon", for the owner's files to fill:
- Placements, for all 3 colleges.
- RVCE's campus life and scholarships.
- India Today and QS ranks.

The official figures for these weren't reachable by script: NIRF data PDFs return 403, the colleges' pages are script-rendered or blocked, and topuniversities blocks scripts. I didn't guess them.

## Pictures: 33 slots (`shots/contact_sheet_33.jpg`)
| College | real | representative | drawing |
|---|---|---|---|
| IIT Bombay | 11 | 0 | 0 |
| NIT Trichy | 5 | 0 | 6 |
| RVCE | 3 | 0 | 8 |

No representative photos were used for these 3: no other college of the same type has stored photos yet. Once more colleges are fetched, the pool fills up. The representative path is tested offline: a college with no Commons photos gets 4 captioned representative photos and 7 drawings.

**By-eye check (Q-282):**
- All 19 real photos show that campus: its buildings, gate, signage, hostels, library, clock tower, Techfest grounds or lawns.
- 5 fetched photos were rejected and recorded with reasons: a night concert crowd, a railing close-up, a panel of people on stage, a dance group close-up and a beehive.
- Heroes chosen by eye: IIT Bombay "Campus view", NIT Trichy "Clock Tower NITT", RVCE "RV College Campus".

## Quality results
| Q | Result |
|---|---|
| Q-280 Licence.Safety | 0. All 19 real photos are CC0, CC BY or CC BY-SA, each with author, licence link and Commons source page. Licence-rule unit tests cover NC, ND, GFDL, empty and NonFree. |
| Q-281 Honesty | 0. Representative photos are always captioned (tested). The drawings are imaginary, captioned "Illustration", 11 of them. |
| Q-282 Relevance | 0 off-campus photos in the 33 slots (by-eye check above). |
| Q-283 Lightness | Every full image ≤ 150 KB and every thumb ≤ 25 KB (tested). The largest full image is 149.8 KB and the largest thumb 24.2 KB. The index is 12.5 KB gzipped now and 20.4 KB for 500 colleges that all have heroes. |
| Q-284 Sample.Accuracy | Every figure has a year and a source. Read on the source itself: established 1958, NIRF 3 / 9 / 101–150, COMEDK fee. The 2 tuition figures need the owner's confirmation (see the * note). |
| Q-285 Isolation | Only the colleges files changed: `features/colleges/*`, `data/colleges/*`, and the tests. One Phase 31 test now uses IIT Delhi instead of IIT Bombay as its "no content yet" college, because IIT Bombay has content now. No change to app.json, symlink, requirements, deploy config, server.py, Home, Rank, Rapid Fire or themes. |

Tests: `tests/test_phase31b_pictures.py` (8). Full backend suite, run alone: **318 passed** in 12 min 6 s (310 earlier + 8 new), 0 failed. Browser checks `p29-home-unchanged-soon-340` (Colleges tile still "Jald aa raha hai") and `p27-rank-fixed-look-tiles`: both PASSED, 0 page errors.
