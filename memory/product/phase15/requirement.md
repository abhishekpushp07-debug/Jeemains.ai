# Phase 15 · Student shell sheets → tokens (G2 part 5 of 10)

Phase version: phase-15
Context: `../overview.md`; pockets: `../plan/G02.md` › Phase 15; fixed A / Y / Z: `../plan/README.md`. Phase 14 delivered: `COLOUR_MAP.csv` (3,296 literals, 0 unknown), `colour_map.py check`, `COLOUR_WORKLISTS.md` (**Phase 15 = 1,909 rows**), 32 new tokens (light + dark), the rule that chemistry orange and gold need a navy label or an edge on white.

## Overall goal
Every Phase 15 row of COLOUR_MAP (student shell: App.css, vibrant-ui.css, simple-navigation.css, exam-light.css, jee-hub.css, live-series.css, series-app.css, series-streak.css, glow.css, celebrate.css, seo.css, guides.css, pyq.css, appfirst.css, mission.css, dream.css, rank.css, full-mocks.css, exam-refinement.css, plus `public/index.html` pre-script colour) uses its mapped token. Do one file per pocket, in the work-list order. Every value is replaced by `var(--token)` (with the old literal as a fallback only where the guide says so). Colours only.

Decisions:
- `public/index.html` `#08080A` → navy `#0B122B` in dark, white in light (the pre-script flash). This is a literal, since tokens aren't loaded yet; record it as LOCAL.
- Dark header background → navy token. Active nav pill → royal blue (06 §4).
- Mission 3-tile even row (FIX_LIST from Phase 7): it's a layout fix, but it lives in mission.css. Do it here as its own pocket (grid evenly across 3 tiles), with before/after pictures. This is the one allowed layout change in this phase.
- Rapid Fire sheets (rapidfire.css) and BITSAT / COMEDK sheets: skip (never rendered). Record that.
- After each file: `colour_map.py check` for that file shows 0 Phase 15 rows still literal, and the light + dark pictures of the screens using it are taken.

## Functional requirements
- REQ-159 [always] Every Phase 15 COLOUR_MAP row shall use its target token (re-scan: 0 remaining, except rows recorded as kept with a reason).
- REQ-160 [always] No layout, spacing, font, testid or Hinglish text shall change, except the Mission 3-tile pocket.
- REQ-161 [event] When a dark page loads, the first paint shall be navy, not near-black (screenshot at first paint).
- REQ-162 [always] In light and dark mode, the header, nav, landing, Home, hub, section lists, series hub / my-days / streak, mission, dream, rank, guides, PYQ and SEO pages shall show NeetLive colours: action royal blue, danger royal red, live orange with dark text, soft grounds baby pink, dark grounds navy.
- REQ-163 [always] Contrast ≥ 4.5 : 1 for body text on every changed screen (walk script), with orange and gold never carrying white text.
- REQ-164 [always] Pictures at 340 / 390 / 1440 px, light + dark, of every changed screen, indexed beside the before-pictures.

## Quality requirements
Q-9, Q-13, Q-19, Q-27, Q-28, Q-32 apply.
