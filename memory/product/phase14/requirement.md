# Phase 14 · The red-meaning map (G2 part 4 of 10)

Phase version: phase-14
Context: `../overview.md`; pockets: `../plan/G02.md` › Phase 14; fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/06_BRAND.md` §2 "What each colour means", §4, §5 (the hard-coded colours table). Phases 12–13 delivered: light and dark token values exact (checkers `tokens_light` / `tokens_dark` = 0 differences), featured navy cards, browser bar from `theme.js`. FIX_LIST holds the known hard-coded leftovers: header background, "Open series hub", result "Report download" card and step tabs, the pink streak card, rank / my-tests / result styles, `public/index.html` `#08080A` pre-script flash, learn-amber / red, selection, scrollbar.

## Overall goal
Before any hard-coded colour is touched (Phases 15–18), build one complete, reviewed map: every hard-coded colour in `frontend/src/**/*.{css,js,jsx}`, `frontend/public/index.html` and the backend picture/PDF makers, classed by **meaning**, with the token it must become. JeeLive used red for two different jobs (brand/action and danger/wrong). NeetLive splits them: brand/action → royal blue, danger/wrong → royal red. Getting that split right per occurrence is the point of this phase. Add the missing tokens (additive only). No component file is recoloured in this phase.

Decisions:
- Classes: `brand-action` (→ royal blue tokens), `danger-wrong` (→ royal red), `live-now` (→ orange, dark text), `warmth-grouping` (→ baby pink grounds / pink ink text), `dark-stage` (→ navy family), `correct` (green, keep), `review` (violet, keep), `medal` (gold, keep → `--medal-gold` token), `data-chart` (→ subject / chart tokens), `neutral` (greys → existing neutral tokens), `third-party` (leave).
- Rule-based first pass in one script (selector and file name hints: error / wrong / delete / danger → danger-wrong; btn / primary / active / cta / link / toggle → brand-action; live / today / streak → live-now …), then a manual review of every row the rules can't settle. A row is never left "unknown".
- New tokens (light + dark, additive): `--medal-gold`, `--subj-physics #2350D9`, `--subj-chemistry #FA771E`, `--subj-botany #0E7C45`, `--subj-zoology #A3164F`, chip tokens (live / draft / scheduled / off / library), `--toggle-on`, player-state tokens (answered / not-answered / review / current), result tokens (correct / incorrect / skipped). Values per 06 §2 / §4 / §5.
- Output: `/app/memory/neetlive/COLOUR_MAP.csv` (file, line, selector or component, hex/rgb, class, target token, phase 15/16/17/18), plus per-phase work lists with counts.

## Functional requirements
- REQ-152 [always] COLOUR_MAP.csv shall list every hard-coded colour literal (hex, rgb/rgba, hsl, named non-neutral) in the scanned files, with no row lacking a class and a target.
- REQ-153 [always] Every row classed `brand-action` or `danger-wrong` that came from a JeeLive red shall carry the reason for its class (selector / usage).
- REQ-154 [always] The new tokens shall be added to `app-theme.css` light and dark, additively; the token checkers stay at 0 differences for existing tokens.
- REQ-155 [always] Each 06 §5 table row shall map to at least one COLOUR_MAP row (coverage check).
- REQ-156 [always] Work lists shall exist for Phase 15 (student shell), 16 (paper and practice), 17 (Super Admin), 18 (JS inline, SVG, charts, backend PDF / share), with counts per file.
- REQ-157 [always] No component stylesheet or JS file shall be recoloured in this phase (diff check: only `app-theme.css` additive token lines, scripts, memory).
- REQ-158 [always] Contrast for each new token against its intended ground shall be ≥ 4.5 : 1 for text use, ≥ 3 : 1 for non-text (recorded).

## Quality requirements
Q-9, Q-13, Q-19, Q-27, Q-30 apply.
```
Q-32 Tag: Brand.MapComplete
     Scale: hard-coded colour literals in scanned files without a COLOUR_MAP row (or with class unknown)
     Meter: re-scan script vs the CSV
     Must: 0
     Plan: 0
```
