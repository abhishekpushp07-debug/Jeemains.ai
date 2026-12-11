# S. Quiz today: what is kept for each exam, what is shared (10 Dec 2026)

`backend/exam_groups.py` draws the line: `Exam = JEE | NEET`; JEE subjects Physics, Chemistry, Mathematics (+ English, Logical Reasoning for BITSAT); NEET subjects Physics, Chemistry, Biology. NEET is an archive today (the NEET doors answer 410; `card_bank.py`: "NEET is a preserved archive, not an actively synced/live bank"). A record without an exam is JEE, except Biology, which was always NEET.

## Records that carry an exam (counted by exam on this preview)

| Collection | JEE | NEET | No exam | Other |
| --- | ---: | ---: | ---: | ---: |
| `rf_awards` | 2,897 | 10 | 63 | 0 |
| `rf_cards` | 16,158 | 8,083 | 0 | 0 |
| `rf_challenges` | 1 | 0 | 0 | 0 |
| `rf_cups` | 6 | 0 | 0 | 0 |
| `rf_daily` | 16 | 0 | 0 | 0 |
| `rf_daily_plays` | 355 | 0 | 0 | 0 |
| `rf_duels` | 1,498 | 11 | 0 | 0 |
| `rf_learning_events` | 2,002 | 8 | 0 | 0 |
| `rf_sessions` | 1,828 | 32 | 0 | 0 |

Player profiles (`rf_profiles.exam_stats`): JEE stats in 711 profiles, NEET stats in 1. Each exam has its own XP, wins and right cards.

## Kept for each exam today

- XP, wins, right cards (`rf_profiles.exam_stats`); sprints, matches, cups, challenges, daily rounds, learning events (each record carries its `exam`, table above); the card bank and its chapters (`rf_cards.exam`).

## Shared by both exams today (one per player)

- Coins, diamonds, items owned and worn, avatar, streak and freezes, badges, the friend code (`rf_profiles` fields without an exam); friends (`rf_friends`), gangs (`rf_gangs`, no exam field), squads, the feed (`rf_feed`).
