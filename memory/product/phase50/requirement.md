# Phase 50: Medical colleges: presentable, in-place reading, NEET Cut off in Rank

Version: phase-50. Medical stream only; engineering is frozen and keeps its current look. Builds on Phase 48 (medical 1–25: 18 live) and Phase 49 (speed). No AI writing: every sentence is a code template filled with sourced numbers.

## Why (owner, 15 Dec 2026)
"Content 30 / 100. It is just showing data, not presentable, not appealing to students." "On clicking a story it should open in that tab only, not take to the story section; that is irritating." "The cutoff you show should be clickable and connected to our Cut off in Rank."

## CTO decisions (binding)
- **Medical only.** The new presentation and in-place reading switch on by stream (`medical`). Engineering stays exactly as it is, and can be switched on later with one flag if the owner says so.
- **In-place reading.** On a medical college page, tapping a section opens it right there on the page: an expanding glass card with its tabs, swipe left / right between tabs, swipe down or ✕ to close, and the page scroll position kept. There is no jump to the full-screen story route. An optional "▶ Stories" button keeps the IG-style story mode for those who like it.
- **Presentable = headline + big number + one visual per tab.** Each tab leads with one plain template sentence built from its data, for example "General AIQ seat closed at AIR 47 (MCC 2025, Round 1)". Then 1–3 big numbers, then one visual: a NIRF trend sparkline, a category-chip row, a seat bar, or icons. Raw source labels are never shown (no "UG [5 Years Program(s)]"). The micro-copy matches the app's Hinglish tone ("Apna NEET rank daalo"). All sentence templates live in one reviewed file, written once and never per college.
- **Comparisons from our own data** make the numbers mean something: "Among the top 5 hardest to get of our 100 medical colleges", "NIRF Medical #1 for 3 years in a row". They are computed by code from our dataset, and never claimed beyond it.
- **College page hero:** photo (or the brand gradient), name, city, a type chip (AIIMS / Govt / Deemed / Private / INI), and 3 stat chips: NIRF Medical 2025, MBBS seats (MCC seat count or the NIRF sanctioned intake, sourced), and the General AIQ closing rank.
- **"Your chance" card:** if the student has a NEET rank saved in Rank's NEET tools, it shows per quota / category Safe / Close / Reach / Tough against the closing rank, with its round and year. Otherwise it shows the CTA "Apna NEET rank daalo" → Rank NEET. It is never shown as a promise: the footnote says "Based on MCC 2025 closing ranks; seats change every year."
- **NEET in Rank (replaces "NEET Rank World jald aa raha hai"):**
  - **Data:** MCC 2025 allotment results for every MCC institute (not only our 100), for every round we can read from MCC's official CDN PDFs (R1, R2, R3, stray where published). Parsed by `research/mcc.py` with the existing verification and PwD rules, stored as a versioned dataset in the repo, and shipped in the release bundle.
  - **Tools:**
    - **NEET Cut off:** college → course (MBBS / BDS) → quota → category rows (PwD rows separate) → closing rank per round.
    - **NEET College world:** enter rank + category → MCC colleges whose closing rank is at or beyond your rank, grouped by quota.
  - **Look:** they reuse Rank's existing components and look (CutoffList / XLists / sheets). JEE tools are untouched.
  - **State quota (85 %)** is not MCC data, so it shows "State quota: see your state counselling" with the official link when known.
- **Connected cut-offs:** every closing-rank row and the "See all cut-offs" button on a medical college's Admission tab open Rank → NEET Cut off with this college, quota and category preselected (like JEE's Compare → Cut off handoff). The numbers match exactly.

## Functional requirements
- REQ-1163 [state] While a college is medical, tapping a section on its page shall open that section in place on the same page.
- REQ-1164 [event] When an in-place section is closed, the system shall return to the same scroll position on the college page.
- REQ-1165 [always] A medical college page shall offer an optional "▶ Stories" button that opens the full-screen story mode.
- REQ-1166 [always] Each medical tab shall show a headline sentence, 1–3 big numbers and one visual, all built from sourced data by code templates.
- REQ-1167 [unwanted] If a template's data is missing, then the tab shall drop that sentence or number, never show a placeholder.
- REQ-1168 [always] Medical tabs shall show no raw source labels.
- REQ-1169 [always] A medical college page shall show a hero with a type chip and 3 sourced stat chips.
- REQ-1170 [state] While the student has a saved NEET rank, the college page shall show a "Your chance" card per quota / category, with the round and year.
- REQ-1171 [state] While the student has no saved NEET rank, the college page shall show the "Apna NEET rank daalo" CTA that opens Rank NEET.
- REQ-1172 [always] Rank shall offer NEET Cut off and NEET College world, built from MCC 2025 allotment results for every MCC institute.
- REQ-1173 [always] NEET closing ranks shall count non-PwD candidates per category, with PwD rows separate, and the source PDF, round and year kept with each.
- REQ-1174 [event] When a closing-rank row or "See all cut-offs" is tapped on a medical Admission tab, the system shall open Rank → NEET Cut off with that college, quota and category preselected.
- REQ-1175 [always] The number shown in Rank shall equal the number on the college tab for the same college, quota, category and round.
- REQ-1176 [always] Engineering colleges, JEE Rank tools, Home, Rapid Fire, Chapter Stories and Dream shall look and work exactly as before.

## Quality requirements
```
Q-487  Tag: Looks.Appeal (owner: "30 / 100")
       Scale: owner's score for medical college content and presentation on his phone
       Meter: owner (human), after the phase
       Must: >= 80 / 100
       Plan: >= 90 / 100
Q-488  Tag: Looks.Checklist
       Scale: medical tabs missing a headline sentence, a big number or a visual, or showing a raw label or placeholder
       Meter: script over the 18 live medical colleges + the independent visual check on 5
       Must: 0
       Plan: 0
Q-489  Tag: Trust.CutoffMatch (breaks: trust)
       Scale: NEET Cut off rows that don't match their MCC PDF line (rank, quota, category, round)
       Meter: verifier on all rows + a hand check of 30 random rows against the PDF text
       Must: 0
       Plan: 0
Q-490  Tag: Content.CutoffCoverage
       Scale: MCC institutes with MBBS closing ranks in NEET Cut off, per round read
       Meter: dataset count vs the institutes named in the PDFs
       Must: >= 95 % of named institutes for R1
       Plan: >= 98 % for every round read
Q-491  Tag: Trust.Connected
       Scale: medical Admission rows whose Rank deep link opens a different college or number
       Meter: browser check over all 18 colleges' rows
       Must: 0
       Plan: 0
Q-492  Tag: Speed.InPlace
       Scale: ms from tapping a section to its in-place card fully shown (production export, 4× CPU)
       Meter: harness, 30 taps
       Must: p95 <= 150
       Plan: p95 <= 100
Q-493  Tag: Trust.Fit
       Scale: failing tabs (fit + contrast) on medical, in place and story mode
       Meter: qa.py on the 18, 4 variants
       Must: 0
       Plan: 0
Q-494  Tag: Data.NoLoss
       Scale: engineering colleges / screens changed
       Meter: API diff + engineering screen checks
       Must: 0
       Plan: 0
```
