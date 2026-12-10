# Part 3 — Rank: every tool, every exam

## 3.1 Where the data comes from

Every Rank answer is a lookup over files that JEELIVE built from official data (Appendix D.6 lists each file's tables and columns; the package carries them as they are and as CSV). No request ever reaches a government site while a student waits, so an answer comes back in a few milliseconds.

| Exam | File | Built from |
| --- | --- | --- |
| JEE Main | `rank_data/jee_main_2026.json.gz`, `jee_main_2025_close.json.gz`, `jee_main_2026_seat_matrix.json` | NTA's JEE Main 2026 marks / percentile / rank data; JoSAA 2026 (and CSAB, JAC) opening and closing ranks of every round; the JoSAA 2026 seat matrix; 2025's final closing ranks for the trend |
| JEE Advanced | `rank_data/jee_adv_2026.json.gz` | The official JEE (Advanced) 2026 report tables (marks → rank); JoSAA 2026 IIT and IISc seats, every round |
| WBJEE | `rank_data/wbjee_2026.json.gz` | WBJEEB 2026 counselling, every round. WBJEE publishes no marks → rank table, so three public analyses are kept side by side, each named |
| BITSAT | `rank_data/bitsat_cutoffs.json` | The official 2022–2026 final cut-offs of BITS Pilani, Goa and Hyderabad. BITSAT has no category quota, so one cut-off per program decides |
| COMEDK | `rank_data/comedk_2026.json` | The official COMEDK UGET Round 1–4 cut-off PDFs, the 2025 final, the 2026 seat and fee matrix. General Merit (All India) seats only; three analyses for marks → rank |

## 3.2 The chance of a seat: Safe, Likely, Borderline

- **JEE Main, JEE Advanced, WBJEE, COMEDK:** the student's score gives a rank range (best, middle, worst). For a seat with closing rank C: **Safe** when C is at least the worst rank and at least 1.15 × the middle rank; **Likely** when C is at least the worst rank; **Borderline** when C is at least the best rank; otherwise the seat is out of reach (it may show as "bas thoda sa door", a near miss).
- **BITSAT:** score − cut-off ≥ 10: **Safe**; ≥ 0: **Likely**; ≥ −5: **Borderline**; below that, out of reach.
- Per program the list shows the **easiest seat path** the student can get (quota, category, PwD, female-only), or the nearest miss.

## 3.3 The tools

- **Rank World:** marks in (JEE Main: category, PwD, paper type), the expected rank and percentile out; JEE shows all three paper types side by side; COMEDK and WBJEE show what each analysis says. Under the card: "Is score se colleges dekho" (the same score goes into College World) and WhatsApp.
- **College World:** details and a score in, then every college-branch in reach as its own card with "Cutoff dekho ›", 25 a page, a filter panel (college type, branch, PDF), and the near misses as cards too. A tap opens the **college sheet**: that branch's closing rank in every round (R1 to the last CSAB / JAC round) as a ladder, then top branches × every round, seat-path switches and the official link.
- **Cut off:** one college → all its branches, or one branch → its 100 most wanted college-branches, every round's 2026 cut-off. A score is optional: with it only reachable rows stay, tagged Safe, Likely or Borderline.
- **Target marks:** a college → branch by branch, the marks 2026's closing rank needed (JEE Main per paper type and round, COMEDK as the range of the three analyses, BITSAT straight from the cut-off).
- **College compare:** search any college (JEE Main, COMEDK, a BITS campus), add 2–3, read them side by side (marks for the easiest branch, Computer Science and the toughest branch, branches, seats, fee). "Meri shortlist": everything added, with remove, PDF and a WhatsApp Shortlist card.
- **Dream college:** up to 5 dream colleges per exam and the student's recent full-mock scores. **In the new app this list is the new app's own** (JEELIVE keeps it with a JEELIVE account and merges edits from several phones without losing one).
- **Percentile chart:** 99.9 to 80 percentile, one line open at a time with its 20 most wanted seats.
- **PDFs:** every Rank list as a white A4 PDF, drawn on the server from the same functions that answer the screen, so the paper and the screen always agree; the two fonts are subset into each file (a 50-row list is about 40–70 KB). "WhatsApp" sends the file straight to a friend; "PDF" saves or prints it.
- **Sharing:** the Rank Card picture (drawn off screen in the black metal style) with a short caption.

[[shots: k01_rank_world_form | Rank World: the marks card (JEE Main) ; k02_rank_world_result | Rank World's answer for 187 marks ; k03_rank_world_more | Under the answer ; k05_college_world | College World ; k04_cut_off | Cut off ; k06_target_marks | Target marks ; k07_compare | College compare ; k08_dream_college | Dream college]]

[[shots: k01_rank_world_form_340 | Rank World at 340 × 720 ; k02_rank_world_result_340 | Its answer at 340 × 720 ; k05_college_world_340 | College World at 340 × 720]]

## 3.4 Rank on JEELIVE's server

Appendix C lists every Rank route of JEELIVE's server (`/api/rank/…`) and Appendix B every Rank module's notes and fixed values. The new app builds its own server over the same files. When the files change (a new round's cut-offs), the feed's `rank_tables` dataset changes version, and the new app applies it (Part 5).
