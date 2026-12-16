
## Phase 45 results (2026-12-15)

**Snapshot** `proof/before_45.jsonl.gz` (new reusable `colleges_program/snapshot.py`, 393 answers) before any write.

**Types (official lists only).** From the Phase 44 bulk run (UGC consolidated + deemed lists): Thapar, Kalasalingam, KL, IIIT Hyderabad, SASTRA, ICT Mumbai, Saveetha, Symbiosis (Deemed); now + **AMU = Central University** (UGC line 871). Held (no guess):
- **#37 Amity University, Gautam Budh Nagar** – the UGC line reads "873. amity university, sector-125, noida-201313, uttar pradesh (private 24.03.2005 university": the city printed is Noida, not the list's Gautam Budh Nagar (name + city rule not met); AICTE / NMC have no cacheable list document.
- **#47 SSN College of Engineering, Kalavakkam** – an affiliated college (Anna University), in no UGC university list; AICTE's approved-institutions list is a dynamic dashboard, no document.

**Batch** `pocket engineering_top200 26-50`: 23 done, 2 held, 0 failed, 0 AI calls, $0.00, 1,581 s. Two defects found and fixed:
- **Truthful status:** Thapar (#29) and KL (#35) were reported "done" with 0 live sections — the importer had skipped them ("short_name: 72 letters, max 60", new colleges with a > 60-letter NIRF name). `row_of` now says **failed** with the errors when the import was skipped. Engine: a > 60-letter name drops its parenthetical ("(Deemed-to-be-university)") for the short name. Both re-run singly → imported (7 sections). Thapar's public id is the short name's (`thapar-institute-of-engineering-and-technology`), recorded as `public_id` on its list entry (Top rail order); new-college site lookups try that id too.
- **Photo picker:** list "city" words that are not cities (north, south, pradesh, institute …) made 29 of IIT Mandi's photos "another city" once categories were read → `GENERIC_PLACE` stop words; IIT Mandi re-run → 2 photos.

**Website chip:** `sites_44.py` after the import: 6 batch colleges had none → found (Wikidata P856: NIT Warangal, NIT Durgapur, NIT Silchar, IIIT Hyderabad, Thapar; UGC row: SASTRA, Symbiosis, KL kluniversity.in — a UGC row's site is the college's own by the official list, so own .in domains are accepted for UGC rows; Wikidata stays .ac.in / .edu.in / .edu) → pockets re-run → **0 colleges without the chip**.

| college | live | with facts | photos | chip | qa failing |
|---|---|---|---|---|---|
| iit-mandi | 10 | 9 | 4 | yes | 0 |
| iit-jodhpur | 8 | 7 | 0 | yes | 0 |
| nit-warangal | 9 | 8 | 4 | yes | 0 |
| thapar-institute-of-engineering-and-tech | 7 | 6 | 0 | yes | 0 |
| dtu-delhi | 9 | 8 | 3 | yes | 0 |
| chandigarh-university-mohali | 8 | 7 | 2 | yes | 0 |
| iit-ropar | 9 | 8 | 3 | yes | 0 |
| kalasalingam-academy-of-research-and-edu | 7 | 6 | 0 | yes | 0 |
| aligarh-muslim-university-aligarh | 8 | 7 | 3 | yes | 0 |
| koneru-lakshmaiah-education-foundation-u | 7 | 6 | 0 | yes | 0 |
| kalinga-institute-of-industrial-technolo | 7 | 6 | 0 | yes | 0 |
| international-institute-of-information-t | 8 | 7 | 1 | yes | 0 |
| iit-bhubaneswar | 9 | 8 | 2 | yes | 0 |
| shanmugha-arts-science-technology-and-re | 7 | 6 | 0 | yes | 0 |
| institute-of-chemical-technology-mumbai | 7 | 6 | 0 | yes | 0 |
| mnit-jaipur | 9 | 8 | 2 | yes | 0 |
| upes-dehradun | 8 | 7 | 3 | yes | 0 |
| vnit-nagpur | 8 | 7 | 0 | yes | 0 |
| saveetha-institute-of-medical-and-techni | 7 | 6 | 0 | yes | 0 |
| symbiosis-international-pune | 8 | 7 | 1 | yes | 0 |
| lovely-professional-university-phagwara | 7 | 6 | 0 | yes | 0 |
| nit-durgapur | 8 | 7 | 0 | yes | 0 |
| nit-silchar | 9 | 8 | 1 | yes | 0 |

**Search:** IIT Mandi, IIT Jodhpur, NIT Warangal / NITW, Thapar / TIET, DTU, Chandigarh University, IIT Ropar, Kalasalingam, AMU, KIIT, IIIT Hyderabad / IIITH, IIT Bhubaneswar, SASTRA, ICT Mumbai, MNIT, UPES, VNIT, Saveetha, Symbiosis, LPU, NIT Durgapur, NIT Silchar → right college first (aliases added: kl/klu/klef, iiithyderabad, ict/ictmumbai/udct, thapar/tiet). "CU" now names both Chanakya University (kept, non-batch unchanged) and Chandigarh University. **Top rail**: list_pos 1–50 with content = 48 (Amity #37, SSN #47 held), NIRF order.

**Release r-cc0ae6e409dddccd**: 400 colleges, 507 versions, 0 test, 0 keys in test folders. Scratch double-load: counts = manifest, live equal, 0 missing keys (402 checked), second load "already applied", 0 changed.

**Regression:** saved checks p32-dream-set-change-remove, p42-search-iitb-home-scroll, p43a-official-site-chip, p39b-compare-cutoff-rank 4/4 PASS. API diff `proof/api_diff_45.json`: 381/381 non-batch identical, non-batch index rows changed 0 (after keeping Chanakya's "cu"). College suites + touched tests (17 files): 180 passed, 2 skipped (expectations: index 388 → 401 rows, list rows 76 → 89, the 26-50 batch in 39a's imported set). tsc + eslint clean, /api/openapi.json 200.
**batch_workflow.md**: "Standing rules" section added (official-list types, sites_official, strict + outage-safe photos, truthful flags, the ≥5 exception, snapshot + API diff), so later batches need no extra instructions.

| Q | Result | Must |
|---|---|---|
| Q-441 values without a source | 0 | 0 |
| Q-442 failing tabs | 0 (4 variants, 23 colleges) | 0 |
| Q-443 sections with real facts | min 6, median 7 | ≥ 6 |
| Q-444 imported | 23 / 25 | ≥ 18 (plan ≥ 23) |
| Q-445 $/college | 0.00 | ≤ 0.50 |
| Q-446 photo problems | 0 (automated); 12 colleges with no photo passing → honest fallback | 0 |
| Q-447 non-batch changed | 0 | 0 |

## CTO decisions on Phase 45 (2026-12-15)

**1. Amity (#37) — city ↔ district through Wikidata P131.** New generic `research/wikidata.py same_place(a, b)`: the two names are one place, or one is "located in" (P131, ≤ 2 steps) the other; place items and their P131 cached in `research_cache/wikidata_places.json`. Tests: Noida ↔ Gautam Budh Nagar true both ways, Patna ↔ Gautam Budh Nagar false (`test_phase45_rules.py`). The bulk-types script now matches name + (city printed OR a comma part of the line that `same_place` puts in the list's city), and reads "(private 24.03.2005 university" (a date inside the bracket). Amity: Private, UGC line 873, matched_by "… (the line's place is in Gautam Budh Nagar: Wikidata P131)"; the hand-written "noida" in its city pattern removed. Website: the brand's campuses share the bare name "Amity University" → the one whose label place is in the list city = Q4746980 "Amity University, Noida", P856 auup.amity.edu (`sites_44.py`, same rule). **Imported**: 7 sections, 6 with facts, qa 0 / 4 variants, chip on every section.

**2. SSN (#47) — still HELD (no type line).** Its official home page (www.ssn.edu.in, Wikidata P856 of "Sri Sivasubramaniya Nadar College of Engineering") carries no "autonomous / affiliated" type line; it says *"SSN College of Engineering is no longer accepting applications … apply to SSN School of Engineering at Shiv Nadar University Chennai"*. Anna University's affiliated-college list: no cacheable document found. Rule kept ("Private" if such a line exists); owner decision: import SSN as a college that no longer admits, or list Shiv Nadar University Chennai instead.

**3. Portrait photos.** Why portrait led: the rule dropped every frame taller than 1.25 × its width. Now a tall photo is kept when it is ≥ 1080 px tall and passes every other rule (other-campus, event / people / wildlife, no-subject rules unchanged). Re-picked with `--replace=campus` (outage-safe) the 19 colleges of 1–50 with < 2 photos. **Photos 1–50: 101 before → 101 after**; portrait drops in the re-pick: 0 — the tall frames now pass the shape rule but none was a new campus photo: these colleges have 0–3 Commons candidates, or their candidates fail the other-campus (BITS Goa / Hyderabad / Dubai), event, near-duplicate, search-not-named rules (e.g. ICT Mumbai: 11 search hits, none naming it). No rule was loosened beyond the portrait shape.

| college (re-picked) | photos before | after |
|---|---|---|
| #9 nit-trichy | 0 | 0 |
| #10 iit-bhu-varanasi | 1 | 1 |
| #11 bits-pilani | 1 | 1 |
| #17 nit-surathkal | 1 | 1 |
| #22 siksha-o-anusandhan-bhubaneswar | 0 | 0 |
| #27 iit-jodhpur | 0 | 0 |
| #29 thapar-institute-of-engineering-an | 0 | 0 |
| #33 kalasalingam-academy-of-research-a | 0 | 0 |
| #35 koneru-lakshmaiah-education-founda | 0 | 0 |
| #36 kalinga-institute-of-industrial-te | 0 | 0 |
| #37 amity-university-gautam-budh-nagar | — | 0 |
| #38 international-institute-of-informa | 1 | 1 |
| #40 shanmugha-arts-science-technology- | 0 | 0 |
| #41 institute-of-chemical-technology-m | 0 | 0 |
| #44 vnit-nagpur | 0 | 0 |
| #45 saveetha-institute-of-medical-and- | 0 | 0 |
| #46 symbiosis-international-pune | 1 | 1 |
| #47 sri-sivasubramaniya-nadar-college- | — | — |
| #48 lovely-professional-university-pha | 0 | 0 |
| #49 nit-durgapur | 0 | 0 |
| #50 nit-silchar | 1 | 1 |

**4. Checks.** qa.py 0 failing / 4 variants on all 20 re-run colleges (+ Amity). Q-434 script (`batch_45.py`, 24 colleges): 0 without source, no_website_chip [], photo problems 0, $0; facts min 6, median 7. API diff: 381/381 non-batch identical (re-picked 1–25 colleges unchanged), index non-batch changed 0, 402 rows. Saved checks 4/4 PASS. **Full backend suite: 564 passed, 2 failed, 2 skipped** — the 2 (test_phase14 parallel resends, test_phase3 lock-after-5) hit HTTP 429 from the shared rate limiter during the long run; both pass alone (2 passed); not college code. Expectations updated: index 401 → 402, list rows 89 → 90, Amity in 39a's imported set; 42b picker expectation (a 2600 px tall tower is now kept).
**Release r-9b78867b38f579ce**: 401 colleges, 514 versions, 0 test, 0 keys in test folders; scratch double-load: counts = manifest, live equal, 0 missing keys (402 checked), second load "already applied", 0 changed.
batch_workflow.md standing rules: + city ↔ district (P131), affiliated / autonomous home-page type line, portrait ≥ 1080 px, long names / public_id / failed status, shared initials.

| Q | Final |
|---|---|
| Q-441 | 0 |
| Q-442 | 0 |
| Q-443 | min 6, median 7 |
| Q-444 | 24 / 25 (SSN held) |
| Q-445 | $0.00 |
| Q-446 | 0 |
| Q-447 | 0 |
