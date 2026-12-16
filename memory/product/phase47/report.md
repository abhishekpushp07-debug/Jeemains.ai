# Phase 47 — Engineering colleges 76–100, live in PREVIEW

## 0. Photo fix first (Phase 46 independent test, iteration_61: IIT Delhi + UoH weak photos)
CTO decision: a POSITIVE photo rule — `research/commons.py: weak()`, run after every older reject rule (none loosened).
- Kept only when the title or the file's own category names a campus subject (building, block, hall, main building,
  gate, library, department, hostel ≤ 1, auditorium, lecture hall, academic, campus view, aerial, convocation hall,
  central facility, centre, lab, stadium …). A bare "campus" in a title counts only when the title also names the
  college ("IIT Guwahati Campus" yes, "Before Rain the evenings at campus" no). "Institute" is NOT a subject (it matched
  the college's own name inside its category: NIT Meghalaya's "Campus in construction").
- Also rejected: Latin binomials (`Azadirachta indica`), trees / plants / gardens (`Trees Along a Campus Road`); people,
  awards, event acronyms (`CYI IIT Delhi`); notice boards / signboards (one name board at the main gate may stay);
  too dark: mean luminance of the 160 px thumb < 85 — calibrated on the known-bad dim room "HCU Campus View" = 80
  (weakest good photo measured 98).
- Re-pick, outage-safe (`pocket … --replace=campus`), ALL live engine colleges 1–75 + AIIMS + MMC (75 colleges):
  **live campus photos 150 → 104**, 28 colleges now show the honest no-photo fallback. Two passes: the second after
  the bare-"campus" and "institute" tightening (19 + 12 colleges re-picked).
  - IIT Delhi now: Central library reading area, Cloudy day main building, "Before Rain the evenings at campus" (kept:
    its own file category is "Buildings of the Indian Institute of Technology Delhi").
  - UoH now: CIS Library, SIP Building, Academic Building at HCU, School of Computer and Information Sciences.
  - NIT Raipur lost "NIT Mizoram Lengui Campus" (another institute's campus) → fallback.
- Proof: `proof/photos_before.json`, `proof/photos_after.json`; tests `tests/test_phase47_photo_rule.py`.
- **Open for the owner:** IIT Bombay's hand-curated v1 sections (pilot, Phase 31) still carry old v1 slot photos that
  fail the positive rule ("Queue for exhibitions at Techfest", "Gardenview", "Hill down view", "Cafe92 in collage",
  "Hostleview", "CSRE in IIT Bombay"). Not touched (v1 slots changed only on an explicit decision, as NIT Trichy in
  Phase 44); say the word and they are withdrawn (never deleted), `test_phase31b` count updated.
- Standing rule added to `colleges_program/batch_workflow.md`.

## 1. Batch 76–100
Snapshot `proof/before_47.jsonl.gz` → batch: 18 done, 7 held, 0 failed, AI 0 calls, $0.
Holds settled from official lists only (`types_bulk_44.py`, UGC consolidated list lines):
- #76 Christ — Deemed (UGC line 367); #84 Jain — Deemed (UGC line 377; list match settled "new": none of the 7
  candidates is this college); #89 Chitkara — Private (UGC line 656; the line's "(nh-64)" broke the parser — fixed);
  #87 Vel Tech — Deemed (UGC line 835); #100 SKCET — Private (own home page: "autonomous institution, affiliated to anna
  university").
Generic fixes made on the way (no one-offs): Wikidata `find` accepts an alias with a trailing " - <place>, India" and
checks the city through the cached P131 chain ("Bangalore" = Bengaluru); `pocket.find_wikidata` also tries the name
without a trailing ", <place>" when that place is the city. Jain went 5 → 6 sections with real facts.

| Q | Result | Must |
|---|---|---|
| Q-455 values without a source | 0 | 0 |
| Q-456 failing tabs | 0 (21 colleges × 4 variants) | 0 |
| Q-457 sections with real facts | min 6, median 7 | ≥ 6 |
| Q-458 imported of 25 | 21 | ≥ 18 |
| Q-459 AI $ per college | 0.00 | ≤ 0.50 |
| Q-460 photo problems | 0 (automated); batch: 13 photos, 14 no-photo fallbacks | 0 |
| Q-461 changed outside batch + re-pick | 0 (328 / 328 identical) | 0 |

Held:
- #78 RGIPT — an Institute of National Importance; no such engineering type in our set (owner: add a type, or map it).
- #87 Vel Tech — official name 76 letters (limit 60), no pattern / open official short name; never an invented one.
- #88 AU College of Engineering — andhrauniversity.edu.in timed out; no official line for its type.
- #100 SKCET — imported, but only 5 sections with real facts while it has a Wikidata item (rule needs 6) → withdrawn
  (`importer --rollback … --to 0`, nothing deleted).
- #68 PSG — retried once: psgtech.edu still refuses (SSLError) → stays held. #47 SSN — no longer admits students.

Website chip: 0 gaps (NIT Hamirpur, NIT Kurukshetra, SLIET, Chitkara, Jain via Wikidata P856 → `sites_official.json`,
contact re-imported). Search aliases added (christ, sliet, vignan, manit, jain, nitkkr, nitrr, coep, diat, jntuh, cgu,
abviiitm, pdeu/pdpu …). Top rail: 94 of positions 1–100 have content (gaps 47, 68, 78, 87, 88, 100).

## 2. Release
`r-4978e1968e531e4d` — 421 colleges, check ok (every sha256). Empty scratch DB: first load equals the manifest,
0 missing picture keys, 0 test colleges; second load "already applied", 0 changed. Tamper / never-downgrade checks pass.

## 3. Regression
- Saved checks: p32-dream-set-change-remove, p42-search-iitb-home-scroll, p43a-official-site-chip,
  p39b-compare-cutoff-rank — all PASS.
- tsc clean; eslint on colleges code clean (ChapterViewer's react-compiler errors are pre-existing, file untouched since
  fork); /api/openapi.json 200.
- Full backend suite: see §4.
- Presidency University keeps its "pu" alias (Panjab University shares the initials; same pattern as Chanakya "cu").

## 4. Full backend suite
First run: 564 passed, 6 failed — 1 transient Mongo AutoReconnect; 4 planned count / imported-set updates
(index 410 → 422, list_pos 98 → 110, the 76–100 batch + singles added to IMPORTED); 1 recorded-fixture test that now
needs the new city-alias lookup stubbed; and one real catch: Presidency University had lost its "pu" alias to the new
Panjab University → fixed. Re-run: **570 passed, 2 skipped, 0 failed** (12 min 17 s).

## 5. CTO decisions on Phase 47 (applied 16 Dec 2026)
1. **RGIPT (#78):** new type "Institute of National Importance" (engineering + medical sets, frontend filter list).
   Source: its own home page https://www.rgipt.ac.in/ — "institution of national importance". List match settled "new"
   (the one candidate is Rajiv Gandhi National Aviation University). The fact shows "Inst. of Natl Importance" (24-letter
   limit). Imported: 7 live sections, 6 with real facts, qa 0/4.
2. **Vel Tech (#87):** short name "Vel Tech" from its own home page https://www.veltech.edu.in/ ("welcome to vel tech
   university", "vel tech news"); recorded as list `short` + `short_source`. Its site came from Wikidata P856
   (Q24590282). Imported: 7 live, 6 with real facts, qa 0/4.
3. **AU CoE (#88), PSG (#68):** held; one retry each in the final held-sweep pocket after Phase 59 (in the workflow).
4. **SKCET (#100):** withdrawn, owner hold "too thin (5 sections with a Wikidata item)" in `held_official.json`.
5. **v1 slot photos** of IIT Bombay, NIT Trichy, RVCE, checked with the positive rule (title + own categories + dark):
   18 checked, **8 withdrawn** (IIT Bombay about / campus_life / cutoffs / placements / scholarships / special; NIT
   Trichy admission / rankings), records kept. RVCE all kept (an acronym fix: "R. V." = RV, "RV College Campus" names
   the college). `test_phase31b`: 32 → 24 with a comment. Proof `proof/v1_withdraw_47.json`.
6. **Wikidata P18 + P373:** P18 a trusted candidate (no subject word needed; every other check stays), P373 read first.
   Re-pick (outage-safe) of the 67 colleges in 1–100 with < 2 photos: **engineering 1–100 photos 114 → 123**; colleges with
   no photo 42 → 36. P18 tally (`proof/p18_47.json`): 24 of 67 have one — 7 picked, 12 failed the research rules
   (size / panorama / licence), 2 too dark (e.g. COEP Main building, luminance 81 vs the 85 rule), 1 plant, 2 pick rules;
   23 have no matched Wikidata item, 20 an item without P18.
Checks after: qa 0 failing on all changed colleges; Q-434 script {no_website_chip [], without source 0, AI $0,
photo problems 0}; API diff 327 / 327 outside the changed set identical; saved checks 4 / 4 PASS; release
**r-ac9b8cc042af5d50** (423 colleges) — double-load: counts + live equal the manifest, 0 missing keys, second load
"already applied", 0 changed, 0 test colleges.
Updated Q: Q-457 min 6, median 7; **Q-458 23 of 25**; held now #88 AU CoE, #100 SKCET (plus #68 PSG, #47 SSN earlier).
Full backend suite after the decisions: first run 569 passed, 2 failed (a transient Mongo AutoReconnect in the release
tests; that file re-run 6 / 6), then a clean re-run **571 passed, 2 skipped, 0 failed** (13 min 16 s). tsc + eslint on
the colleges code clean (the frontend type list gained "Institute of National Importance").
