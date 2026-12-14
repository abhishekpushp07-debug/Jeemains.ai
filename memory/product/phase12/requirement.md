# Phase 12 · Light tokens (G2 part 2 of 10)

Phase version: phase-12
Context: `../overview.md`; pockets: `../plan/G02.md` › Phase 12; fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/06_BRAND.md` §2 (palette and meanings) and §3 (exact token replacements for `frontend/src/app-theme.css` light and `frontend/src/index.css`). Phase 11 delivered: NeetLive logo everywhere, `frontend/src/brand.json`, title/meta/manifest, COPY_LEDGER.csv (123 in-sentence brand/JEE words for Phase 31). Open from Phase 11: the runtime browser-bar colour (white / dark) set by JS; the share-picture address cut-off (FIX_LIST → Phase 18).

## Overall goal
The light theme's design tokens take NeetLive's values exactly as 06 §3 lists them: royal blue = action, baby pink = warmth and grouping, orange = now, royal red = wrong/danger, navy = dark stage, green = correct and violet = review unchanged. Only token **values** change. Token names, fonts, radius, spacing, type scale, z-index and motion are untouched, so JeeLive and NeetLive keep the same token vocabulary (portability).

Decisions:
- Apply 06 §3's light table line by line, one token group per pocket (B–P as in the plan). Where 06 §3 gives HSL for shadcn tokens, use it exactly.
- Add `.exam-color-neet-ug` (additive) per 06 §3 "Exam colour".
- The runtime browser-bar colour: set the light value to `#FFFFFF` (or the token the guide names) and keep dark for Phase 13. Make it read from one place (MACHINE).
- No hard-coded colour in component CSS / JS is touched in this phase (Phases 14–18). So some screens will show mixed colours until then. That is expected and recorded.
- `memory/neetlive/TOKENS.md`: token → old value → new value → role, for light (dark is added in Phase 13).

## Functional requirements
- REQ-137 [always] Every light token listed in 06 §3 (app-theme.css light and index.css) shall hold exactly the new value from 06 §3.
- REQ-138 [always] Token names shall be unchanged, and no token shall be removed (diff of names = 0, except the additive `.exam-color-neet-ug`).
- REQ-139 [always] `--success*` and `--review*` (violet) shall be unchanged.
- REQ-140 [always] Fonts, radius, spacing, type scale, z-index and motion declarations shall be unchanged (diff asserted by script).
- REQ-141 [always] No file other than `app-theme.css`, `index.css` and the one browser-bar colour source shall change in this phase.
- REQ-142 [always] Each text-on-surface token pair used for body text shall reach ≥ 4.5 : 1 contrast, large text ≥ 3 : 1 (script over token pairs, results in TOKENS.md).
- REQ-143 [always] Light-mode pictures of landing, Home, a section list, /owner-login and /super-admin home at 390 and 1440 px shall be taken and indexed beside the before-pictures.
- REQ-144 [always] Layout boxes and data-testid counts on those screens shall be unchanged.

## Quality requirements
Q-9, Q-13, Q-19 (median of 3), Q-27, Q-28 apply.
```
Q-30 Tag: Brand.TokenExactness
     Scale: light tokens of 06 §3 whose value differs from the guide
     Meter: script parsing the CSS vs the 06 §3 table
     Must: 0
     Plan: 0
```
```
Q-31 Tag: Access.TokenContrast
     Scale: body-text token pairs below 4.5 : 1
     Meter: contrast script over token pairs
     Must: 0
     Plan: 0
```
