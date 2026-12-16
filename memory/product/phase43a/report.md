# Phase 43a: report (free-facts engine, DRY RUNS ONLY) — 15 Dec 2026, by mobile_dev

**Status: all pockets a–l done.** Nothing was written to live college data (all real colleges ran DRY; the never-downgrade
proof ran in a fresh scratch database). No AI anywhere: 0 calls, $0.00. Viewer.tsx, Home, Rapid Fire, Rank, Chapter
Stories untouched; the only viewer change is the "Official website" chip (tabs.ts + the Sources line in TabView.tsx).

## Numbers first
| Meter | Result | Must / Plan |
|---|---|---|
| Q-410 values without a source (10 dry runs, `proof/pocket_meter_43a.json`) | **0 of 316** | 0 / 0 |
| Q-411 AI $ per college (ledger: 10 runs + 2 batches of 25) | **$0.00**, 0 AI calls (cap $0.50 kept, no AI wired) | ≤ 0.50 / 0 |
| Q-412 wrong / duplicate matches (validator + 10 spot checks below) | **0** | 0 / 0 |
| Q-413 sections with real facts, pilots | IIT Bombay **8**, NIT Trichy **8**, VIT **6**; AIIMS New Delhi **7**, Madras Medical College **7** | ≥ 6 eng, ≥ 5 med / ≥ 8, ≥ 7 |
| Q-414 photos per sub-place / near-duplicates (IIT Madras, IIT Bombay, NIT Trichy, VIT) | max **1** per named sub-place, **0** near-duplicates picked | ≤ 1, 0 |
| Q-415 `pocket engineering_top200 1-25 --dry`, timed, with a stop after 4 + resume | **8.4 min** wall (504 s); 20 done, 5 held, 0 failed | ≤ 60 / ≤ 15 |
| Q-416 API diff vs the 42a snapshot (`proof/api_diff_43a.json`) | plain URL **382/382** identical; cover+sections **382/382**; problems 0 | 0 / 0 |
| Q-417 fit41 + contrast (qa.py), 340×720 + 390×844, light + navy | **0 failing**: IIT Bombay 16 tabs, test-engineering 29, test-medical 22, test-v3 72 | 0 / 0 |

Planned API additions (counted, not differences): `list_pos` on 70 index rows (46 + the 24 settled), and the Contact
stub's quick `website` on the cover.


## a. The 44 "needs match" (done)
- `python -m features.colleges.lists settle engineering` (also run by `build`). Rule (CTO): same city + a strong key.
  Our base colleges carry no NIRF id and no website, so the strong key that can be checked is the **Rank-data institute
  name** (base._rows(): the counselling list's own name), compared letters-only, whole / before a "-Place" detail /
  without the city; "BITS Pilani" counts as the acronym + city. City = same city (spelling aliases such as
  Tumkur/Tumakuru, Allahabad/Prayagraj, Agratala/Agartala) or the NIRF name itself names the base city (IIT Bhilai, NIRF city Durg).
- "new" only when no candidate shares a distinctive word (cities, state, common words and new/information/regional left out).
- **Result: 24 matched, 6 new, 14 still "needs match" with the reason written in the list.** List: 70 matched, 116 new, 14 needs match.
- #9 → nit-trichy, #11 → bits-pilani, #30 → dtu-delhi (as expected). Validator: OK, plus a new base check (matched id is a
  base college; a "new" id is not one): 0 problems.

## b. Wikidata extras (done) — `research/wikidata.py extras(qid)`
- founder (P112), motto (P1451, English first, else its own language), campus area (P2046: acres / hectares / km² / m²),
  students (P2196, the latest P585), the English description; each with the item URL as source.
- Famous alumni: the 200 most linked-to "educated at" (P69) items (Wikidata search `haswbstatement`, `incoming_links_desc`),
  English Wikipedia article required, ranked by sitelinks, up to 6, occupation (P106) if any; anyone with a "convicted of"
  (P1399) statement is left out (counted). Fests / clubs: items with part of / parent / organizer / affiliation = the college
  and an instance of festival / club / society. IIT Bombay: 6 alumni (Parrikar 27 sitelinks … Mansoor Khan 15), 0 fests/clubs.
- Access: the Wikidata Action API (api.php, as 42b already does: Wikimedia's sanctioned API, 1 request/s, our UA).
  query.wikidata.org (SPARQL) is disallowed by its robots.txt for us, so it is not used.
- City match: "<City> district" now counts as the city (Amrita: P131 "Coimbatore district").

## c. NIRF multi-year (done) — `research/nirf.py history()` + `parse_sheet`
- 2023, 2024, 2025 × Engineering|Medical, Overall, Research, University (+ the 101-150 / 151-200 band pages), matched by
  the institute number across category lists (IR-E-U-0306 = IR-O-U-0306), else exact name + city. IIT Bombay: 9 rows.
- Research pages have no data-sheet column: own row parser. `v2.RANKINGS` + "NIRF Research", "NIRF University".
- Data sheet: % placed = placed ÷ graduated in minimum time, per programme, latest year (IIT Bombay UG 4-yr 731/990 = 74%);
  sponsored research projects / funding agencies / amount and consultancy projects / amount (latest FY 2023-24).
- **Patents: Not available** — the 2025 Engineering / Overall and 2024 data sheets carry no patent table (checked); never guessed.

## d. Group-level official fees (done, none usable) — `research/fees.py`, `data/colleges/group_fees.json`, FEES.md
- Used only if the official document is on an allowed domain, readable as TEXT, and the stored quote is in it.
- IIT / NIT: the only official texts are refused (education.gov.in, pib.gov.in: HTTP 403) or scans / garbled OCR; council
  minutes do not state the amount. MCC publishes no fee list (its notices say so). So every Fees tab = "Not available" +
  Official website link. Way in for 43b: a hand-downloaded official copy via `net --add`, then `fees check`.

## e. Photo variety picker (done) — `research/commons.py pick()`
- Order: the college's own category, its sub-categories, then search hits; max 1 photo per sub-place (a sub-category such as
  "IIT Madras Research Park", or a place word of the title); no near-duplicates (title words ≥ 60% alike, or same author +
  overlapping words). `pictures._candidates` now records the category a file came from (one field, nothing else changed).
- Found in the dry runs and fixed: a file whose title names another list city is another campus (VIT Vellore's category
  had "VIT Bhopal University main academic block": now skipped, `another_city`); a sub-category named after a person or
  an event (Madras Medical College's "Lakshmi Sahgal") is not a campus subject (`not_a_place`).

## f. Types from Wikidata (done) — `engine.wikidata_type`
- Only an outright "instance of" label: deemed university → Deemed, private university/college → Private, state
  (public/technical) university → State Govt; medical: government medical college → Govt Medical, central university →
  Central University. Two different types named, or none → "type unknown" (held, never imported).

## g. MCC PwD rows (done) — `research/mcc.py`, MCC.md
- AIIMS New Delhi 2025 R1 Open Seat Quota: OBC **206** (33 seats), OBC-PwD 31,622; Open 48, Open-PwD 4,801; EWS 254, SC 644, ST 1,405, ST-PwD 296,155.

## h. Templates (done) — `features/colleges/engine.py` (pocket.run uses it; the 42c `pocket.draft` stays for its tests)
- About, Rankings, Courses, Admission, Fees, Placements, Opportunities, Campus Life, Campus, Contact, from fetched values only;
  a section with no fact is left out; Fees alone says "Not available" + Official website.
- Never-downgrade: `importer.import_text(..., keep_richer=True)` (the pocket only): a published section stays live ("kept")
  unless the new draft has at least as many sourced facts (`v3.sourced_facts`; a "Not available" link counts 0).
  Rollback: `importer --rollback ID --to 0` = before any import (earlier v1 content shows again); all versions kept.
- Viewer (REQ-1048): `tabs.ts officialSite()/withSite()` add an "Official website" chip to every tab's source line (photo tabs
  too) from the Contact section's website; the cover's Contact stub now carries `website` (router QUICK / v3.quick).
  `TabView.tsx` (Sources only): label + testID `college-story-official-site`; on photos the chip uses the white text colour
  (the link blue gave contrast 4.07 on the scrim). It is a Pressable link: the tap never reaches the tab-step responder.
  IIT Bombay's live data has no website (its Contact is "coming soon"), so it gets the link with its 43b Contact section.

## i. Batch mode (done) — `pocket <list> <a>-<b> [--dry]`
- Starts itself in the background (detached), one college at a time; state + numbers-only report
  `drafts/batch_<list>_<a>-<b>[_dry].json` written after every college; a re-run resumes at the first position not in it;
  a failed / held college is recorded and the batch goes on; a second runner on the same range is refused; ledger line per college.
- Found and fixed while measuring: the background child wrote its pid only after its first college, so a second
  `pocket … 1-25` started within those seconds was not refused (two runners overlapped for ~5 s, one was stopped before it
  wrote anything). Now the pid is written at once; test `test_batch_refuses_a_second_runner`.

## j. Meters
**10 DRY runs** (`proof/meter_43a.py` → `proof/pocket_meter_43a.json`):

| # | College | Type (source) | Fact sections | Tabs | Values / unsourced | NIRF rows | Alumni | Photos | s |
|---|---|---|---|---|---|---|---|---|---|
| eng 3 | IIT Bombay | IIT (base) | 8 | 24 | 58 / 0 | 9 | 6 | 4 | 31 |
| eng 9 | NIT Tiruchirappalli → nit-trichy | NIT (base) | 8 | 21 | 56 / 0 | 9 | 6 | 2 | 19 |
| eng 16 | VIT Vellore (new) | **held: type unknown** | 6 | 12 | 28 / 0 | 12 | 0 | 4 | 14 |
| med 1 | AIIMS New Delhi (new) | AIIMS (official name) | 7 | 18 | 38 / 0 | 9 | 6 | 4 | 26 |
| med 16 | Madras Medical College (new) | **held: type unknown** | 7 | 15 | 30 / 0 | 4 | 6 | 2 | 27 |
| eng 1 | IIT Madras | IIT (base) | 8 | 24 | 66 / 0 | 9 | 6 | 4 | 27 |
| eng 160 | Dr. D. Y. Patil Inst. of Technology, Pune (151–200 band) | held: type unknown | 1 | 2 | 2 / 0 | 2 | 0 | 0 | 7 |
| med 2 | PGIMER Chandigarh | held: type unknown | 5 | 12 | 24 / 0 | 4 | 6 | 0 | 25 |
| med 70 | Dr. B.S.A. Medical College, Delhi (MCC tier) | held: type unknown | 1 | 1 | 5 / 0 | 0 | 0 | 0 | 9 |
| med 55 | AIIMS Bibinagar | AIIMS (official name) | 1 | 2 | 9 / 0 | 0 | 0 | 0 | 11 |

- JRN-572 IIT Bombay: NIRF 2023–2025 in 3 categories (Engineering #3/#3/#3, Overall #3/#3/#4, Research #4/#4/#4); % placed
  UG 4-yr 74% (731/990, 2023-24), UG 5-yr 86%, PG 2-yr 65%; sponsored research 1,572 projects / ₹592.3 crore, consultancy
  1,255 / ₹125.2 crore (FY 2023-24); Wikidata: students 4,800, motto (Sanskrit), no founder / campus area on Wikidata;
  6 alumni; Fees "Not available" + iitb.ac.in (no group fee is citable: pocket d); official site iitb.ac.in in Contact.
- JRN-573 AIIMS New Delhi, MCC 2025 R1 Open Seat Quota: Open 48, EWS 254, **OBC 206**, SC 644, ST 1,405, then Open-PwD 4,801,
  OBC-PwD 31,622, ST-PwD 296,155. Fees "Not available" + aiims.edu.
- JRN-574 IIT Madras: 4 photos, all own category, sub-places: 1 hostel + 3 different main-campus subjects; the Research Park
  at most 1 (42c had 3 of 4). All CC BY / CC BY-SA with the author credited.
- JRN-575 VIT: Wikidata's only "instance of" is "engineering school" (and its P131 says Chennai, so the name + city match
  fails): held "type unknown"; its sections without facts are hidden; Fees hidden (no official site known).
- JRN-576 NIT Trichy targets nit-trichy (8 fact sections). Madras Medical College: matched to Wikidata / MCC through its own
  name without "& Government General Hospital" (`pocket.plain_name`); Wikidata says only "medical college in India":
  held "type unknown"; 7 fact sections.
- JRN-577 #160: only Rankings (2 band rows) has facts; everything else hidden; its report lists what is Not available.
- **JRN-578 batch** (`drafts/batch_engineering_top200_1-25_dry.json`): stopped after 4, re-run resumed at #5 (`resumed_at
  [5]`), 25 rows, 20 done / 5 held (type unknown: SRM, VIT, Anna University, SOA, Jamia Millia Islamia) / 0 failed,
  0 AI calls, $0, 504 s wall. Ledger: one line per college, all $0. (First run, kept as `_run1.json`: 1 failure, a
  KeyError in the alumni template, fixed.)
- **JRN-579 never-downgrade** (`proof/scratch_43a.py` → `proof/scratch_43a.json`, a fresh scratch DB; IIT Bombay's live v1
  sections copied read-only): campus, about, rankings, admission, placements, opportunities, contact published;
  **courses kept** (live 5 sourced facts > draft 3) and **fees kept** (live 4 > draft 0); campus_life untouched.
  `rollback --to 0` gives back exactly the earlier page (equal: true); `--to 1` brings the import back (all versions kept).
  Live DB counts identical before / after.
- **JRN-580**: #175 KLE Technological University (needs match) and #16 VIT (type unknown) run without --dry: both
  "refused" with the reason, the importer is not called, scratch counts unchanged.

## k. Regression
- API diff: above (Q-416). `/api/openapi.json`: 200. tsc + eslint (src/colleges, app/colleges): clean. Adapter test
  `tabs.test.ts`: 239 tabs of 7 colleges fit + new check: every tab of test-engineering (26) / test-medical (20) has the link.
- qa.py: above (Q-417). The first IIT Bombay run showed 14 tabs at 340 light (a lazy section still loading); the re-run
  shows 16 in all four, 0 failing (`proof/qa/iit-bombay_rerun`).
- Full backend suite: **517 passed, 2 skipped, 2 failed** (14 min 43 s), then both fixed / re-run:
  `test_phase42c_feed_api::test_index_list_pos` asserted 46 list_pos rows; now 70 by design (pocket a) — updated;
  `test_phase19_spot_t1::test_answer_replay_finish_sealed` was a request error under load; passes alone.
  Two 42c tests updated to the CTO rules: the MCC Open closing rank (now Open-PwD 4,801), and the pocket's 6th live story
  (Fees "Not available"). New: `tests/test_phase43a_engine.py` (13 tests). After the last edits: 82 passed in the
  phase 19 / 42a–c / 43a files.
- `lists validate` with both lists used two event loops (crashed on the medical list): fixed.

- After the independent check (testing agent, /app/test_reports/iteration_56.json: all listed checks pass): a "new"
  college now keeps its LIST id everywhere (the draft head carries `id`; `v3.check_v3` passes it; the importer creates the
  college under it), so AIIMS New Delhi is `aiims-delhi-new-delhi` in the draft, report, ledger and a 43b import (the
  meter file above still shows the importer's old proposal `aiims-delhi`). Batch rows also carry `reason`. Test added.

## Spot check of 10 settled entries (Q-412)
#9 NIT Tiruchirappalli → nit-trichy; #11 BITS Pilani → bits-pilani; #13 NIT Rourkela → nit-rourkela; #30 DTU → dtu-delhi;
#42 MNIT → mnit-jaipur; #62 MNNIT → mnnit-allahabad; #72 IIT Bhilai → iit-bhilai; #96 ABV-IIITM → iiitm-gwalior;
#127 NIFTEM Thanjavur → niftem-thanjavur; #144 Siddaganga → siddaganga-institute-of-technology. New: #38 IIIT Hyderabad
(candidates were IIT Hyderabad / University of Hyderabad / BITS Hyderabad: other institutes). All 11 correct.

## After the root retest (/app/e1_test_reports/iteration_54.json: 4 passed, 1 failed)
1. **p39b-compare-cutoff-rank (Compare → College world shows no IIT Bombay): not caused by 43a.** Evidence: the check
   failed in every run since it was written (`.emergent/scripts/browser_check_timings.jsonl`: 13 Dec 20:58, 14 Dec 00:21,
   04:20, all before the first 43a edit at 14 Dec 10:29), and iteration_48/52 already logged it. The 43a diff of
   router.py / v2.py / v3.py / importer.py touches no `rank_ids`; IIT Bombay is still `rank_ids {"adv": "1"}`, and
   `rankLink` still gives `/rank?tool=college&exam=adv&college=1`. Root cause (Rank UI, `src/jl/rank/XTools.tsx`): a
   JEE Advanced / WBJEE handoff with no saved score keeps the college only in a hidden ref (its sheet opens after the
   form), so the empty form never names it. Fix (smallest): the waiting college is named on the form (testID
   `xc-focus-college`, "IIT Bombay: score daalo, phir iske har branch ka cutoff khulega."), cleared once the sheet opens.
   No backend or other Rank change. tsc + eslint clean.
2. **Photos: hostels are one sub-place; equal quality prefers a new author** (`research/commons.pick`). A title with
   "hostel", a "… hostel" sub-category, or a title naming a hostel that has its own "<Name> hostel" sub-category
   (IIT Madras: Mandakini …) all count as `hostel`. Dry runs again (numbers only; AI 0 calls, $0 each; 0 values without a source):

| College | photos | hostel | max per named sub-place | authors | licence + credit | values (no source) |
|---|---|---|---|---|---|---|
| IIT Madras (#1) | 4 | 1 (was 2) | 1 | 4 (was 3) | 4/4 | 66 (0) |
| IIT Bombay (#3) | 4 | 1 | 1 | 1 (no equal-score file by another author) | 4/4 | 58 (0) |
| VIT (#16, held: type unknown) | 4 | 0 | 0 | 3 | 4/4 | 28 (0) |

   Test added (`test_photo_picker_hostels_are_one_sub_place_and_authors_vary`).
3. Testing agent (/app/test_reports/iteration_57.json): p39b-compare-cutoff-rank PASSED (rankOk + cutOk true; the line
   shows, Show with marks opens the IIT Bombay sheet, 16 branches, the line goes); p32-dream-set-change-remove and
   p42-search-iitb-home-scroll PASSED. Its one note fixed: a Commons author that is a licence sentence ("This Photo was
   taken by Timothy A. Gonsalves.  Feel free …") is cut to the name ("Timothy A. Gonsalves"), research picker only.
   43a / 42b / 42c files: 37 passed, 2 skipped.

## OPEN
1. **Group fees: none usable** (pocket d). IIT / NIT need a hand-downloaded official copy (education.gov.in refuses us)
   via `net --add`, then `group_fees.json` status usable + quote; MCC has no fee list. Until then every Fees tab = Not available.
2. **Types held** for colleges whose Wikidata "instance of" names no type: VIT, SRM, Anna University, SOA, Jamia Millia
   Islamia (central university: no engineering type for it), Madras Medical College, PGIMER (an Institute of National
   Importance: not one of our medical types), Dr. D. Y. Patil, Dr. B.S.A. A human (or an official list) must give these in 43b.
3. **14 "needs match" stay** (reasons in the list), e.g. #126 NIFTEM Kundli (NIRF spells "Enterprenurship"), #136 IIITDM
   Jabalpur ("Pandit" / "Pt."), #170 IUST (Pulwama / Awantipora), #175 KLE Tech (NIRF city Dharwad; the base college with the name is in Belagavi), #184 NERIST.
4. **IIT Bombay shows no Official website chip yet**: its live data has no website (Contact is "coming soon"); it comes
   with the 43b import (draft: iitb.ac.in). test-engineering / test-medical / test-v3 show it on every tab.
5. Patents: Not available (no NIRF data-sheet table). Hostel life, Updates, Clinical: no structured source (hidden).
6. Thin colleges (151–200 band, MCC tier, new AIIMS campuses) get 1 fact section: Wikidata often has no item by name + city.
7. The 24 newly matched entries now carry `list_pos`, so the Colleges-home Top rail order follows the list for them
   (e.g. NIT Trichy at #9).
