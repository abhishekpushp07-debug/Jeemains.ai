# 05. From JEE to NEET: every fact the machine holds, and its NEET answer

The machine is exam-generic in most places. The exam's facts live in data: the exam catalogue, section records, series records, exam packs. Some JEE facts are still written in code. This page lists both, and gives the NEET answer for each.

Marks used below:
- **CHECK THE YEAR'S BULLETIN:** true for NEET UG 2026 (NTA information bulletin, Feb 2026). Check against the bulletin of the year you build for.
- **OWNER DECIDES:** a product choice. The proposed default is given, and the owner confirms it.

Appendix A1 lists every file holding a JEE word.

## 1. The exam itself

| Fact | JeeLive (JEE Main) | NeetLive (NEET UG) | Where it lives |
|---|---|---|---|
| Name, slug, short | JEE Main, `jee-main`, JEE | **NEET UG, `neet-ug`, NEET** | `structure.py` `BUILTIN`; `tejas_catalog_exams` |
| Subjects | Physics, Chemistry, Mathematics | **Physics, Chemistry, Botany, Zoology**. Biology = Botany + Zoology, shown as a total where a student expects "Biology" | `BUILTIN`, `exam_packs/neet-ug.json` |
| Paper | 75 questions (25 a subject: 20 MCQ + 5 numerical) | **180 questions, all compulsory: Physics 45, Chemistry 45, Botany 45, Zoology 45** (CHECK THE YEAR'S BULLETIN; 2026: 180 questions, 720 marks) | mock records; `structure.py` |
| Time | 180 minutes | **180 minutes** (2026: 2:00 to 5:00 PM; CHECK THE YEAR'S BULLETIN) | `EXAM_RULES` |
| Marking | +4 / -1 / 0 | **+4 / -1 / 0** | `EXAM_RULES = {'JEE Main': (180, 4, -1)}` → add `'NEET UG': (180, 4, -1)` |
| Question types | MCQ (4 options, single correct) + numerical (integer answer) | **MCQ only** (4 options, single correct). The numerical path stays in code but never shows | player, `scoring.py`, analysis; A1 "numerical" |
| Dropped question | Owner sets disposition | NTA 2026: a dropped question gives **+4 to every candidate who appeared**. That is the existing disposition **`bonus_all`**. Do not use `dropped`: in this code it removes the question from the maximum | `scoring.py` dispositions |
| More than one correct option | `multiple_accepted` | **+4 to anyone who marked any correct option** = `multiple_accepted` with `accepted_answers`. If all four are correct, the 2026 rule gives +4 to all who attempted it: also `multiple_accepted` with all four keys | `scoring.py` |
| Shifts | Many shifts a session (CBT) | **One paper, one day, pen and paper (OMR).** No shifts, no normalisation | A1 "shift"; Matched; attempt papers |
| Score shown | Marks and NTA percentile per shift | **Marks out of 720 and All India Rank.** Percentile only as NTA prints it in results (qualifying percentile: 50th for General, CHECK THE YEAR'S BULLETIN) | Rank, analysis copy; A1 "percentile" |
| Admissions words | IIT, NIT, IIIT, JoSAA | **MBBS, BDS, AYUSH; MCC (All India Quota) and state counselling** | Rank / Dream college (app server), copy |

## 2. Sections of the exam hub

| JeeLive section (`tejas_catalog_sections`) | NeetLive | Note |
|---|---|---|
| `jee-main:pyq` PYQ Papers ("Choose an exam date and shift") | `neet-ug:pyq` PYQ Papers, **one paper a year**. Description: "Choose a year. Start the full paper or revisit your results." | The section description says "shift": change the default in `SECTION_DEFAULTS` |
| `jee-main:mocks` Mock Tests | `neet-ug:mocks` Mock Tests | same |
| `jee-main:chapters` Chapter-wise Tests | `neet-ug:chapters` | `chapter_time.py`: JEE minutes per question (Physics 2.4, Chemistry 1.6, Maths 3.2). NEET pace is 1 minute a question across the paper. **OWNER DECIDES** per-subject minutes; proposal: Physics 1.4, Chemistry 1.0, Botany 0.8, Zoology 0.8 |
| `jee-main:aits` All India Test Series | `neet-ug:aits` "All India NEET Test Series" | §4 |
| `jee-main:jan-2027` "2027 Jan Attempt" (real papers shift by shift, `attempt_papers.py`, `shift_papers.py`) | **`neet-ug:neet-2027`, "NEET 2027 paper"**: the real paper, one, after the exam day (May, CHECK THE YEAR'S BULLETIN) | One paper instead of many. The machine handles one paper as a list of one. Matched works on it the same way |
| BITSAT, COMEDK exams and hubs (`BitsatHub.js`, `bitsat_branches.py`, `mock_books.py`, `mock_parser.py`) | **Not on NeetLive.** Remove them from `BUILTIN`, so they are never seeded, and from every student path. Keep the code until NeetLive is stable | Don't delete files in the first gates: the machine is shared with JeeLive (10_KEEPING_IN_STEP.md) |

## 3. Chapters (the syllabus)

- NEET's chapter list is in `backend/tejas/exam_packs/neet-ug.json`: 82 NCERT Class 11 and 12 chapters as families with topics.
  - Physics 29, Chemistry 21, Botany 17, Zoology 15. That count includes Experimental Skills and Principles Related to Practical Chemistry, which the NMC syllabus lists.
  - Removed from NCERT, and so not in the list: Transport in Plants, Mineral Nutrition, Digestion and Absorption.
- **CHECK THE YEAR'S BULLETIN:** NEET follows the NMC syllabus of the year.
- **Class 11 / 12 per chapter:** JeeLive keeps it in `chapter_name.CLASS` (the app's list) and lets the owner change it in Level aur Tags. Give NEET's chapters their class there.
- **High Chance chapter gaps** (`hc_syllabus.py`) hold the official JEE Main 2026 syllabus units. Replace them with the NMC NEET UG syllabus units. Keep the rule that a copy of the source PDF is stored with the code's memory.
- **Chapter names in analysis** (`chapter_name.py`): JEE rules for chapter numbers. Same rule for NEET; check the names the owner's PDFs print.

## 4. The All India series

| Fact | JeeLive | NeetLive |
|---|---|---|
| Series id | `all-india-jee-2026-27` | **`all-india-neet-2026-27`** (or the season the owner opens) |
| Path | `/series/all-india-jee` (constant `SERIES_PATH`), API `/api/series/all-india-jee/*` | **`/series/all-india-neet`**, API `/api/series/all-india-neet/*`. Change every constant and route; A1 "all-india-jee" lists 19 files |
| Title | "All India JEE Mains Test Series" | **"All India NEET Test Series"** |
| Days, dates, window | 50 days from 2026-12-09, 00:01 to 23:59 IST, last start 20:59 | **OWNER DECIDES** (record in `tejas_series`; Super Admin sets it) |
| Paper | 75 questions, 180 minutes | **180 questions, 180 minutes** |
| Home banner | "only JEE Main has the Home banner" (`series_admin.py`) | **NEET UG has the Home banner** |

## 5. Products with JEE names

| JeeLive product | Mechanism (keep 100 %) | NeetLive name |
|---|---|---|
| High Chance 900 ("~300 questions a subject", the Super Admin's own words) | `high_chance.py`, `hc_*.py` | **High Chance** (OWNER DECIDES the number: 4 subjects instead of 3) |
| Score 200 (Bloodline, Wing Fire series banks) | `t200_*.py` | **OWNER DECIDES** (a NEET target such as "Score 650"). The bank DNA formats (Wing Fire text, Bloodline workbook) are the owner's own; NEET banks come in the same formats |
| Matched (AITS ↔ JEE Main real paper) | `bank_*.py`, `matched_*.py`, `exam_pack.py` | **Matched**: AITS / database ↔ the real NEET paper. One paper a year: "January din" becomes the NEET paper day |
| 2027 Jan Attempt | `attempt_papers.py`, `shift_papers.py` | "NEET 2027 paper" (one paper) |
| Rapid Fire (app arena, PCM) | `rapid_fire_link.py` (website half) | Rapid Fire for PCB, if the app team builds it. Keep Off |
| JEE Guides | `guides.py` | **NEET Guides** |
| Rank & college predictor | app server via `app_connect.py` | NEET rank (marks → AIR) and college tools on NeetLive's app server (09_APP_AND_SYNC.md); the allow-lists `RANK_GET`, `RANK_POST`, `RANK_PDF`, `RANK_X` rewritten from the app agent's answer (11_APP_AGENT_ASK.md D3) |
| Dream College meter's full mocks | `dreams.py`: `FULL = {'jee': 300, 'bitsat': 390, 'comedk': 180}`, `FULL_QUESTIONS = {'jee': 75, ...}`, `exam_of()` reads "jee" / "bitsat" / "comedk" from the exam name | `FULL = {'neet': 720}`, `FULL_QUESTIONS = {'neet': 180}`, `exam_of()` returns `'neet'` for "NEET UG". A full mock = at least 162 questions and a maximum of at least 360 |

## 6. Words on screens

All student-facing copy is checked by a search. Appendix A1 gives every file and count:

| Word | Count today | NeetLive |
|---|---|---|
| JeeLive / JEELIVE / jeelive | 113 files | NeetLive / NEETLIVE / neetlive.ai |
| JEE | 201 files | NEET (UG) |
| jee-main | 95 files | neet-ug |
| Mathematics / Maths | 184 files | Botany / Zoology (Biology) |
| numerical / integer | 141 files | none on screens |
| percentile | 48 files | rank and marks |
| NTA / shift | 97 files | keep NTA; no shift |
| IIT / NIT / JoSAA | 11 files | MBBS / MCC |
| BITSAT | 106 files | removed from paths |

Rules for this search:
- A count includes code, comments and data. Read each line; replace words on screens and in data, not variable names that are pure logic.
- **The Hinglish voice of the owner's screens stays** ("Aaj", "Lagao", "Theek karo"). It is the owner's language, not JEE's.

## 7. Things that look JEE-only but are not (keep them)

- **The four-part Matched grades** (Same question, Twin, Mirror, Close variant ...): exam-generic.
- **The F1-F10 tags, the 21 score fields and the level bands:** generic, already in `neet-ug.json`.
  - They are copied from JEE Main because there is no NEET data to tune them yet.
  - **After the first NEET season, the owner may tune the bands** (they live in the pack, not in code).
- **The 15-minute live start window, the frozen ledger, picture proof, the contracts, the jobs:** pure machine.
- **The owner's Hinglish labels in Super Admin:** keep word for word. The owner works in them.
