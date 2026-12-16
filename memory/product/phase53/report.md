# Phase 53 report: Phase 52 fixes first, then medical colleges 51–75

Release **r-245eadda84379403** (`release check` ok: every sha256 matches; double-load test passes). Engineering frozen; Metro not restarted
(web export `/tmp/web53` only for qa). Backend restarts (data/template changes): 22:51, 23:31, 23:37, 23:49, 00:08, 00:50 UTC.

## Fixes (root iteration_72, then testing agent iterations 73 and 74)

### 1. HIGH: photos of another city on colleges with shared names
- **Gazetteer** (`research/gazetteer.py`, cached at `data/colleges/gazetteer_in.json`):
  - one Wikidata Query Service query gives 1,493 Indian cities and districts with their labels, aliases and P131;
  - a CTO list of spelling variants (Ahmadabad/Ahmedabad, Mangalore/Mangaluru, Bangalore/Bengaluru…);
  - a one-way `INSIDE` list of localities inside a city (Sion → Mumbai, Kelambakkam → Chennai).
  - `same()` counts places as the same when they share an item, are variants, or one is P131 inside the other.
  - State names are not cities ("AIIMS Bhubaneswar, Odisha" is fine).
- **Rule** (`medical_photos.city_rule`), used when adding photos and in `recheck`:
  - Reject a photo whose title or categories name a city or district other than the college's own (or a place in its own name).
  - **Shared or generic name** (the name's core, without places, punctuation or "& Hospital", is used in more than one place across our lists and the MCC dataset, prefix included): keep the photo only if it names this city, or comes from the college's own Commons category.
  - A Commons category counts as the college's own only when it names its city, or no other live college has it. If several do, the first in list order, the main campus, keeps it. This came from iteration_73: JIPMER Karaikal's item points at the main JIPMER category.
  - Schools are rejected ("AMU City School").
  - GPS outside India is rejected (Phase 52).
- **Recheck of every live medical photo** (withdraw only; outage-safe, so a photo stays if Commons can't be read). Removed:

  | College | Photo | Why |
  |---|---|---|
  | GMCH Chandigarh | "Govt. Medical College Hospital Parippally, Kollam" | Kollam; Campus withdrawn |
  | BJ Ahmedabad | "B J Medical College, Pune" | Pune; Campus withdrawn |
  | JNMC Belagavi | "Jawaharlal Nehru Medical College, Ajmer" | Ajmer; Campus withdrawn |
  | AMU | "AMU City School" | a school |
  | BHU | "School of Biotechnology, Banaras Hindu University" | not medical |
  | JIPMER Karaikal (new) | "JIPMER admin block", "JIPMER IMCH" | Puducherry campus photos; Campus withdrawn |
  | BMCRI (new) | "Jyotsna Srikanth at the BBC Proms concert, 2011" | not the college |
  | Kilpauk (new) | "Pradharshini'13 stage" | does not name the college |
  | GMC Srinagar (new) | "GMC Srinagar" | does not name the college (shared name) |

- **Wrongly withdrawn by intermediate runs, restored the same hour** to their exact earlier version:
  - AIIMS Bhubaneswar: "Odisha" was briefly counted as a city;
  - JIPMER Puducherry and UCMS: the first version of the category rule was too strict.
- Proof files: `proof/photo_rule_*.json` (one per run, never overwritten).
- Story diff against release r-ff6471056c4418d5:
  - colleges outside the batch: only the 5 campus withdrawals above (GMCH, BJ, JNMC, AMU, BHU);
  - engineering: 0 changes.

### 2. MEDIUM: NEET search for a short name plus a city
- The medical index rows carry `city_alt`: one-word spellings of the city.
  - Wikidata names only when close to the name (difflib ≥ 0.75), so no "coel" for Aligarh;
  - plus the CTO variants;
  - a locality maps to its city one way only (the testing agent found "kelambakkam" on every Chennai row; fixed).
- `search.ts`: on medical rows, a query of 2+ words matches when every word hits:
  - a name word,
  - an alias,
  - the name's initials ("Kasturba Medical College" → kmc; "B. J." → bj),
  - or a city spelling.
- "GMCH Chandigarh", "BJ Ahmedabad", "KMC Mangalore" (also "KMC Mangaluru", "BJ Ahmadabad") each return the right college first.
- Engineering rows have no `city_alt`, so the new branch never runs for them.
  Old vs new `rank()` over the engineering index, for every short name, alias, short + city and city: **1,576 queries, 1,576 identical**. `test_phase32_search` passes.

### 3. Phase 52 low items
- **Updates source label:** a medical Updates tab always names its admissions source by its domain, plus the Official website chip when the college has one. Before, Amrita/NIMHANS showed "Official website" while CMC showed the domain. Medical only.
- **Page dots** (medical in-place reader): each dot is a 16 × 44 pressable with 14 px slop either side, so the touch area is 44 × 44.
  Neighbouring touch areas overlap: dots are 16 px apart (testing agent note).

### Found during the work
- **NEET Top rail:** it now also takes the list's live colleges without an NIRF rank (#51–75), in list order.
  - The heading reads "TOP NEET COLLEGES"; a card without a rank shows "LIST #n", not "NIRF #null" (iteration_74).
  - The `test-` fixture is hidden from the medical rail.
  - JEE rail unchanged.
- **Kottayam Contact:** with a 26+ letter domain the city line is dropped, so the card fits 340 px. Only Kottayam is affected.

## Batch medical_top200 51–75
- **Imported: 21 / 25.** Each position ran singly. Inputs:
  - 14 NMC seat-matrix types (management and state columns) added to `types_official.json`;
  - the state from that verified row when the list has none (AFMC, ACMS, Seth GS, LTMMC);
  - Wikidata matching now tries the city's other spellings (Bibi Nagar = Bibinagar, Deogarh = Deoghar, Rai Bareli = Raebareli), "&" = "and", "Govt." = "Government", and the NMC name.
- **Held (4):**

  | Position | College | Why held |
  |---|---|---|
  | 62 | GMCH Chandigarh | duplicate of live #34 |
  | 65 | Medical College Kolkata | no NMC row with its name |
  | 66 | ABVIMS & Dr RML Hospital | the official short name is over 60 letters |
  | 67 | BJ Ahmedabad | duplicate of live #45 |

- **NEET ties:** 30 → 49. 17 automatic; 2 manual exact MCC names: Seth GS, LTMMC.
  Not tied: AFMC and ACMS (MCC doesn't counsel them).
- **New Seats section** from each college's own NMC seat-matrix row (MBBS seats 2026–27, Total column), with its quote: 13 batch colleges only (`data/colleges/neet/nmc_seats.json`).
- **Updates:** 20 / 21. AFMC uses its own page afmc.nic.in/MBBSAdmission; ACMS is missing because its site is unreachable from the server.
- Hostel life and Campus life: 21 / 21.
- Fees: no official fee found for the batch yet.
- Photo slots: vision **$0.0284** in total (the pocket itself made 0 AI calls).

## Q results
| Q | Result | Must / Plan | |
|---|---|---|---|
| Q-512 no-source values | 0 (`proof/batch_53.py`) | 0 | met |
| Q-513 failing tabs | story 30 colleges / 1,896 tabs / 0; in place 30 / 1,776 / 0 (4 variants; the 21 new + 9 changed) | 0 | met |
| Q-514 Q-488 checklist | 0 over 63 colleges / 997 tabs | 0 | met |
| Q-515 sections per imported college | **median 7** | ≥ 9 / ≥ 10 | **missed (source-limited)** |
| Q-516 imported | 21 / 25 | ≥ 18 / ≥ 22 | Must met, Plan missed |
| Q-517 cut-off ≠ Rank | 0 (508 links) | 0 | met |
| Q-518 photo errors | automatic rule as above; testing agent: 0 other-city captions over 66 colleges | 0 | needs root's 5-random check |
| Q-519 AI $ per college | $0.0284 / 21 = **$0.0014** | ≤ 0.50 / ≤ 0.05 | Plan met |
| Q-520 engineering + non-batch medical changed | engineering 0; non-batch medical = only the requested photo withdrawals | 0 | met |

Why Q-515 was missed: colleges #51–75 have no NIRF Medical rank. That removes Rankings, Research and the NIRF Seats section, which Phase 50–52 colleges get from NIRF. Several also have no Wikidata item or no official website.

Tests:
- Backend suite (nice): 619 passed, 2 skipped. 3 release tests failed only because the release wasn't exported yet, and one flaky test (`test_phase14` parallel resends) passes on rerun. After export, all of these pass.
- New tests:
  - `tests/test_phase53_medical.py`
  - `tests/test_iter73_medical_photo_city.py` and `tests/test_iter74_jipmer_karaikal.py` (both added by the testing agent)
- Testing agent: iteration_73 (JIPMER found, fixed), iteration_74 (fix passes; NIRF #null found, fixed).

Low-priority notes:
- "kmc" alone finds only KMC Manipal (its alias); KMC Mangalore comes up with a second word.
- Some Wikidata spellings are not quite cities ("patan" for Patna).
