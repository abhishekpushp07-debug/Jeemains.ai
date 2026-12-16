# Colleges: the batch workflow (Phases 44–59), one 25-college pocket

> **PHASE 56 — ENGINEERING v2 (pilot of 5):** facts come only from `research/site_facts.py` (the official site, <= 10
> requests, + Wikipedia CC BY-SA; never Reddit / Quora / aggregators / social) through the verifier; pages are built by
> `features/colleges/eng_v2.py` from `templates/engineering_copy.json`. A college joins v2 only by being added to
> `pilots` in that file (an owner decision).

> **PHASE 55 (OWNER ORDER) — COLLEGE PHOTOS ARE OFF.** Every photo step below is DISABLED and kept only as history:
> photo picker (pocket `commons`/`photos`), Openverse client, vision check (`research/vision.py`), representative set
> (`research/representative.py`), medical photo slots (`research/medical_photos.py`). One switch: `features/colleges/photos.py`
> (`OFF = True`). With it on, pocket skips these steps, the API returns no picture fields, the Campus story is hidden, the image
> route returns 404, release export carries no picture keys and the loader drops picture records / campus stories from any
> older release. Hostel / Campus life keep their facts + fixed cards, without images. Turning photos back on needs a new owner decision.


Written in Phase 43c (REQ-1091). Every command runs from `/app/backend`. No AI is used anywhere: the cost is $0 per
college (the cost ledger still records every run, with a hard $0.50 cap per college). Every number below is read
from a file; nothing needs a screenshot. Proven end to end on `engineering_top200 26-50 --dry` (see the end).

## 0. Before a batch (2 minutes)
```bash
python -m features.colleges.lists validate engineering        # (or medical) -> "validator: OK"
python -m features.colleges.research.official check           # every curated type + fee document still says what we quote
curl -s localhost:8001/api/health/colleges                     # mode "preview", the current release applied
```
A held college ("type unknown") needs an entry in `data/colleges/types_official.json` (type + the official page that
states it + its exact words). A fee needs `data/colleges/fee_sources.json` (one official document, each amount with its
quote). Never an aggregator, never a guess; `official check` refuses anything it cannot find in the document.

**Standing rules (Phase 44 fixes; apply to every batch, no extra instructions needed):**
- **Types from official lists, in bulk:** `python3 /app/memory/product/phase44/proof/types_bulk_44.py` (add the held
  positions to its `HELD` dict: name as the list prints it + the city). One cached download per list: UGC consolidated
  list of universities (State / Central / Private) + UGC deemed list. Name + city in one line, quote = that line.
  Types: `Central University` exists for engineering and medical. Not in a list (affiliated colleges, a city the line
  does not print) = held, with the reason; never a guess.
- **Official website (chip on every section):** when Wikidata's matched item gives none, `data/colleges/sites_official.json`
  (build: `python3 /app/memory/product/phase44/proof/sites_44.py` after the import, then re-run the pocket for the colleges
  it found). Order: Wikidata P856 of the only item whose label / alias is the college's name, then the UGC list row; own
  domain only (.ac.in / .edu.in / .edu). `research/official.py site_entry()` re-checks each entry at draft time.
- **Photos (research/commons.py):** rejected: another campus of the brand (title or categories), panorama > 2:1 or
  source height < 700 px, events / people / wildlife / flowers / food / fests, bare titles with no campus subject, a town's
  church / temple; campus subjects first, hostels 1 max, caption = cleaned file title, every photo credited.
- **Outage-safe:** a Commons outage or an empty answer never replaces / withdraws live photos; `--replace=campus` with
  nothing passing sets the old campus not-live (versions kept) → the honest no-photo fallback.
- **Truthful flags:** the batch numbers come from the live API, never hard-coded (`website_on_every_section` = the live
  Contact names the site).
- **City ↔ district (CTO, Phase 45):** an official line's place matches the list's city when Wikidata's "located in"
  (P131) chain links them (`research/wikidata.py same_place`, cached in `research_cache/wikidata_places.json`):
  Noida ↔ Gautam Budh Nagar. Generic: never a hand-written city alias.
- **Affiliated / autonomous colleges (CTO, Phase 45):** the type may come from the college's own official home page line
  ("autonomous institution affiliated to …"), same rule as VIT in 43b, URL + line in types_official.json; type "Private"
  (the engineering set has no "Private (affiliated)"). No such line = held with the reason.
- **Portrait photos (CTO, Phase 45):** a tall campus photo is kept when it is ≥ 1080 px tall and passes every other rule;
  re-pick colleges with < 2 photos (`pocket <list> <n> --replace=campus`), report before / after counts.
- **Long names (Phase 45):** a > 60-letter name drops its "( … )" for the short name; a new college whose public id then
  differs from the list id gets `public_id` on its list entry (Top rail); a skipped import is "failed", never "done".
- **Initials shared by a new college:** keep the older college's alias in SHARED (non-batch unchanged), e.g. "cu".
- **Landscapes / other places (CTO, Phase 45→46):** a photo whose title (or categories) shows a forest, river, stream, hill,
  mountain, valley, lake, pond, waterfall, sunset, sky, road or village, or whose title names a place Wikidata knows
  (`is_place`) that is not the college's city or in it (`same_place`, P131), is rejected (`landscape_other_place`) — unless
  the title or the file's own category names a campus building (building, block, hall, library, department, hostel,
  gate, campus …). Never loosened.
- **POSITIVE photo rule (CTO, Phase 46→47):** a photo is kept only when its title or its own file category names a campus
  subject (building, block, hall, main building, gate, library, department, hostel ≤ 1, auditorium, lecture hall, academic
  area, campus view, aerial, convocation hall, central facility …) — `commons.weak()`. Also rejected: plant species (Latin
  binomials), trees, gardens; people, awards, event acronyms; notice boards / signboards (one name board at the main gate
  may stay); too dark (mean luminance of the 160 px thumb < 85, calibrated on the known-bad dim room = 80). Every older
  rule still runs. The honest no-photo fallback beats a weak photo. A bare "campus" in a title counts only when the title
  also names the college ("IIT Guwahati Campus" yes, "evenings at campus" no). Any later rule change → re-pick ALL live
  engine colleges + pilots (outage-safe), report before/after counts.
- **Display name > 60 letters (Phase 47):** the short name may come from the college's own official home page brand
  line, recorded in the list entry as `short` + `short_source` {url, quote}. Otherwise HELD — never invented.
- **Wikidata media (Phase 47):** P18 (the item's own main image) is a trusted candidate: it needs no subject word (nor
  passes the acronym rule) but still faces every other check (licence, size, panorama, dark, plants, people, other
  campus, landscape). P373 (its Commons category) is read first and its files rank above other categories.
- **Type "Institute of National Importance" (Phase 47):** engineering + medical sets; official line from the
  institute's own home page or the Act / MoE list; the 24-letter fact shows "Inst. of Natl Importance".
- **Owner holds (Phase 47):** `held_official.json` kind `owner_hold` + reason (e.g. SKCET "too thin (5 sections with a
  Wikidata item)") — held automatically, like "no longer admits".
- **Older v1 slot photos (Phase 47):** checked with the same positive rule (title + own Commons categories + dark);
  failing ones withdrawn (`live: False` + `withdrawn` note), never deleted (`phase47/proof/v1_withdraw_47.py`).
- **Final held-sweep pocket (after Phase 59):** one retry each — AU College of Engineering (#88), PSG (#68).
- **Vision check (Phase 48, CTO — the ONE allowed AI use; `research/vision.py`):** every photo candidate that passes the
  code rules gets a yes/no vision label (Gemini 2.5 Flash on the Universal Key, a ≤ 384 px image, JSON-only, parsed
  strictly: label building / campus area / interior / people / nature / event / sign / other + campus yes/no + bright
  + room). Kept only: building or campus area that shows a campus; an interior only when bright AND a library / lecture
  hall. A photo the brightness rule calls dark stays only when the label is "building". No AI text enters college data
  (the label decides; it lives only in `data/colleges/vision_cache.json` + proofs). Every call → `drafts/cost_ledger.jsonl`
  (kind vision, tokens, $); cap $0.05 per college per run (target ≤ $0.02). Outage / bad answer / cap → "unchecked":
  no new photo added, no live photo withdrawn (pocket keeps the live campus photos). Verdicts are cached by file title.
  Tests never call it (`tests/conftest.py` turns `pocket.VISION` off). Live pass: `phase48/proof/vision_pass_48.py`.
- **Proof rows stay live (Phase 48, REQ-1136):** after ANY later change to a college (re-import, re-pick, type, site),
  re-run the batch proof script so its rows match the live data before reporting.
- **Medical records:** a medical list entry whose id is already an engineering record gets `<id>-medical` (its own
  record); the official type / site entries are copied with `copied_from`.
- **No longer admitting (CTO, Phase 45):** a college whose own official site says it no longer admits students is HELD
  with that reason via `data/colleges/held_official.json` (source page + its line); never replaced by another college.
- **Coverage exception (CTO, Phase 44):** ≥ 6 sections with real facts; ≥ 5 only for a college with no Wikidata item.
- **Before the import:** `python3 /app/memory/product/colleges_program/snapshot.py <phase>/proof/before_<n>.jsonl.gz`
  (the API diff's "before"); after: an API diff = non-batch colleges identical.

## 1. Dry run the 25 (nothing is written)
```bash
python -m features.colleges.pocket engineering_top200 26-50 --dry
#  -> "batch started in the background: pid N; report data/colleges/drafts/batch_engineering_top200_26-50_dry.json"
```
- It runs one college at a time in the background, is resumable (run the same command again = continue at the first
  unfinished college), and never stops for a held or failing college. Stop: `kill N` (at most the college in progress
  is lost). A second runner of the same batch is refused.
- Progress: `python3 -c "import json;d=json.load(open('data/colleges/drafts/batch_engineering_top200_26-50_dry.json'));print(len(d['rows']),d.get('totals'))"`

## 2. The numbers to read (the batch report, `totals` + one row per college)
| Number | Where | Must |
|---|---|---|
| done / held / failed | `totals` | failed 0; every held row has a reason |
| AI calls, $ | `totals.ai_calls`, `totals.usd`, `max_usd_per_college` | 0, 0.00 |
| values without a source (Q-405/418) | each row `without_source` | 0 |
| sections with real facts | each row `sections_with_facts` | engineering ≥ 6 |
| seconds per college | each row `seconds` | (about 30–60 dry) |
| ledger | `data/colleges/drafts/cost_ledger.jsonl`, one line per college | one line each |

Per college, the full draft + report: `data/colleges/drafts/<list>_<n>_<id>.json` and `..._report.json` (what was filled
from where, what is unknown and why, problems, photos picked / skipped and why).

## 3. The 5-random-college check (before importing)
```bash
python3 -c "import json,random;d=json.load(open('data/colleges/drafts/batch_engineering_top200_26-50_dry.json'));print(random.sample([r['pos'] for r in d['rows'] if r['status']=='done'],5))"
```
For each of the 5 positions, open its `_report.json` and check, as numbers and words only:
1. `college_id` / `import.action` is the right college (matched = the base college you expect; new = no base college
   of that name in that city). 2. `type` and `type_from` name a source. 3. `q405.without_source` is 0.
4. `photos`: at most 4, at most 1 per `sub_place`, every one with `license` and `author`, none of another campus.
5. `unknown` reasons are honest (no "TODO"). One failure in 5 = stop and fix the engine before importing.

## 4. Import (only after the check; one pocket at a time)
```bash
python -m features.colleges.pocket engineering_top200 26-50          # real: import into the preview + qa.py per college
```
- Never downgrade: a live section with more sourced facts stays live; every import is a new version.
- A deliberate one-section replace (a wrong / duplicate photo): `python -m features.colleges.pocket <list> <n> --replace=campus`.
- QA per college: `/root/.qa/bin/python -m features.colleges.qa <college-id> [--exam neet]` → "failing 0" in 4 variants
  (340×720 / 390×844, light / navy). The batch writes it into each report (`qa.exit` 0).

## 5. Rollback (nothing is ever deleted)
```bash
python -m features.colleges.importer --versions COLLEGE_ID                  # every section's versions, live marked
python -m features.colleges.importer --rollback COLLEGE_ID                  # every section one version back
python -m features.colleges.importer --rollback COLLEGE_ID --to 0           # back to before any import
python -m features.colleges.importer --rollback COLLEGE_ID --story campus   # one section only
```
Re-importing later brings the newer content back as a newer version.

## 6. Release export (what reaches production on Deploy)
```bash
python -m features.colleges.release export     # -> data/colleges/release/ (manifest.json + 6 files, sha256 each)
python -m features.colleges.release check      # {"ok": true, ...}
python -m pytest -q tests/test_phase43c_release.py
python3 /app/memory/product/phase43c/proof/dryrun_43c.py      # empty scratch DB twice: equal counts, 0 changes
```
- The bundle has every non-test college (all versions, picture keys); test-* fixtures are left out. Commit it with the
  app; the owner presses Deploy. On the production server's start the loader applies it once (insert / move live up,
  never delete, never downgrade; a sha256 mismatch applies nothing). After Deploy read
  `GET /api/health/colleges`: `mode` "production", `applied` true, `last_run.missing_picture_keys` [].
- Same data = same bundle bytes: re-running the export without new imports changes no file.

## 7. When something looks wrong
- `backend/logs/college_errors.log`: one JSON line per college-route error (route, status, error, time; no personal data).
- A held college stays held: add its official type, never guess. A refused fee host stays refused (robots / 403).

## Proof (Phase 43c, JRN-602)
See `/app/memory/product/phase43c/report.md`, pocket e: `engineering_top200 26-50 --dry` run exactly as written above.

## Medical standing rules (Phase 50/51; engineering is frozen)
- **Words:** every medical sentence comes from `backend/data/colleges/templates/medical_copy.json` (filled by
  `features/colleges/medical_present.py`). Never a per-college or AI sentence; a sentence with a missing value is dropped;
  a section with nothing sourced (e.g. "Fees: Not available") is not shown (its stored tabs stay).
- **NEET numbers:** only from the MCC dataset `backend/data/colleges/neet/mcc_2025.json`. Build: raw tables with
  `research/mcc_tables.table_rows` (pdfplumber, page by page, 6 procs max, nice) then `python -m
  features.colleges.research.neet_build`; verify with `phase50/proof/neet_verify_50.py` (pdftotext, light). College tabs
  and Rank read the same rows; the Q-491 browser check (`phase50/proof/deeplink50.py`) must stay 0.
- **Memory:** never hold a whole large PDF in pdfplumber (no `extract_text` over thousands of pages in one process); use
  `pdftotext` for text, stream page ranges, run heavy jobs with `nice`, at most 2 browsers in parallel. (Phase 50: the
  container restarted 9 times while a verifier held a 3,237-page PDF.)
- **MCC site:** mcc.nic.in answers 403 to our server; only its CDN files (cdnbbsr.s3waas.gov.in) are readable.
- **Checks per medical batch:** qa.py in both modes (`--mode story` and `--mode inplace`), `phase50/proof/medical_check_50.py`
  (Q-488 template / big number / visual, Q-491 API links, Q-494 engineering diff), release export + check.

### Medical standing rules added in Phase 51 (pockets b–g)
- Photo slots: `python -m features.colleges.research.medical_photos plan|apply [ids]`. The vision model returns only a slot enum
  + 3 booleans (cache data/colleges/vision_slots_cache.json, ledger kind "vision", cap $0.05 / college). The file name settles
  the slot when it plainly names the place (ward / OPD → Hospital). ≤ 2 per slot, slot order, IIT / engineering / road / food /
  COVID / camera-number titles never used. Snapshot (`backup export`) before `apply`.
- Openverse is NOT used: api.openverse.org/robots.txt disallows /v1/images/ for every agent (robots are never bypassed).
- Representative images: the one-time set only (`research/representative.py`, 12 images, college_drawings generated:true).
  Hostel life / Campus life only, badge "Representative image", never in Campus, never a hero. Do not generate more.
- Fees: `data/colleges/medical_fees.json` + `python -m features.colleges.research.medical_fees check` (verbatim quote + amount,
  official host, year quote; scans / 403 / script-only pages are "not_found"). Only verified entries show a Fees section.
- Hostel life: own hostel / mess slot photos, then the 2 fixed template cards, then representative images. Campus life: own
  library / auditorium / sports photos, then representative images. Both only for a college with a section of its own.

### CTO decisions, 15 Dec 2026 (medical)
- **Openverse: approved through the registered API client only** (OAuth client_credentials, OPENVERSE_CLIENT_ID / _SECRET in
  backend/.env; `research/openverse.py`): ≤ 1 req/s, cached, ≤ 200 / day, commercial-use CC only. Every photo's licence +
  author is re-checked on its SOURCE page through net.py (that site's robots respected); unreadable / unconfirmed → skipped.
  Wikimedia results are read as their Commons file. Flickr currently answers this server with HTTP 502 for every page
  (robots.txt included), so Flickr photos are skipped.
- **Fees, more reading paths (official domains only, never past a 403 / TLS refusal):** a scanned official PDF is read with
  tesseract at 300 and 400 dpi; an amount counts only when both passes contain the same quote and its column label (page
  image sha256 kept). A JavaScript-only official page is rendered by headless Chromium (`research/render.py`, robots
  first, 1 page/s). A fee with no stated year shows "as published on the official site · checked <date>". State brochures:
  one search + one read per state.

- Phase 52: every medical photo must name the college (or be from its own Commons category/P18), name no other country/city, and have GPS inside India when given; run `medical_photos recheck` after any photo work. Non-MCC Updates = NTA + own admissions page and/or state link (template).

- Phase 53: photo city rule = gazetteer (no other city/district in title/categories); shared-name colleges need their city or their own (unshared, first-in-list) Commons category; recheck withdraws only, compare stories with the last release bundle after every recheck. Every pocket position may run singly; check duplicates of live colleges before importing.

## Phase 55 (OWNER ORDER): no college photos
- `features/colleges/photos.py` `OFF = True`. The pocket runner skips the photo picker (Commons candidates/pick), vision check, Openverse (client returns nothing) and the representative step; `medical_photos apply|recheck` and `representative` exit with "photos are off".
- The API serves no picture (no hero, no photo tabs, no Campus story, `/api/colleges/img/*` is 404); the release loader never loads picture records or Campus stories from any bundle.
- Every standing photo rule above (slots, city gazetteer, shared-name, representative set) is retired while OFF. Turning photos back on needs a new owner decision.
