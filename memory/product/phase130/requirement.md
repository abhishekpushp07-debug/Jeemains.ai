# Phase 130: R6 Delhi + one rank-type engine + names-only medical college catalog

Version: phase-130 (28 Dec 2026). Plan: [plan_v2_rank_first.md](../plan_v2_rank_first.md) P130 (pockets 0–25). Rules: overview.md F-66, F-71 and every state rule from P126–P129 apply unchanged: full-row header-driven 0 mismatches before a flip, flags OFF until tested, ranks never converted, no names or roll numbers.

## Goal
- **Delhi:** the Delhi state quota is served from the official MCC rows.
- **One engine:** the 8 ON states and Delhi all run on one engine that knows each state's rank type, quota groups, categories and rounds, so the UX phase (P131) builds on a single clean contract.
- **College pages:** every state-quota college gets a names-only college page, so the state rows can show there.

## Inputs
- **Delhi:** the stash `p120a-states-paused` (re-check it, never merge it blindly); the MCC 2025 official round results already stored in our DB/data (DU / GGSIPU / CW / IP quota rows).
- **States ON today:** MH, BR, KL, WB, TN, MP, PB, plus their release files.
- **College names:** the official names in every state's served rows, plus the MCC/NMC college names already in our data.

## Functional requirements
- REQ-13001 [always] The system shall serve Delhi from the official MCC 2025 Delhi-quota rows (DU and GGSIPU as printed), labelled "MCC · Delhi quota (DU / GGSIPU) · AIR".
- REQ-13002 [always] The system shall give each state one rank type from `AIR | STATE_MERIT | KEAM | TN_MERIT | MARKS`, exactly as its source prints it.
- REQ-13003 [always] The system shall compute fit bands only between a student rank and a closing rank of the same rank type.
- REQ-13004 [unwanted] If a state needs a state rank and the student has none, then the system shall show "Apna <state> merit rank daalo" with an input and no fit band.
- REQ-13005 [always] The system shall never convert one rank type into another. A test fails the build if any code path does.
- REQ-13006 [always] The system shall offer exact lookups only where an official list prints both values on every row (today: Kerala), shown as "Official <state> list".
- REQ-13007 [always] The system shall map the student's profile category to each state's own category names through a reviewed table, and show the state's names on screen.
- REQ-13008 [unwanted] If a student's category has no equivalent in a state, then the system shall show all of that state's categories, with no default pick (interpreted).
- REQ-13009 [always] The system shall give each state's quota groups (Govt / Private / Management / NRI / Minority / 7.5 % / GMERS…, as printed) and course (MBBS / BDS) as filters.
- REQ-13010 [always] The system shall order rounds R1 → final for each state and mark the final round, with "Not published" for each missing round.
- REQ-13011 [always] The system shall show an official 2025 marks ↔ AIR points table built only from printed (marks, AIR) pairs in official lists, with no fitted curve and the source of each point.
- REQ-13012 [always] The system shall serve `GET /api/rank/neet/state/meta` listing the 12 plan states plus Other, each with its flag, rank type, body, official link and rounds.
- REQ-13013 [always] The system shall keep `GET /api/rank/neet/state` backward compatible for today's app (a contract test against the current client calls).
- REQ-13014 [always] The system shall answer state views with ETag caching and ≤ 60 KB gz per view.
- REQ-13015 [always] The system shall give every college in served state rows a names-only medical college page (official name, state, city where printed, govt/private as printed), with no logos or photos (P108 rule).
- REQ-13016 [always] The system shall link each served state row to its college page through an exact name table plus reviewed fuzzy matches, with 0 silent unmatched rows.
- REQ-13017 [always] The system shall show the state quota rows (state, round, quota, category, source line) on each such college page.
- REQ-13018 [unwanted] If two official names could be the same college, then the system shall keep them separate until a reviewed match table joins them (no automatic merge).
- REQ-13019 [always] The system shall keep the existing college pages, the MCC data, JEE Rank, and every served state value unchanged (snapshot diff 0 on values).

## Quality requirements
```
Q-13001  Tag: Data.FullRow (breaks: trust)
         Scale: served Delhi values differing from the official MCC rows
         Meter: script over every served row
         Must: 0
         Plan: 0
Q-13002  Tag: Logic.NoConversion (breaks: trust)
         Scale: fit bands computed across different rank types
         Meter: unit + contract tests over all states
         Must: 0
         Plan: 0
Q-13003  Tag: Catalog.Coverage
         Scale: served state-row colleges with a college page
         Meter: script
         Must: 100 %
         Plan: 100 %
Q-13004  Tag: Catalog.WrongMerge (breaks: trust)
         Scale: two different colleges joined into one page
         Meter: reviewed sample of 50 fuzzy matches + duplicate-city check
         Must: 0
         Plan: 0
Q-13005  Tag: Regression.Values
         Scale: changed values in any served state / MCC / JEE response
         Meter: snapshot diff
         Must: 0
         Plan: 0
Q-13006  Tag: Compat.OldClient (breaks: "it's broken")
         Scale: current-app API calls that change shape or fail
         Meter: contract tests
         Must: 0
         Plan: 0
Q-13007  Tag: Speed.StateView
         Scale: ms state pick → rows painted, 4× CPU, production export
         Meter: browser harness, median of 3
         Must: ≤ 600 ms
         Plan: ≤ 300 ms
```
AI budget: $0.
