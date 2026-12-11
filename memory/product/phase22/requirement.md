# Phase 22: Rank shell (inverted theme), Meri details, JEE Main Rank World, Percentile chart

Version: phase-22. Builds on Phases 1–2 (Home's three Rank cards, Rank files copied with checksums) and Phase 3 (accounts). Product rules: `../overview.md` (F-21; UI rule "Rank is inverted against Home"; edge rule "Unofficial marks → rank … never called official").

Source of truth: JEELIVE reference `frontend/app/(tabs)/rank.tsx`, `frontend/src/rank/` (`ToolGrid.tsx`, `ProfileBar.tsx`, `profile.ts`, `profileSync.ts`, `RankPredictor.tsx`, `PercentileChart.tsx`, `MetalCard.tsx`, `ResultCard.tsx`, `controls.tsx`, `share.ts`), `frontend/src/shareCard.ts`, `backend/rank_predictor.py` (`/meta`, `/estimate`, curves, `_k`, category/PwD rank, CHART, notes), `rank_tools.py` (`/percentile`), `backend/rank_data/jee_main_2026.json.gz` (our Phase 2 copy). Copy formulas, numbers and Hinglish copy exactly; visuals in Wit Cards glass + `src/kit/` (drum/wheel picker, stepper, segmented lens, glass inputs). Brand in titles and share text is **Wit Cards** (e.g. "Wit Cards · Rank").

Theme: Rank uses the theme **opposite** to Home (Home light → Rank dark, Home dark → Rank light), switching smoothly on entering/leaving the tab.

Scope limits: tiles CUT OFF, TARGET MARKS, COLLEGE WORLD, COLLEGE COMPARE, DREAM COLLEGE exist on the grid but open a short "Jald aa raha hai" state (Phases 23–24). Exam switches show JEE Main only now (BITSAT, COMEDK, JEE Advanced, WBJEE come in Phase 25). NEET students see the Rank tab with "NEET Rank World jald aa raha hai — MCC aur har state ke saath" and the JEE tools hidden (Phase 31).

## Functional requirements

### Rank shell
- REQ-520 [event] When the student opens the Rank tab, the system shall show "Wit Cards · Rank", "Rank & college world", the data subline, the "Meri details" bar and the 6-tile grid (RANK WORLD "marks se rank", CUT OFF "college / branch", TARGET MARKS "college ke liye", COLLEGE WORLD "colleges + cutoffs", COLLEGE COMPARE "side by side", DREAM COLLEGE "kitne marks door") in the inverted theme.
- REQ-521 [event] When a tile is tapped, the system shall open that tool in place, keep each opened tool's answer while switching, and scroll to it.
- REQ-522 [event] When the app opens `/rank?tool=world|cutoff|target` (Home's cards), the system shall open that tool directly.
- REQ-523 [always] The system shall show the footer notes "2026 ke data par estimate. Asli cutoff har saal badalta hai." and the data-sources line naming NTA JEE Main 2026.

### Meri details
- REQ-525 [state] While no details are saved, the system shall show "Add details" / "Marks, percentile, rank aur category. Har tool mein pehle se bhare milenge." / "Click"; once saved, "Meri details", the summary line and "Edit".
- REQ-526 [event] When the form opens, the system shall show JEELIVE's intro, JEE fields Marks / 300, Percentile, Rank (CRL) with placeholders, Paper (Tough/Normal/Easy, only with marks), category chips General/EWS/OBC-NCL/SC/ST, Female, PwD, Home state picker ("No home state"), "Save karo" and "Meri details hatao" (interpreted: BITSAT and COMEDK sections come in Phase 25).
- REQ-527 [unwanted] If a value is out of range, then the system shall show JEELIVE's exact error (e.g. "JEE Main marks −75 se 300 ke beech poore ank mein daalo.").
- REQ-528 [event] When the student saves, the system shall prefill every Rank tool, show "Save ho gaya. Har tool mein bhar diya; kisi bhi tool mein alag se badal sakte ho.", and keep tool edits from changing the details.
- REQ-529 [state] While more than one score is filled, the system shall use Rank, then Percentile, then Marks, with JEELIVE's note.
- REQ-530 [event] When a signed-in student saves or removes details, the system shall store them on their Wit Cards account and restore them on another phone (newest wins); guests keep them on the phone and merge once on sign-up.

### JEE Main Rank World
- REQ-535 [event] When the student enters marks (−75..300), paper type and category (+PwD) and taps "Predict rank", the system shall compute with JEELIVE's 2026 curves and formulas: percentile from the paper's curve, CRL rank = k(p) × (100−p)/100 × 15,38,468 with JEELIVE's k blend, range width and category / PwD estimates.
- REQ-536 [event] When the result shows, the system shall render the JEELIVE card in Wit Cards glass: "JEE MAIN 2026", "EXPECTED PERCENTILE", "RANK (CRL) lo – hi", category and PwD rank lines, "YOUR SCORE" summary, "№ mid of 15,38,468", "Is score se colleges dekho" (opens the College World placeholder now), and share.
- REQ-537 [state] While a result shows, the system shall show "Paper type ke hisaab se" with Tough/Normal/Easy rows (percentile, rank), "aapka paper" on the chosen one; tapping a row recomputes; with JEELIVE's notes and the spread line.
- REQ-538 [unwanted] If marks are empty or out of range, then the system shall show "Marks daalo." / "Marks −75 se 300 ke beech poore ank mein daalo.".
- REQ-539 [always] The system shall show every result as an estimate ("Ye 2026 ke data par andaaza hai, guarantee nahi."), never as official.
- REQ-540 [always] The system shall format numbers with Indian grouping (15,38,468).

### Percentile chart
- REQ-545 [event] When the student opens "Percentile chart", the system shall list JEELIVE's 50 percentile lines (99.9 → 80) with "PERCENTILE", "~ RANK", "~ MARKS*" and the footnote "*Normal paper mein lagbhag marks. …".
- REQ-546 [state] While on the chart, the system shall offer category chips that change "~ RANK" to that category's estimate (interpreted), and branch chips kept for Phase 23 seat lists.
- REQ-547 [event] When a chart row is tapped, the system shall open the matching Rank World result for that percentile (interpreted: top-20 seats arrive with College World in Phase 23).

### Share
- REQ-550 [event] When the student taps share on Rank World, the system shall make a 4:5 Wit Cards rank card and the WhatsApp caption "🎯 Mera Wit Cards Rank World · JEE Main 2026 / {summary} / Rank (CRL): lo – hi …", with "2026 ke data par estimate, guarantee nahi." and the invite line, sent via api.whatsapp.com.

## Quality requirements
```
Q-140 Tag: Rank.Accuracy (trust)
      Scale: difference between Wit Cards and JEELIVE's backend formulas for the same inputs (percentile, CRL lo/mid/hi, category, PwD)
      Meter: 1,000 random inputs across marks −75..300, 3 papers, 5 categories, PwD; plus JEELIVE checks 99.9→1,537; 99→15,282; 90→147,301; 80→296,056; 187 Normal ≈ 11,480
      Must: 0 differences   Plan: 0
Q-141 Tag: Rank.Speed
      Scale: ms from "Predict rank" to card shown (median of 20)
      Meter: browser timing
      Must: 800   Plan: 250
Q-142 Tag: Details.Sync (lost my stuff)
      Scale: saved details lost across sign-out/sign-in, second phone, guest merge
      Meter: 10 scripted cases
      Must: 0   Plan: 0
Q-143 Tag: Theme.Inversion
      Scale: Rank screens not in the opposite theme to Home; visible flash on switching
      Meter: screenshots both Home themes
      Must: 0   Plan: 0
Q-144 Tag: Layout
      Scale: cut or overlapping text on Rank shell, details form, Rank World, chart, share card at 390×844 and 340×720, both themes
      Meter: automated + visual
      Must: 0   Plan: 0
```
