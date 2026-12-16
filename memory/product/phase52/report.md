# Phase 52 report: two bug fixes, then medical colleges 26–50

Release **r-ff6471056c4418d5** (`release check` ok: every sha256 matches; double-load test passes).
Engineering frozen (Q-494/Q-511 diff 0 over 100 colleges / 1,200 sections). Metro not restarted.
Backend restarts (needed to pick up data and template changes; no user impact): 21:52, 21:56, 21:57, 22:17, 22:18, 22:25, 22:34 UTC.

## 1. Bug fixes (done first)

### HIGH: wrong photo on Saveetha (REQ: exact college, India, its own city)
- Cause: `name_parts` split "Saveetha Institute of Medical **and** Technical Sciences" into "Technical Sciences".
  That phrase alone matched a Commons file from Włocławek, Poland.
  Fix: a name part made by splitting on "and" must contain a place word (Hospital, College, Institute…) to count on its own.
- New photo rule in `research/medical_photos.py`, used for every candidate and every live photo:
  - title or categories must name the college; files from its own category or P18 are the only exception;
  - title, categories and description must not name another country (`ABROAD`; also Polish and other diacritics);
  - the GPS point, when there is one, must lie inside India;
  - the file must not name another Indian city from the city list.
- `medical_photos recheck`: re-reads Commons metadata for every live medical photo. It only withdraws photos and never adds any.
  It is outage-safe: if the metadata can't be read, the photo stays.
  - First pass, 20 live colleges: Saveetha's Polish photo was withdrawn. Its Campus story had no other valid photo, so the story is withdrawn ("coming soon").
    One Madras Medical College photo ("GH Chennai") was also withdrawn, because its title doesn't name the college.
  - Second pass, 42 live colleges (21 with photos, 51 photos): 1 more withdrawn.
    Proof: `proof/photo_rule52.json`. The second pass's output file replaced the first pass's.
- Testing agent (iteration_71 re-run): no Włocławek or Poland anywhere, and 0 of the 43 campus sections names a foreign place.
  Its note that the `U.S.` pattern could never match is fixed.

### MEDIUM: Updates missing for non-MCC colleges
- `updates_story` now publishes for a non-MCC college with:
  - NEET (NTA);
  - its own admissions page (`own_admissions` in `templates/medical_copy.json`, URL status 200 on the check date) and/or the state counselling link from the template.
  - If it has both, the state link gets its own second tab, as for MCC colleges, so the card fits 340 px.
- Pages:

  | College | Own admissions page | State counselling |
  |---|---|---|
  | CMC Vellore | admissions.cmcvellore.ac.in | Tamil Nadu (tnmedicalselection.net) |
  | Amrita | amrita.edu/program/m-b-b-s/ | none, by design (below) |
  | NIMHANS | nimhans.ac.in/academics/admissions | none |
  | St John's | own admissions page | none |
  | Ramaiah | msrmc.ac.in/admissions | none |

- Amrita's record says Coimbatore, but its MBBS is taught at Kochi, and it is a deemed university.
  So its Updates show no state link (`no_state`, an issue the testing agent raised).
- The testing agent confirmed all 3 colleges, with no mcc.nic.in links, and that the card fits 340×720 in both modes.

## 2. medical_top200 26–50
- Imported: 22 of 25 (Q-507: Must 18, Plan 22, met).
  - The batch run imported 5 colleges.
  - 17 were held on management type; they were imported after adding official NMC seat-matrix types to `types_official.json`. Each quote comes from the NMC MBBS matrix PDF.
- About was held for every college: the Type fact text was longer than 24 letters. Fixed in two ways:
  - short official type text;
  - the pocket drops facts over 24 letters instead of holding the whole section (medical only).
  - All 22 were re-run, and About is published for all 22.
- **Held (3), official sources only:**

  | Position | College | Why held |
  |---|---|---|
  | 41 | Medical College Kolkata | no matching NMC row |
  | 44 | GCRI Ahmedabad | cancer institute with no MBBS, so not in the NMC matrix |
  | 49 | Chettinad | NMC gives Kanchipuram, the list gives Kelambakkam: the cities don't match |

- NEET ties went from 22 to 30. The tie window was extended to the top 50.
  8 colleges were tied by hand to their exact unique MCC institute name (`MANUAL_TIES`): AMU, KMC Mangalore, JSS, SMS, MGMCRI, BJ, Osmania, GMCH.
  Search and the NEET rail show all 22 (index list_pos 26–50, has_content).
- Photo slots for the 22 under the new rule: 2 have at least 3 own-photo slots. Vision cost **$0.0388** in total.
- Official fees added (now 12 colleges):

  | College | Fee | Source |
  |---|---|---|
  | KMC Mangalore | ₹71,00,500 whole course, 2026 admissions | manipal.edu |
  | AIIMS Patna | ₹13,956 at admission, 2025 | aiimspatna.edu.in PDF |
  | GMCH Chandigarh | ₹24,979 a year, NEET 2026 prospectus | gmch.gov.in |
  | BJ Ahmedabad | ₹25,000 a year, as published | bjmcabd.edu.in |

  The Fees tab now supports whole-course and paid-at-admission documents.
- 340 px fixes found by qa:
  - the PwD tab no longer repeats the rounds line;
  - a long second quota (DU) shows its non-PwD rows;
  - the non-MCC Updates card puts the state link in its own tab.
- Updates are still missing for 4 colleges:
  - ILBS: PG only, no MBBS;
  - Jamia Hamdard: TLS error on its own site;
  - JNMC Belagavi: 403;
  - KEA (Karnataka) is unreachable from the server.

## Q results
| Q | Result | Must / Plan | |
|---|---|---|---|
| Q-503 no-source values | 0 (batch_52.py) | 0 | met |
| Q-504 failing tabs | story 27 colleges / 1,879 tabs / 0; in place 27 / 1,780 / 0 (22 new + 5 changed, 4 variants) | 0 | met |
| Q-505 Q-488 checklist | 0 over 42 colleges / 713 tabs | 0 | met |
| Q-506 sections per imported college | median 9 | ≥ 9 / ≥ 10 | Must met, Plan missed |
| Q-507 imported | 22 / 25 | ≥ 18 / ≥ 22 | Plan met |
| Q-508 cut-off differing from Rank | 0 (319 links, Q-491) | 0 | met |
| Q-509 photo errors | automatic rule: Saveetha + 2 others withdrawn; testing agent found 0 foreign | 0 | needs root's independent check of 5 random + Saveetha |
| Q-510 AI $ per college | $0.0388 / 22 = $0.0018 | ≤ 0.50 / ≤ 0.05 | Plan met |
| Q-511 engineering changed | 0 (100 colleges, 1,200 sections) | 0 | met |

Backend suite (nice): 600 passed, 2 skipped, 3 failed only because the release wasn't exported yet. After export, those 3 plus the Phase 51/52 tests: 47 passed.
New tests:
- `tests/test_phase52_medical.py`
- `tests/test_phase52_public.py` (added by the testing agent)

Cost: **$0.04** in total (vision only; imports use templates and official data, with no paid model calls).

Known low-priority points (testing agent):
- the source chip says "Official website" on Amrita and NIMHANS but shows the domain on CMC;
- the in-place reader's page dots are smaller than 44 px (an old pattern).
