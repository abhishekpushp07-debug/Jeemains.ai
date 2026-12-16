# Phase 54 report: medical 76–100 + the final held sweep (the last batch)

Release **r-fb8a2a200968ecba** (`release check` ok: every sha256 matches; double-load test passes). Engineering is frozen; Metro was not restarted (qa used the `/tmp/web53` export; the college page code hasn't changed since).
Backend restarts (data/template changes; none during qa): 01:50, 02:08, 02:13, 02:58 UTC.
Summary of all 100 positions: `/app/memory/product/colleges_program/medical_100_summary.md`.

## Batch medical_top200 76–100: 24 / 25 live
- **Types:** 25 NMC seat-matrix rows (management and state columns) added to `types_official.json`, each verified against the NMC PDF. Rows whose name runs over two lines are quoted in the PDF's text order.
- **Wikidata matching:**
  - ESIC names are now tried in their Wikidata form ("Employees State Insurance Corporation" = "ESIC").
  - A Wikidata label that names the city counts as being in that city ("ESIC Medical College, Faridabad" has no P131).
- **NEET ties:** 49 → 77 (the window now covers the top 100; manual exact MCC names for KMC Manipal and Chettinad).
  All 25 in the batch are tied, plus Medical College Kolkata.
- **Seats section** from each college's own NMC row (MBBS seats 2026–27): 28 colleges (the 25 + 3 from the sweep), batch-scoped.
- **Other sections:**
  - Updates, Hostel life and Campus life for every college with its own section.
  - Photo slots under the city / shared-name rules: vision **$0.0165**.
  - Fees: no new official fee found. Official fees remain at **10** colleges; the Phase 52 report said 12, which was a miscount.
- **ESIC Hyderabad (#83) is held as too thin.** It was imported, but its only section was the MCC cut-off: no Wikidata item or website was found. Its story is withdrawn and recorded as an `owner_hold` in held_official.json. Our list spells the city "Hyderbad"; the gazetteer now maps that spelling.

## Held sweep (one retry each, official sources only)
| Pos | College | Result |
|---|---|---|
| 10 | KMC Manipal | **live**: re-qualified by coverage. The draft has 6 sections with real facts (MCC admission now found), so the owner's "too thin" hold is marked `lifted` with its reason (held_official.json). Type: UGC deemed-university list (MAHE). |
| 41 | Medical College Kolkata | **live**: NMC row WB/012/G/1 "Govt. Medical College, Kolkata" |
| 49 | Chettinad | **live**: NMC lists it under Kanchipuram. Kelambakkam is in Chengalpattu district, carved out of Kanchipuram in 2019; the gazetteer maps Kelambakkam → Chengalpattu / Kanchipuram / Chennai. MCC tie "Chettinad Hos. and Res. Inst., Kancheepuram". |
| 2 | PGIMER | held: still 5 sections with real facts (no MBBS, so no MCC admission or Updates); 6 needed |
| 24 | KIIT (KIMS) | held: still 5 sections with real facts |
| 5 | SGPGIMS | held: no official line states the type (its home page names only the SGPGIMS Act 1983); sgpgi.ac.in unreachable |
| 17 | Sree Chitra | held: needs its official short brand; sctimst.ac.in disallows robots |
| 66 | ABVIMS | held: needs its official short brand; rmlh.nic.in and abvims.edu.in unreachable |
| 44 | GCRI | held: no MBBS (stays held) |
| 62 / 65 / 67 | duplicates of live #34 / #41 / #45 | held |
| eng 20 | Anna University | dry run only, **not imported**: it now passes the check (recorded) |
| eng 68 | PSG CT | dry run only, not imported: type still unknown |

## Search
- Multi-word medical search for the new colleges:
  - "MGM Indore", "RNT Udaipur", "Andhra Visakhapatnam", "LLRM Meerut", "KMC Manipal", "Medical College Kolkata", "ESIC Faridabad" each find their college first.
  - "Chettinad Chennai" also works: `city_alt` now splits "Kelambakkam, Chengalpattu District".
- Engineering: old vs new over 1,576 queries, all identical.
- Low: #97 is listed as "Government Medical College, Mumbai" (NMC: Grant Medical College), so "Grant" alone doesn't find it.

## NEET rail
90 colleges in list order, the last four #97–#100 (the test fixture is hidden).

## Checks over ALL live medical colleges (91 at check time; 90 after #83 was held)
| Q | Result | |
|---|---|---|
| Q-521 values without a source | 0 over 91 colleges (`proof/q434_all_54.py`) | met |
| Q-522 failing tabs (qa, both modes, 4 variants) | story 91 / 5,776 / 0; in place 91 / 5,412 / 0 | met |
| Q-523 Q-488 checklist | 0 over 91 colleges / 1,353 tabs | met |
| Q-524 live medical in 1–100 | **90 / 100** (Must 80, Plan 88) | Plan met |
| Q-525 cut-off ≠ Rank (deep links) | 0 | met |
| Q-526 photo errors | recheck after the batch: 0 withdrawn; city and shared-name rules active | needs root's independent check of 6 random |
| Q-527 AI $ for medical 1–100 | vision $0.1817 (ledger) + image set $1.608 = **$1.79** ($0.020 per live college; Plan ≤ 5) | Plan met |
| Q-528 engineering changed | 0 (100 colleges / 1,200 sections) | met |

Tests:
- Backend suite (nice): 633 passed, 2 skipped. 5 failed:
  - 3 release tests, only because the release wasn't exported yet;
  - ESIC Hyderabad had no Hostel/Campus life (now held);
  - the NMC Seats test, which now skips colleges whose own NIRF Courses section takes precedence.
- After export and these fixes: the 6 affected files, 45 passed.

Held (10):
- 2 PGIMER: too thin
- 5 SGPGIMS: type
- 17 Sree Chitra: short brand
- 24 KIIT: too thin
- 44 GCRI: no MBBS
- 62, 65, 67: duplicates
- 66 ABVIMS: short brand
- 83 ESIC Hyderabad: too thin

Testing agent iteration_75: everything passed (13/13 new tests). It raised 5 small content points:
- **Fixed:** "Sardar Patel Medical College ()" captions. `clean_caption` now drops empty brackets, and the stored captions were tidied (Bikaner; also Lady Hardinge).
- **Fixed:** "1 PwD seat" now reads in the singular (new template `admission.pwd_seat`).
- **Open (low):**
  - MGM Indore's hero chip "36 MBBS seats (MCC R1)" counts PwD seats; the Admission card's "AIQ R1 35" does not.
  - The rail's "NIRF #n" badge shows no year (Rohtak's #49 is from 2023).
  - The NEET list header counts the preview's test fixture and the held rows (the list shows them as well).

## Polish pocket (medical path only)
- **Seats consistency.** The hero chip, the Admission card and the Courses line now use one count: the main MCC quota's seats in its first round, PwD included (`mcc_seats`).
  - They share one label: hero "36 AIQ seats (MCC R1)", card "AIQ seats · R1" (MGM Indore was 36 vs 35).
  - The label says "AIQ seats", not "AIQ MBBS seats": the longer label wrapped and pushed the Chengalpattu card 8 px over at 340 px. The Courses sentence still says "AIQ MBBS seats".
  - Checked on 65 colleges with a hero seats chip: 0 mismatches.
  - The Courses card drops the seats tile when it already has UG and PG tiles (a third tile cut the label at 340 px); its line still states the count.
- **Seats card loading:** a skeleton the size of the final card (headline, a line, two number tiles, the visual). It shows while a medical section loads and while the medical chunk loads (LeadBody fallback), never an empty glass card with "Loading…".
- **NEET rail badge:** "NIRF '25 #n" from the index's new `nirf_year`, medical rows only (Rohtak shows '23).
- **NEET list header:** counts live, non-test colleges only.
- **Also fixed:** the list's typo "Medcial" for #93 shows as "Medical" (`fix_names`).
- **Checks:**
  - qa.py: in place for all 90 live colleges (5,400 tabs) and story mode for 19 (1,264 tabs), 4 variants, **0 failing**;
  - Q-488: 0 (90 colleges, 1,350 tabs);
  - deep links: 0;
  - browser check of MGM Indore and Greater Noida with the section API slowed: skeleton shown, no "Loading…" text, then the hero and card both show 36 and 15;
  - engineering diff: 0 (and no `nirf_year` on engineering rows);
  - backend suite (nice): 647 passed, 2 skipped. 4 failed: 3 release tests (release not yet exported) and one flaky test, all passing after export.
- **Final release: r-11f99b0612e41119** (check ok, double-load passes).
