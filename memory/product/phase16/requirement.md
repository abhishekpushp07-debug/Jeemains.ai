# Phase 16 · Paper and practice sheets → tokens (G2 part 6 of 10)

Phase version: phase-16
Context: `../overview.md`; pockets: `../plan/G02.md` › Phase 16; fixed A / Y / Z: `../plan/README.md`. Phase 15 delivered: 17 shell sheets + `public/index.html` on tokens (1,047 swapped, 862 kept with reasons in `COLOUR_KEPT_P15.csv`), navy first paint, Mission tiles even, CSS gzip −1.3 %. Guard learned: `app-theme.css` must load after the older sheets (`App.js` import order).

## Overall goal
Every Phase 16 row of COLOUR_MAP (863 rows: player palette states, player top bar and timer, get-ready, instructions, result-look, result-analysis, analysis2, misfire, mytests-look, choice, highchance, score200, matched-student, testpass, learning-workspace, competitions, compare, profile, auth screens, info pages) uses its mapped token. Same method as Phase 15: one file per pocket, check + light/dark pictures after each. Colours only.

Decisions:
- Player states use the Phase 14 tokens: answered green, not answered royal red, marked for review violet, current = royal-blue ring, pending-save as its existing style on tokens. The palette must stay readable at 340 px, light and dark.
- Result: correct green, incorrect royal red, skipped orange tint with a navy label (never white on orange). Result step tabs and "Report download" card → royal blue (action), as in the Phase 13 leftover list.
- First pocket: a small test that fails if `App.js` stops importing `app-theme.css` after the older sheets (guard for the Phase 15 finding). Test-only, MACHINE.
- Sheets for BITSAT / COMEDK (never rendered): skip and record.
- The bridge TEST paper (30 Q, 3 subjects for now) is used for the player / result / analysis pictures; the 4-subject layout comes in G3.

## Functional requirements
- REQ-165 [always] Every Phase 16 COLOUR_MAP row shall use its target token (check: 0 remaining, kept rows with reasons in `COLOUR_KEPT_P16.csv`).
- REQ-166 [always] The player palette shall show the four states in their token colours, distinguishable in light and dark at 340 px (each state also differs by its label or shape, not colour alone).
- REQ-167 [always] Result and analysis shall show correct / incorrect / skipped in their tokens with ≥ 4.5 : 1 text.
- REQ-168 [always] Result step tabs and action cards shall be royal blue; no JeeLive red remains on the player, result, analysis, misfire, my tests, practice products, competitions, compare, profile, auth or info screens.
- REQ-169 [always] A test shall fail if `app-theme.css` is not imported after the older stylesheets.
- REQ-170 [always] No layout, spacing, font, testid or Hinglish change.
- REQ-171 [always] Pictures at 340 / 390 / 1440, light + dark, of every changed screen, indexed beside the before-pictures.

## Quality requirements
Q-9, Q-13, Q-19, Q-27, Q-28, Q-32 apply; CSS gzip ≤ +3 % vs Phase 15.
