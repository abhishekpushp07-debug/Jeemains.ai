# Phase 1.1 MCC college data — progress (plan v9)

Scripts live here; working files in /tmp/wc_mcc (rebuilt from object storage/MCC if /tmp is wiped); results in Mongo.
Run order for a new round or year: register.py → docs.py (add the round to DOCS/SEATS) → read_b.py → read.py (check) →
compare.py → matrix.py → joined.py logic (2026 codes) → seats.py → colleges.py → totals.py → publish.py → spot.py →
fees.py → rules.py. Nothing is deleted: a new build is added; the shown build is the newest one whose checks pass.

| Pocket | Script | State |
|---|---|---|
| 1 Every MCC document listed | register.py → register.json (587 PDFs) | done |
| 2 Safe copy | docs.py → `wc_college_docs` + object storage `witcircle/college/mcc/<year>/<sha>.pdf` | done: 19 round results, 17 Round-1 seat matrices, 2026 joined list (codes) |
| 3 Every row read | read_b.py (rules + words, fast) for all 19; read.py (table engine) as the second read | B done; A done for 5 of 19, the rest running in the background (one doc at a time, nice 15); compare_watch re-compares every 5 min |
| 4 Upgrade rounds | seats.py: held seat at the end of each round, nobody twice | done (2025: 4 kept seats missing from MCC's own R1 list, logged as problems) |
| 6 + 13 Totals and seats per college | matrix.py (2026 long, 2024/25 wide) + totals.py | done: R1 given ≤ matrix at every college, every year; 0 matrix seats unplaced; 2026 matrix = 31,728 seats (MCC's total) |
| 7 One college, one name | colleges.py: MCC code (stable across years) from matrices + 2026 joined list; word match and 1 hand alias marked for review | 639 colleges, 6 without an MCC code (new colleges seen in one year), 0 without a state |
| 8-10, 16 Courses, quotas, categories, who may take a seat | words.py + rules.py → `wc_college_quotas` (30) | done |
| 11 + 20 Opening/closing ranks, every number traced | publish.py → `wc_college_cutoffs` under build `mcc-20261213-104909` (32,034 rows, all with document + page) | done |
| 14 + 15 Fees and bonds | fees.py → `wc_college_money` + bond PDFs (kind "bond") | 631 colleges on MCC's portal: college fee and hostel fee "Not Available" for all 631 in 2026 → "not published"; 349 bond documents being kept; bond amounts to be read twice later |
| 17 Colleges MCC lists but does not allot | rules.py → `wc_college_notes` MCC:AFMC (bulletin p. 43) | done |
| 18 Marks for each rank | publish.py (NTA curve of backend/wc_rank_estimate) for main rounds of 2025/2026 | done (2024 has no NTA curve: none shown) |
| 21 Checks | compare.py (two reads) + spot.py (third look: 50 random closing ranks per round found on their own PDF page) | spot: 19/19 rounds all found (rank-only where MCC prints no serial: 2024 R3, 2025 R3, 2026 R2, R3) |
| 22 Owner review | backend/wc_college.py + control room section "NEET college data" (/api/owner/witcircle) | done: coverage, rounds, numbers with page links, hold/release with reason and history, tools switch |
| 23 On the phone | GET /api/college/neet/pack (cats, have=build) | done, closed (423 SOON) until MCC + 36/36 states/UTs covered |

Facts found:
- MCC ran R1, R2, R3, Stray, special strays (2024: three; 2025: one), Round 5 BDS/Nursing (2025, 2026 with special stray), Round 6 (2026). A second MBBS stray round of 2026 was announced on 9 Dec 2026 (choice filling open; result to be added when published).
- 2026 R1 and R2 have only revised provisional results (labelled); all other rounds final.
- 2024 ranks are decimal for ties (1.01 …); kept as written, sorted as numbers.
- MCC prints no serial-number column in 2024 R3, 2025 R3, 2026 R2 and R3.
- 2026 allotment lists call Jamia's own NRI seats "Non-Resident Indian"; the matrix calls them Jamia NRI (JN): mapped to JN.
- MCC bulletin 2026 pp. 9, 52: fee/stipend/bond details are given by colleges; MCC takes no responsibility.

Still open in 1.1: read.py for the remaining 14 documents + their comparison; bond amounts (two reads); the 2026 second
stray round's result when MCC publishes it; owner review of the 6 colleges without a code and the place-word merges.
