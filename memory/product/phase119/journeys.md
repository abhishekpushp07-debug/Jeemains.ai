# Phase 119 journeys: launch regression

superseded: none.

- id: JRN-11901
  steps: As a fresh JEE guest, open Home, then tap each Explore tile and each Stories bubble (Formula, Dream, Match, English Soon, LR Soon). Repeat as a NEET guest.
  expected:
    - JEE row: Formula, Dream (target art), ∞ Match, English/LR Soon.
    - NEET row: Formula, Dream, Match · Soon, the 8 NEET rings.
    - Every tap opens its screen or a friendly Soon note. Light and dark both render.

- id: JRN-11902
  steps: Open Physics (JEE) and Biology (NEET), use the Formula row, open the Important deck and a chapter, and flip 5 cards.
  expected: Everything works, formulas render (no raw `_{in}`), and the Formula stories open.

- id: JRN-11903
  steps: Play an RF solo round on JEE and on NEET, and open the RF daily.
  expected: The rounds fill and finish with results, and the daily loads with no 500.

- id: JRN-11904
  steps: Tap ∞ Match, see the glass tabs, pick chapters on 2 tabs, try picking 6, then play a round to results. Reload mid-round once.
  expected: A guide shows on first open. The 6th pick shows "Pick up to 5 chapters". The round plays, the results show, and Resume works after the reload.

- id: JRN-11905
  steps: Use the JEE Rank tools (JoSAA, COMEDK, BITSAT). Then open NEET Rank with a rank, pick Maharashtra, then Bihar, then Uttar Pradesh.
  expected:
    - The tools give results.
    - MH and BR show "State quota 85 %" sections with their sources.
    - UP shows "Not published" plus the official link.

- id: JRN-11906
  steps: Open Colleges, search "IIT", open a college page and a medical college page, compare two, then choose a dream college and return Home.
  expected: Names only (no boxes), 0 college image requests, and the Home Dream label shows the college's short name.

- id: JRN-11907
  steps: Create an account with a PIN on browser A. On browser B, use Forgot PIN for that number, then try Delete account on B. Open A again. Also try Forgot PIN for a number with no account.
  expected:
    - A stays signed in and shows the "PIN was changed" banner.
    - B's delete is blocked (7 days).
    - The unknown number gets the same reply as a real one.
    - The privacy, terms and delete pages open logged out, and Me shows the version and support.

- id: JRN-11908
  steps: Block the API, then open Home, a chapter, Match setup and Colleges. Also hit /perf-lab, /design-lab and the dev APIs on a production-mode check, and check the security headers.
  expected: Error cards with Retry or cached content, never blank. The dev routes are locked in production mode, and the security headers are present.
