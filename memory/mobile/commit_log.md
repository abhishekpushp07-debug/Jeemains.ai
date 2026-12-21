
## Phase 62-UI — Important blood-red
- **Commit (base)**: 9e089533a2e46d419e6fe3745d6497aa8dae4294
- **Date**: 2026-12-17T08:31:58Z
- **Changes**: blood-red glossy Important tab + swinging diagonal ray; Important deck segmented tabs + sliding line, blood-red card frame/ribbon/title, Power sheet red headings, empty-state Open chapters button
- **Files modified**: frontend/src/witcards/{SubjectScreen,CardFace,PowerSheet,Balloon}.tsx, frontend/app/cards/important.tsx

## Phase 63a — Liquid Glass foundation
- **Commit (base)**: 1ebbfc03f87591ef1b8b46bd325738b7c4a94497
- **Date**: 2026-12-19T22:06:26Z
- **Changes**: src/glass/liquid design system (material, droplet lens, press glow, flags), liquid tokens, upgraded GlassSurface/GlassCard/Lens/Segmented/RoundButton/GlassPill/PressScale, GlassTabBar, WaterSwitch, controls; expo-glass-effect installed; Android blur target via tabs screenLayout
- **Report**: /app/memory/product/phase63/63a_report.md

## Phase 76: live glass key-fact faces
- **Commit (base)**: 2fd1c8361b2cdf007aa938a6621fb19a5ff5220f
- **Date**: 2026-12-20T15:12:06Z
- **Changes**: KeyFactFace + fit (src/keyfact), wired into Chapter Stories plate and Important deck, face prefetch skipped, optional ring-slide face, dev /face-lab gallery
- **Files modified**: src/keyfact/{KeyFactFace.tsx,fit.ts,widths.ts}, app/face-lab.tsx, src/witcards/{WitCardView,CardFace,data}.tsx, src/chapterstories/ChapterViewer.tsx, app/cards/important.tsx, src/stories/{SlideCard.tsx,api.ts}

## Phase 76 v2: key-fact faces without duplication
- **Commit (base)**: 2fd1c8361b2cdf007aa938a6621fb19a5ff5220f
- **Date**: 2026-12-20T15:42:20Z
- **Changes**: hero panel with no repeated term (chip_kind label + chip hero / gist takeaway), Important deck gist faces and formula-repeating chips as a slim glass strip with hero title + gist, caret superscripts, 640-tall fallbacks 1,068 → 0
- **Files modified**: src/keyfact/{fit.ts,KeyFactFace.tsx}, src/witcards/{CardFace.tsx,WitCardView.tsx,fit.ts}, app/cards/important.tsx, app/face-lab.tsx

## Phase 94a: Match setup flow (behind a flag)
- **Commit (base)**: 2fd1c8361b2cdf007aa938a6621fb19a5ff5220f
- **Date**: 2026-12-20T22:30:01Z
- **Changes**: app/match (setup + play placeholder) gated by DEV_ROUTES or the match.enabled flag; subject chips, chapter lists by class with level badges, select all/clear, level droplet slider with tiers and defaults; src/match/state/levels.ts (match.levels.v1 + sync seam)
- **Files**: app/match/{index,play}.tsx, src/match/state/levels.ts, src/match/ui/setup/{gate.tsx,subjects.ts,SubjectChips.tsx,ChapterList.tsx,LevelSlider.tsx,LevelDock.tsx,MatchSetup.tsx,PlayPlaceholder.tsx}

## Phase 94b — Match game UI v1 (setup → play → results, gated)
- **Commit**: 2fd1c8361b2cdf007aa938a6621fb19a5ff5220f
- **Date**: 2026-12-21T06:55:43Z
- **Changes**: gzip pack decode + ETag cache + session start/finish client; game hook on engine public API; production board, HUD, learned strip/peek, trap toast, stuck rescue, pause/quit, coach marks, results with server replay + level change; setup Coming soon / ceiling note / multi-chapter notice
- **Files modified**: app/match/play.tsx, src/match/state/{api,gunzip}.ts, src/match/ui/game/*, src/match/ui/setup/{MatchSetup,ChapterList}.tsx
- **Report**: /app/memory/product/phase94b/report.md

## Phase 94b v2 — review fixes (no mid-word hyphens, ω glyph, quiet ice, toast, results/coach buttons, anchor glow)
- **Commit**: 2fd1c8361b2cdf007aa938a6621fb19a5ff5220f
- **Date**: 2026-12-21T07:17:46Z
- **Files modified**: src/match/ui/Tile.tsx, src/match/ui/tileText.ts (new), src/match/ui/game/{Overlays,Results}.tsx, src/match/ui/game/useMatchGame.ts
- **Report**: /app/memory/product/phase94b/report.md (Fixes v2)

## Phase 94b v3 — red & white droplet glass + official Geist Bold v1.10.0
- **Commit**: 2fd1c8361b2cdf007aa938a6621fb19a5ff5220f
- **Date**: 2026-12-21T08:01:53Z
- **Files modified**: src/match/ui/palette.ts (new), src/match/ui/{Tile,Board,tileText}.tsx/ts, src/match/ui/game/{GameBoard,Overlays,PlayScreen}.tsx, assets/fonts/Geist-700.ttf + Geist-OFL.txt (owner-approved exception)
- **Report**: /app/memory/product/phase94b/report.md (v3 section)

## Phase 94b v4 — colourful droplets + iteration_117 fixes (a/b/c)
- **Commit**: 2fd1c8361b2cdf007aa938a6621fb19a5ff5220f
- **Date**: 2026-12-21T09:54:40Z
- **Files modified**: src/match/ui/{colours.ts,Symbol.tsx} (new), src/match/ui/{Tile.tsx,tileText.ts,palette.ts}, src/match/ui/game/{GameBoard,Overlays,PlayScreen}.tsx
- **Report**: /app/memory/product/phase94b/report.md (v4 section)

## Phase 94b v4.1 — near-square cells, crystal ice, vector arrows, dev Force trap
- **Commit**: 2fd1c8361b2cdf007aa938a6621fb19a5ff5220f
- **Date**: 2026-12-21T10:07:28Z
- **Files modified**: src/match/ui/{Board,Tile,Vec(new),MatchLab}.tsx, src/match/ui/{tileText,palette}.ts, src/match/ui/game/{useMatchGame.ts,PlayScreen.tsx,Overlays.tsx}
- **Report**: /app/memory/product/phase94b/report.md (v4.1)

## Match UI v4.2 — squares & circles
- **Commit**: 2fd1c8361b2cdf007aa938a6621fb19a5ff5220f (base; changes auto-committed after)
- **Changes**: 1:1 cells / square board; facts rounded squares r=0.2; anchors perfect circles (cap row symbol+k/n), misfits -> rounded square + ring badge; shape-aware per-line text fit; minus (U+2212) break; VecText keeps spaces; misfit list phase94b/anchor_circle_misfits.json (194 @340)
- **Files modified**: src/match/ui/{Board,Tile,Vec,MatchLab}.tsx, src/match/ui/tileText.ts, src/match/ui/game/GameBoard.tsx

## Match UI v5 — the owner's "pyara" look + timed rounds (local adapter)
- **Commit**: (src/match is untracked in git; see phase94c/report.md)
- **Changes**: NEET pink / JEE teal world (gradient, waves, bubbles), owner HUD (hearts, score/best, TIME ring + MOVES badges, hint/tiles-left/stars/undo/help), frosted board + inset cells, candy gloss tiles with gold ×k pill, status line, cleared/failed results, butter springs + 1-ahead swipe queue, round state + adapter (src/match/state/round.ts)
- **Files**: src/match/ui/{world.ts,World.tsx,Tile.tsx,Board.tsx}, src/match/ui/game/{Hud5,HudV5,Results,PlayScreen,GameBoard,useMatchGame,Overlays}.tsx|ts, src/match/ui/setup/MatchSetup.tsx, src/match/state/round.ts

## Iteration — Match real rules 2.0.0 wiring
- **Commit**: 2fd1c8361b2cdf007aa938a6621fb19a5ff5220f
- **Date**: 2026-12-21T15:47:07Z
- **Changes**: online rounds on the real v2 engine (startRound/step/tick 250 ms/finishRound) + /api/match/v1 sessions 2.0.0; RoundLog with ≥80 ms deltas and paused clock; server-verified results and next_level; offline practice not scored; vector arrows in chips/peek/hold; centred play block; staggered opening pop-in; dev auto now real-time
- **Files modified**: frontend/src/match/ui/game/{useMatchGame.ts,Results.tsx,Overlays.tsx,PlayScreen.tsx,GameBoard.tsx}, src/match/ui/{Tile.tsx,Vec.tsx,MatchLab.tsx}, src/match/state/{api.ts,round.ts}
- **Evidence**: /app/memory/product/phase94c/report.md "Real engine wiring"; prod_checks_real.json; shots/*_real.png

## Iteration — Match v5.1 vivid (jelly candy)
- **Commit**: 2fd1c8361b2cdf007aa938a6621fb19a5ff5220f
- **Date**: 2026-12-21T16:26:00Z
- **Changes**: vivid 9-hue palette + jelly tiles (diagonal body, inner glow, specular cap, sparkles, own-colour halo, anchor glow + white ring, r 0.32 squircles with 12 px-safe fallback); dark 1 px outline text; white frosted board + deeper rose/teal cells (cells fade under circle anchors); richer worlds (corners, swirls, more bubbles); glossy HUD (hint, glass undo/help, ringed TIME/MOVES, candy hearts, glossy bar/stars); accentText token; subject tabs filtering the NEXT round (setDeal); fixed react-native-web split shadow props (were black / zero radius)
- **Files modified**: frontend/src/match/ui/{Tile.tsx,Board.tsx,World.tsx,world.ts,colours.ts,tileText.ts}, src/match/ui/game/{Hud5.tsx,HudV5.tsx,PlayScreen.tsx,Results.tsx,useMatchGame.ts,SubjectTabs.tsx(new)}
- **Evidence**: phase94c/report.md "v5.1 vivid"; contrast_v51.json; prod_checks_v51.json; check_tabs_v51.json; shots/*_v51.png

## Iteration — Match v5.2 smaller tile font
- **Commit**: 55b6a01b2190ad065cfa26733aa8e43bc2b46194
- **Date**: 2026-12-21T16:53:42Z
- **Changes**: tile font ladder 12.5/12 (was 15..12); comfortable inner pad (4 % side) when it fits cleanly, else the v5.1 layout; learned vec chip 12; tabs shorten Chemistry when it would truncate
- **Files modified**: frontend/src/match/ui/{tileText.ts}, src/match/ui/game/{Overlays.tsx,SubjectTabs.tsx}
- **Evidence**: phase94c/report.md "v5.2 smaller tile font"; font_audit_v52.json; shots/board_*_v52.png

## Iteration — Match v5.3 colours never hint
- **Commit**: 55b6a01b2190ad065cfa26733aa8e43bc2b46194
- **Date**: 2026-12-21T17:04:21Z
- **Changes**: removed L<=20 hint mode; facts decor-only at every level, never an anchor's hue (coral blocked beside red), seeded + spread (no touching same, least-used), no symbol; +3 fact-only hues (orange, sky, coral); tip always "Match each fact to its formula"; one-time line on first ever round (key v2); tester check `hues` replaced
- **Files modified**: frontend/src/match/ui/colours.ts, src/match/ui/game/{GameBoard.tsx,PlayScreen.tsx,Overlays.tsx}, src/match/state/round.ts
- **Evidence**: phase94c/report.md "v5.3 colours never hint"; check_hues_v53.json; contrast_v53.json; shots/board_*_v53.png
