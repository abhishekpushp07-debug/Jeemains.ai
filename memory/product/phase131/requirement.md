# Phase 131: R7 NEET Rank UX for 12 states ("Meri chances")

Version: phase-131 (28 Dec 2026). Plan: [plan_v2_rank_first.md](../plan_v2_rank_first.md) P131 (25 pockets). Builds on the P130 engine (official + andaza source kinds, rank types, meta endpoint, names-only college pages). Every data rule from P126–P130b stays unchanged: official first, andaza always chipped, no rank conversion, no names.

## Goal
A NEET student picks a state once and gets one clear "Meri chances" answer: MCC (AIQ) plus that state, Safe / Possible / Reach by college, with rounds, filters, sources and domicile in reach. It's fast, readable on any phone, and honest about what is official and what is andaza.

## Functional requirements
- REQ-13101 [always] The system shall offer a searchable picker of the 12 plan states plus Other, remember the choice per student, and show each state's status (official / andaza / not found) as a small tag.
- REQ-13102 [event] When a student opens "Meri chances" without the needed ranks, the system shall open a rank sheet asking for the AIR, plus the state's rank type when that state uses one (KEAM / TN merit), and remember the answers.
- REQ-13103 [always] The system shall show "Meri chances" as one list: MCC AIQ rows and the chosen state's rows, each tagged AIQ or State, grouped Safe / Possible / Reach.
- REQ-13104 [always] The system shall state the band rule in one tappable line: "Safe: aapka rank closing se 10 % behtar · Possible: ±10 % · Reach: 10–30 % peeche" for official single values, and the low/high rule for andaza (interpreted; one rule used everywhere).
- REQ-13105 [always] The system shall compute bands only between the same rank type and label every andaza band "andaza".
- REQ-13106 [event] When a student taps a college row, the system shall show a rounds view R1 → final for that college, quota and category, with each cell official or andaza-chipped.
- REQ-13107 [always] The system shall provide filters Govt/Private, MBBS/BDS and quota (as printed), plus sorting by closing rank and by city. Fee sorting is shown only where an official fee is stored (interpreted: none today, so hidden).
- REQ-13108 [always] The system shall show the state rows for all rounds on each names-only medical college page, and in the existing college Compare wherever Compare is available.
- REQ-13109 [always] The system shall show per state a Sources card (each document, body, date and link; andaza sites listed separately) and a Domicile card (official text with its source, or only the link).
- REQ-13110 [always] The system shall show empty states as "Not published" + link (a missing cell) and "Abhi data nahi mila" + link (a state with nothing), never a blank screen.
- REQ-13111 [state] While offline, the system shall show the last viewed state's "Meri chances" from the cache with an "Offline · last saved <time>" note.
- REQ-13112 [always] The system shall support light/dark, fold/tablet widths with no white gaps, large font sizes without clipped text, and accessibility labels on every control.
- REQ-13113 [always] The system shall render long lists smoothly with a fixed row layout and no blank rows while scrolling.
- REQ-13114 [event] When a student taps Share, the system shall share a "Meri chances" image card with the state, band counts and top 3 colleges, and no name, phone or exact rank (shown as a band like "AIR 20k–25k").
- REQ-13115 [always] The system shall write all new copy in short Hinglish consistent with the app.
- REQ-13116 [always] The system shall leave everything outside NEET Rank pixel-identical (JEE Rank, Home, Match, RF, Battles, colleges outside the state blocks).

## Quality requirements
```
Q-13101  Tag: Speed.StateOpen
         Scale: ms state pick → "Meri chances" painted, 4× CPU, production export
         Meter: browser harness, median of 3
         Must: ≤ 600 ms
         Plan: ≤ 400 ms
Q-13102  Tag: Smooth.Scroll
         Scale: blank rows + fps during a fast fling over 300 rows at 4× CPU
         Meter: scroll harness
         Must: 0 blank rows, ≥ 50 fps
         Plan: 0 blank, ≥ 57 fps
Q-13103  Tag: Data.Honesty
         Scale: andaza values or bands shown without the chip/label
         Meter: UI + API scan over 12 states
         Must: 0
         Plan: 0
Q-13104  Tag: Logic.NoConversion
         Scale: bands across rank types
         Meter: unit + contract tests
         Must: 0
         Plan: 0
Q-13105  Tag: Privacy.Share
         Scale: share cards containing a name, phone or exact rank
         Meter: image text check on 10 cards
         Must: 0
         Plan: 0
Q-13106  Tag: Regression.Pixels
         Scale: pixel diff outside NEET Rank (light + dark, 390 px + fold 673 px)
         Meter: screenshot compare
         Must: 0
         Plan: 0
Q-13107  Tag: A11y.LargeFont
         Scale: clipped or overlapping text at the largest font size on 390 px
         Meter: screenshots of every new screen
         Must: 0
         Plan: 0
```
AI budget: $0.
