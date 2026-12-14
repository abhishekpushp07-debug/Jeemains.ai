# Phase 2 report: content copy + syllabus backbone + Stories row (10 Dec 2026)

## Commands (build time; idempotent; nothing is ever deleted or dropped)
```
cd /app/backend
OUT=/tmp/ncert ./content_build/fetch_ncert.sh           # official NCERT chapter PDFs (resumable)
python -m content_build.build_syllabus                   # writes data/syllabus/{jee,neet,bitsat}.json (checked in)
python -m content_build.verify_subtopics                 # each subtopic's section number + heading found in its NCERT PDF (969/969)
python -m content_build.copy_content                     # cards, Rapid Fire tables, art, Rank files -> our Mongo / data folder
python -m pytest tests/test_phase2.py -q                 # 16 checks
python3 /app/scripts/phase2_perf.py                      # Q-22 p95
```
The copy has run 3 times. Re-runs add 0 cards (`upserted: 0`).

## Counts: source vs ours (stored copy, every field unchanged)
| Exam | Subject | Source (unique ids) | Ours |
|---|---|---|---|
| JEE | Physics | 5292 | 5292 |
| JEE | Chemistry | 4492 | 4492 |
| JEE | Mathematics | 4046 | 4046 |
| NEET | Biology | 2898 | 2898 |
| NEET | Physics | 2610 | 2610 |
| NEET | Chemistry | 2095 | 2095 |
| BITSAT | English | 1416 | 1416 |
| BITSAT | Logical Reasoning | 912 | 912 |
| **Total** | | **23761** (26623 rows; 2862 ids present in both banks) | **23761** |

- Rows the two banks shared by id (NEET Biology, 2862) were kept once: the first-seen copy (rapidfire/cards).
- The other copy's differing fields are recorded under `wc.also_in`: `syllabus` "NEET UG", `exam`, `source_card_id`, `provenance`.

## Served per exam (REQ-117b, own + shared)
| Exam | Subject | Own | Shared | Total |
|---|---|---|---|---|
| JEE | Physics / Chemistry / Maths | 5292 / 4492 / 4046 | 0 | 13830 |
| NEET | Physics | 227 | 5292 | 5519 |
| NEET | Chemistry | 217 | 4492 | 4709 |
| NEET | Biology | 2898 | 0 | 2898 |
| BITSAT | English / LR | 1416 / 912 | 0 | 2328 |

- **Shared:** all JEE Physics and Chemistry cards are shared, because every JEE Physics and Chemistry backbone chapter is also in the NEET (UG) 2026 syllabus. NTA and NMC now publish the same Physics and Chemistry unit lists. There are 0 JEE-only Physics/Chemistry chapters, so 0 cards are left JEE-only.
- **Duplicates:** 4261 NEET Physics/Chemistry cards ask exactly the same question (same prompt, options and answer) as a JEE card. Each was a copy made with its `source_card_id`. They are kept stored, but marked not served (`wc.served: false`, `wc.duplicate_of`), so each question is served once. The other 444 are NEET's own.
- **Later (F-49):** NEET Biology grows to about 10,000 at the content stage. No Universal Key is used now.

## Linkage and brand
- **Linked:** 23761 of 23761 cards (100%). **Unlinked: 0.**
  - Rapid Fire chapters map to backbone chapters through `content_build/syllabus_spec.py` (RF_LINK).
  - Where one Rapid Fire chapter spans two NCERT chapters, topic keywords decide the link. For example Kinematics goes to Straight Line or Plane, and Electrostatics to Charges & Fields or Potential & Capacitance.
- **Brand-flagged:** 0. No card field mentions the old brand; checked by the copy and by grep over the source. The serving path still replaces any such word with "Wit Cards" (`features/content/service.py: scrub`).

## Rank files and Rapid Fire tables
- **Rank files:** 9 files copied to `backend/data/rank/`, all with identical sha256 (recorded in the report).
- **Rapid Fire tables:** stored in Mongo `content_tables`:
  - `store_items`, `avatars`, `quests`, `bot_players` (names; always shown as bots), `rewards` (badges, streak milestones, diamond rush, cup gems, friend prizes) and `art_manifest`
  - plus NEET diagrams and the reference chapter/syllabus/class tables kept for provenance
- **Art:** 37 art files copied to `backend/data/rapidfire/art/`.
- No Rank or Rapid Fire logic was ported.

## Syllabus backbone
- **Sources:** each one's PDF and text are kept in `memory/product/phase2/sources/`.
  - **JEE:** NTA, *Syllabus for JEE (Main) 2027, Paper 1*, released 24 Oct 2026 with the JEE (Main) 2027 Information Bulletin. https://jeemain.nta.nic.in/document/syllabus-2027/
  - **NEET:** NMC (UGMEB), *Syllabus for NEET (UG) 2026*, public notice of 22 Dec 2025. https://nmc.org.in/whats-new/download/431. This is used until the 2027 syllabus is out.
  - **BITSAT** (internal, not served by the API): BITS Pilani BITSAT-2026 brochure, Part III.
  - **Subtopics:** rationalised NCERT chapter PDFs from ncert.nic.in. Each chapter records its PDF code, URL and sha256.
  - **Checked:** 2026-12-10, on every chapter.
- **Chapter counts:**
  - JEE: Physics 29, Chemistry 21, Mathematics 25 (75 in total).
  - NEET: Physics 29, Chemistry 21, Biology 32 (Botany 17: 10 in Class 11, 7 in Class 12; Zoology 15: 9 and 6), 82 in total.
  - BITSAT: 6.
- **Ids:** stable, `<exam>-<subject>-<class>-<slug>` (e.g. `neet-phy-11-laws-of-motion`). Subtopic ids are `<chapter id>-sNN`.
- **Subtopics:** 969 NCERT-section subtopics, all confirmed against the PDF text, plus 36 subtopics for the three syllabus-only chapters, taken from the syllabus wording.

## API (Q-22, Q-23)
- **Payload:** the syllabus is 17.1 KB gzipped for JEE (108 KB raw) and 19.0 KB for NEET (124 KB raw). The limit is 80 KB.
- **Response times:** measured externally through the preview URL, keep-alive, 100 calls each.

| Route | p50 | p95 |
|---|---|---|
| syllabus JEE | 102 ms | 117 ms |
| syllabus NEET | 101 ms | 115 ms |
| chapter | 90 ms | 99–105 ms |
| report | 181 ms | 193 ms |

- **Caching:** a weak ETag on every answer, 304 on `If-None-Match`, gzip through the middleware.
- **Indexes:** `id` (unique), `wc.chapter_id`, `wc.links`, `wc.exam`+`subject`, `wc.exams`+`subject`.
- **OpenAPI:** lists `/api/content/syllabus`, `/api/content/chapters/{chapter_id}` and `/api/content/report`.

## Stories row (REQ-136..140)
- JEE has 6 rings and NEET has 8, each subject as Class 11 then Class 12. Labels are the subject on line 1 and "Class 11" / "Class 12" on line 2.
- The row scrolls sideways at a fixed height: 112 px at 390 wide, 108 px at 340.
- The ring look, the Soon tag and the tap note are unchanged. The subject icon replaces the old formula/concept glyph; Botany is a leaf and Zoology a paw, from the same line-icon family.
- **Server:** `stories_by_exam` was added beside the old Phase 1 row, which is kept unused. **App:** a built-in copy draws when offline.
- Nothing else on Home changed.

## Tests
- **pytest:** 26 tests in my suites (Phase 1 + Phase 2) all pass.
  - The two Phase 1 story assertions were updated to the superseded row shape; the tests were not deleted.
- **Testing agent, iteration 8:** all passed, covering backend spot checks, the Stories row in both exams × 2 sizes × 2 themes, offline, the exam switch, and a light Phase 1 regression.
- **No-old-app guard:** 0 hits.

## Decisions and deviations
1. **"Exactly the chapters in the official syllabus":**
   - Each chapter is a rationalised NCERT chapter inside a syllabus unit.
   - Three official units have no rationalised NCERT chapter and are kept as their own chapters with `ncert: null`:
     - p-Block Elements (Class 12, before d- and f-Block, where the old NCERT book had it)
     - Principles Related to Practical Chemistry (end of Class 12)
     - Experimental Skills (end of Class 12 Physics)
   - Two NCERT chapters are left out of JEE Mathematics because they are outside the JEE Main 2027 syllabus: Linear Inequalities and Linear Programming.
2. **Subtopics** are the rationalised NCERT sections, without "Introduction".
   - Sections clearly outside both syllabi are dropped: Corrosion (Electrochemistry), Bonding in Metal Carbonyls, and Carcinogenicity and Toxicity (Hydrocarbons).
   - A finer section-by-section syllabus filter can be added when the subject feature needs it (Phase 4).
3. **Botany / Zoology** follows the usual NEET paper split; the NMC syllabus lists Biology as one subject. Cell, Cell Cycle and Living World are Botany; Biomolecules is Zoology.
4. **Placement and mapping calls:**
   - "Logarithms" (Rapid Fire) is linked to Class 11 Relations and Functions, since no NCERT chapter exists for it.
   - Plane-related 3D cards are linked to Class 12 Three Dimensional Geometry.
5. **BITSAT cards** get an internal BITSAT backbone (6 brochure areas), so every card is linked. The public API still accepts only JEE or NEET.
6. **Duplicate rule (REQ-117b):** the NEET copy that duplicates a JEE question is stored, not deleted, and flagged not served.

## Package id
- `com.emergent.witcards.kt2g15` (Android package and iOS bundle id in app.json). It is fine to keep: it is unique, valid and already used by the Emergent build flow.
- It can only change before the first Android build. A cleaner id such as `com.witcards.app` would only matter if the owner wants a brand-looking Play Store URL. Recommendation: keep it.
