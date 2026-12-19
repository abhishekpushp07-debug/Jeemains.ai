# Iteration 96: fixes from root's depth-pilot review (Human Reproduction)

Depth stays paused. Breadth is running again under the watchdog (`bio96a`, `bio96b`, `math96`, with SHIP_UNDER_BAR=1).

1. **Duplicates of older cards.** All 9 flagged pairs are retired as aliases of the older card. New fact-level dedup in `unique_gate.py`:
   - `plan_gate()` runs before any drafting money is spent. It checks each planned idea against every live card in the chapter: TF-IDF ≥ 0.45, or ≥ 0.35 plus a shared key fact. It is wired into `gold.plan` for top-ups (`G.PLAN_GATE_CH`), and the top-up result reports `plan_gate_dropped`.
   - `fact_check()` runs after drafting. It extracts key facts (numbers with units, Roman-numeral phases, acronyms, LH-style surges). A pair goes to one cheap yes/no model call when it shares a key fact at ≥ 0.35, or when its TF-IDF is ≥ 0.45. On HR it retired 7 more restatements of older cards. It cost $0.031, under the $0.05 limit.
   - HR now has 133 live cards and 37 retired ids. Every retired id resolves to its live card.
2. **Two-box title flows.** New app-wide gate: a 2-box flow whose first box is the title fails.
   - New $0 callout figures: the chapter's own verified kit diagram is redrawn with the card's structure or phase highlighted. Generic labels and repeated callouts within a chapter are refused.
   - When no diagram fits, the card gets the card face. The card face was redrawn as a single panel (tinted title band over the gist) with no arrow. 834 card faces were re-rendered.
   - App-wide, 729 title flows were fixed. 89 live cards now use callout figures (Biology 49, Chemistry 29, Physics 8, Maths 3).
3. **hr-093.** The image is blocked app-wide as unsuitable for human-embryology cards. The card now uses a card face.
4. **Numbers.** New `numgate.py` gate ($0) checks numbers against the card's NCERT section text, which is cached per chapter.
   - Fact numbers in core, gist or ncert that are not in the NCERT text: Biology 73, Chemistry 90, Physics 149, Maths 44 (356 in total). These are **flagged, not yet rewritten**. Some come from imperfect PDF text.
   - Examples labelled "Illustrative example" automatically: Biology 635, Chemistry 647, Physics 1316, Maths 265. The app shows an "ILLUSTRATIVE EXAMPLE" heading for these.
   - hr-162, -091, -166, -161 (the ~6 m is gone) and -116 were rewritten from the NCERT text.
5. **Spelling.** New `spellgate.py` checks spelling ($0) against the NCERT term list, the words used across cards and an English list, with a keep-list of checked scientific names. 4 typos were fixed. 'peritonal' was in hr-118, which is now retired.
6. **Stories taps.** Every tap now registers:
   - A press cancelled while the face is still moving counts as the same tap.
   - Press retention now covers the whole screen.
   - The "Topic done" chip fades with a plain opacity value instead of entering/exiting layout views.
   - The next 3 figures are prefetched.
   - Checked: 15 of 15 taps registered across 3 topic changes.
7. **NEET years.** My earlier "0 years" was wrong because I searched the wrong fields. The years are in `content_cards.source_label`, for example "NEET 2024" and "AIPMT 2010 Prelims". There are 1,327 live Biology past-paper questions.
   - `pyqlink.py` matched card facts to questions with keywords first, then sent only the candidates to a cheap yes/no check. It cost $0.31.
   - 131 cards now have 162 links. The card shows "Asked in …" (`asked_in`).
8. **Sections.** NCERT Human Reproduction has 7 sections; 2.7 is Parturition and Lactation. The syllabus parser missed 2.7. It is now added as topic 7, and the 7 cards for 2.7 were moved into it.
