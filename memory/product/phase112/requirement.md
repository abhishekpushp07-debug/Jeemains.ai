# Phase 112: L6 NEET state quota B (Bihar, Punjab, Delhi, MP) + state UI

Version: phase-112 (26 Dec 2026). Owner: total 9 states before launch. Plan: launch_plan.md P112.

## Goal
Add the next 4 states with the same rules as P111. Then let students pick their state and see state-quota cut-offs in NEET Rank and on the medical college pages, from proven data only.

## Sources (official only; to be confirmed)
| State | Body |
|---|---|
| Bihar | BCECEB (bceceboard.bihar.gov.in) |
| Punjab | BFUHS (bfuhs.ac.in) |
| Delhi | the Delhi state quota counselling body for 2025 (e.g. FMSc/DU/IP; confirm the official body) |
| Madhya Pradesh | DME MP (dme.mponline.gov.in) |

## Functional requirements
- REQ-11201 [always] The system shall apply REQ-11101…11108 to Bihar, Punjab, Delhi and Madhya Pradesh.
- REQ-11202 [event] When a NEET student opens NEET Rank, the system shall offer a state picker (9 states + "Other"), remembered per student.
- REQ-11203 [state] While a state that is ON is chosen, the system shall show that state's quota closing ranks/marks for the student's category beside the MCC results, labelled "State quota 85 % · <body> · 2025".
- REQ-11204 [always] The system shall show the state-quota rows (by round, quota and category) on each medical college page that has them.
- REQ-11205 [always] The system shall label state merit rank vs AIR exactly as the source does, and never convert or guess a state rank.
- REQ-11206 [state] While the chosen state is "Other" or not ON, the system shall show the official counselling link with a short note.
- REQ-11207 [always] The system shall include state quota in Compare when both colleges have it.
- REQ-11208 [always] The system shall lazy-load state data per state (no bundle growth; payload ≤ 60 KB gz per state view).
- REQ-11209 [always] The system shall keep the NEET Rank speed (S4 not worse) and leave JEE and the MCC views unchanged.

## Quality requirements
```
Q-11201  Tag: Data.SpotCheck
         Scale: random rows matching the source per new state
         Meter: as Q-11102
         Must: 20/20 to be ON
         Plan: 20/20
Q-11202  Tag: Data.Coverage9
         Scale: states ON of 9
         Meter: release flags
         Must: every state either ON or "not published" with the reason
         Plan: 9/9 ON
Q-11203  Tag: Speed.NeetRank
         Scale: ms state view open at 4× CPU
         Meter: browser harness
         Must: ≤ 600 ms
         Plan: ≤ 300 ms
```
