# Phase 13 · Dark tokens and featured cards (G2 part 3 of 10)

Phase version: phase-13
Context: `../overview.md`; pockets: `../plan/G02.md` › Phase 13; fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/06_BRAND.md` §3 "Dark mode" and "Featured dark cards". Phase 12 delivered: 36 light token values exactly per 06 §3, `.exam-color-neet-ug`, browser-bar colour from one place (`theme.js`), TOKENS.md. Phase 11.1 delivered: traced master logo (score 0.967), one SVG header logo for light and dark (6.2 KB), icons / social card / PDF / share rebuilt. FIX_LIST holds the hard-coded colours (red primary buttons, navy active pill, learn-amber / red, selection, scrollbar) for Phases 13–18.

## Overall goal
The dark theme takes NeetLive's values exactly as 06 §3 lists them: navy ground `#0B122B`, card `#121A38`, raised `#1A2550`, body `#E8EAF2`, muted `#A9B1C9`, brand text and active tab Baby Pink 200, links `#9DB4FF`, the dark primary button gradient (`#2F5FE6 → #1F48C9` with glow), danger text `#FF7A85`, correct `#34D399`, orange with navy text. Featured dark cards (`.feature-dark`, series hero, score card) become navy with a royal-blue glow top right and a baby-pink glow bottom left. Token values and these card styles only. Names, layout and testids unchanged.

Decisions:
- One pocket per token group / card (B–T in the plan). Dark selection and scrollbar colours: take them from tokens in this phase, if they're declared in the theme files (otherwise they stay on the FIX_LIST for Phase 15).
- The browser-bar colour in dark mode is navy `#0B122B`, from the same `theme.js` source.
- The theme toggle and its saved choice must keep working (`lib/theme.js`).
- Files allowed: `app-theme.css` (dark blocks), `index.css` (dark base), the stylesheet(s) that define `.feature-dark`, the series hero and the score card, and `theme.js`. Any other hard-coded colour → FIX_LIST, not this phase.

## Functional requirements
- REQ-145 [always] Every dark token in 06 §3 shall hold exactly its guide value (script vs the table).
- REQ-146 [always] `.feature-dark`, the series hero card and the score card shall render navy with the two glows in dark mode, and keep their light-mode look in light mode.
- REQ-147 [always] Dark-mode text-on-surface pairs for body text shall reach ≥ 4.5 : 1, large text ≥ 3 : 1 (script; results in TOKENS.md dark section).
- REQ-148 [event] When the student switches the theme, the choice shall persist across reload and pages.
- REQ-149 [always] Token names, fonts, radius, spacing, motion, success / review values shall be unchanged.
- REQ-150 [always] Dark pictures of landing, Home, a section list, the series hub, a result (bridge TEST), /owner-login and /super-admin at 340 / 390 / 1440 px shall be indexed beside the before-pictures; boxes ± 2 px; testid counts equal.
- REQ-151 [always] Only the allowed files shall change.

## Quality requirements
Q-9, Q-13, Q-19 (median of 3), Q-27, Q-28, Q-30 (dark table), Q-31 (dark pairs) apply.
