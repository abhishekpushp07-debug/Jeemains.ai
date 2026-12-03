# 02 · NEET UG rules the code must follow

Source checked on 2026-12-01 and again 2026-12-03 (web): NTA NEET (UG) 2026 information bulletin (Feb 2026) and news reports.
Re-check the bulletin each year before changing rules.

| Rule | NEET UG 2026 | JEELIVE today (JEE Main) | Where it lives in code |
|---|---|---|---|
| Questions | 180, all compulsory, MCQ (4 options, one correct) | 75 (25 a subject), MCQ + numerical | `structure.py`, `series_admin.py`, `profiles.py`, `book_reader.py`, `Player.js` (numerical box) |
| Subjects | Physics 45, Chemistry 45, Biology 90 (Botany + Zoology) | Physics, Chemistry, Mathematics | subject lists in `structure.py`, `chapter_reader.py`, `book_reader.py`, `choice.py`, `high_chance.py`, `lib/exams.js`, `lib/choice.js` |
| Marking | +4 correct, -1 wrong, 0 left; maximum 720 | +4 / -1, maximum 300 | `scoring.py`, paper `rules` |
| Time | 180 minutes (2:00-5:00 pm) in the bulletin; August 2026 reports speak of 195 minutes (2:00-5:15 pm). **Not settled: keep minutes an owner setting and confirm in the next bulletin** | 180 minutes | paper `rules.minutes` |
| Shifts | One paper a year, one shift, OMR (pen and paper) | Many shifts in Jan and Apr | `attempt_papers.py`, `shift_papers.py`, `matched_*` (all shift-based) |
| Optional Section B | Discontinued | - | - |
| Languages | 13 languages (English final if a translation differs) | English | (content only) |
| Counselling | MCC All India Quota (15%) + state quotas; MBBS / BDS / AYUSH | JoSAA, CSAB, JAC, BITSAT, COMEDK, WBJEE | `app_connect.py`, `Rank.js`, `components/rank/*` |

Implications:
- Player: no numerical input, a 180-question palette, a Biology section (or Botany / Zoology sections, owner's choice).
- Chapter-wise time ratio (`chapter_time.py`) is JEE's (P 2.4, C 1.6, M 3.2 min a question). NEET is 1 minute a question on
  average (180 in 180); the owner decides the ratio per subject.
- Results / analysis: totals of 720, subject maximums 180 / 180 / 360.
- Rank: a new predictor (marks → AIR → colleges for MBBS / BDS); the JEE tools do not carry over.
