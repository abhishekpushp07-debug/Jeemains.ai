# Phase 126 journeys: Bihar every round + Kerala

superseded: none. (JRN-11202's "9 states" picker grows to 12 + Other; the 9 original states keep their behaviour.)

- id: JRN-12601
  steps: As a NEET student, open NEET Rank, pick Bihar, enter an AIR and the General (UR) category.
  expected: A Bihar state section with a round switch listing R1, R2, R3 and Stray (only those officially published). The latest round is selected. Each row shows the college name, the closing rank as printed and the source line "BCECEB · <document> · 2025".

- id: JRN-12602
  steps: In Bihar, switch between the rounds.
  expected: The closing ranks change per round. 5 random rows per round match the stored official PDF (checked with pdftotext).

- id: JRN-12603
  steps: In Bihar, change the category to EBC, then BC, SC and EWS.
  expected: Bihar's own category names are shown. A category missing from a round shows "Not published" with the BCECEB link, never a number made up.

- id: JRN-12604
  steps: Pick Kerala.
  expected: The section is labelled "KEAM rank (state)" and the word "AIR" never labels a Kerala closing rank. Phase 1, Phase 2 and Phase 3 appear; Phase 3 is selected. Govt and Self-financing rows are shown as printed.

- id: JRN-12605
  steps: In Kerala with only an AIR in the profile.
  expected: Either "Official KEAM list: AIR <a> → KEAM rank <k>" taken from a printed row of the final list (interpreted), or "Apna KEAM rank daalo" with an input. No formula-converted rank appears anywhere.

- id: JRN-12606
  steps: In Kerala, type a KEAM rank, close the app and reopen NEET Rank.
  expected: The typed KEAM rank is used for the comparison and is still there after reopening.

- id: JRN-12607
  steps: In Kerala, look for any provisional value.
  expected: Only final-list values are served. A row from a `*_provi.pdf` file never appears.

- id: JRN-12608
  steps: Open the medical college page of a Bihar government college (e.g. Patna Medical College) and a Kerala one (e.g. Government Medical College Thiruvananthapuram).
  expected: State quota rows by round, quota and category with the source line. A college without state rows shows no empty box.

- id: JRN-12609
  steps: Open the state picker.
  expected: 12 states plus "Other". Bihar, Kerala and Maharashtra are ON. Gujarat and West Bengal show "Not published yet" with their official links. The other OFF states keep their link and note.

- id: JRN-12610
  steps: Call GET /api/rank/neet/state for Kerala and Bihar with and without a round, and with an unknown state.
  expected: Kerala returns rank_type KEAM and a source line per row; Bihar returns all rounds; a call without round still works as before; an unknown state returns "not published" or a 4xx, never a 500.

- id: JRN-12611
  steps: Read phase126/evidence.md and run the spot-check script.
  expected: 20/20 for every served round of Bihar and Kerala, the unmatched-college list, every >15 % hint flag with its review outcome, and 0 names / roll numbers in any stored derivative.

- id: JRN-12612
  steps: Use Maharashtra state quota, the MCC-only flow and JEE Rank tools.
  expected: Exactly as before this phase (snapshot diff 0).

- id: JRN-12613
  steps: On the production web export at 4× CPU, pick Bihar, then Kerala.
  expected: Rows painted in ≤ 600 ms each. Each state view response is ≤ 60 KB gz.
