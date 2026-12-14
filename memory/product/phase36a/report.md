# Phase 36a — Home: Diamond disc, coloured Rank cards, vivid story rings

## 1. Quiz disc — JEELIVE rotating diamond
- New `src/objects/DiamondKey.tsx` replaces `src/objects/Phoenix.tsx` (file removed; the phoenix is gone from
  the disc and from Rapid Fire's win flight in `src/rapid/Celebrate.tsx`, which now flies the diamond).
- Art: JEELIVE's own `rapid-gem.webp` + `rapid-gem-flicker.webp` (copied into `frontend/assets/images`,
  same pattern as JEELIVE `RapidGem.tsx` / `PhoenixDiamond`). Nothing is imported from `/app/jeelive_reference` at runtime.
- Spins CLOCKWISE, 8 s per turn, inside the glass circle (sized so the tips never leave the disc).
- A small fire burns inside: the flicker layer pulses (1.6 s) and glows through the facets.
- Rim keeps its moving colours (ember → gold → rose → teal sweep).
- Web = CSS keyframes, native = Reanimated (UI thread). Paused when the tab is hidden
  (measured `running,running,running` → `paused,paused,paused`), 0 animated nodes under Reduce Motion and Smooth Mode.
- testID `quiz-disc`. GIFs: `shots/diamond_light.gif`, `shots/diamond_dark.gif`.

## 2. Home Rank cards in coloured glass
- `FeatureCard` gained an optional `skin`: Cut off = light-teal glass, Rank World = blood-red glass with white
  text (both looks), Target = royal gold (navy: deep gold with white text).
- Layout, words, art, routes unchanged. Tokens in `theme.ts` (`rankSkin`).

## 3. Home story rings
- Per-subject vivid complementary gradients (`storySubject` in theme): Physics blue↔orange, Chemistry violet↔gold,
  Maths amber↔indigo, Biology green↔magenta, Botany green↔coral, Zoology rose↔teal.
- They turn slowly (12 s, CSS on web / UI thread on native). Seen rings are calm grey and still. Static under Reduce Motion.

## Proof
- Side-by-sides (base | new), 340/390, light/navy: `shots/sbs_*.jpg`; rank cards `shots/a_*_rank.jpg`.
- Isolation (Reduce Motion, both builds): outside the three cards, the rings row and the disc, Home is **0 px** in navy
  at 340 and 390. In light, the only other changed pixels are the cards' own soft drop-shadow halo (≤963 px) and the
  content seen through the floating tab bar's blur when the coloured cards sit under it.
- Contrast: **0 failures / 368 texts** (Home top + scrolled, JEE/NEET, light/navy, 340/390). First pass found the navy
  gold eyebrow at 3.78; fixed with deeper gold + white text.
- 340: no text cuts.
- Speed (CPU 4×, prod builds, Home with motion on): base p95 17 ms / 0 frames >50 ms, new p95 17 ms / 0 >50 ms — identical.
- Size: JS +2.0 KB; plus two diamond images +30.4 KB (assets, loaded once).
- TypeScript clean; ESLint clean on changed files.
- Nothing committed.

---
## 36a follow-up (iteration_40 fix + owner's JEELIVE references ref1–3)
- **Web ring rotation bug fixed**: CSS keyframes now sit on a plain `View` (Reanimated's Animated.View dropped them);
  native turns on the UI thread. Measured on web: every unseen ring's band `running`; hidden tab → animation off;
  Reduce Motion → none.
- **Quiz disc = JEELIVE RapidGem**: dark disc `#0B0B0D` with a royal-blue radial light, thin glowing blue-lavender rim
  `#8FA7F5`; sapphire diamond (JEELIVE artwork) turns clockwise 8 s and tilts (gentle 3D rotateY/rotateX, 4.2 s),
  facet shimmer (white facet flash) + a winking glint; tiny warm flame (`#FFEFCD` core, orange edge) flickers at its heart.
  Label "QUIZ" in gold (navy `#FFC24D` with soft fire glow; light bar `#9A6412` so it stays readable).
  Running on web: 6 animated layers `running`; hidden → `paused`; Reduce Motion / Smooth → 0 animated.
- **Story rings = JEELIVE ring**: band #8439C4 → #AF2D9B → #DB5A4C → #EDC693 turning (4 s, JEELIVE's speed) round a deep
  face with a subtle subject tint and a bold bright icon; a glossy diagonal shine crosses one ring at a time and moves
  ring to ring (one ring per 1.6 s). Seen = calm grey band, still, no shine. The per-subject complementary bands are gone.
- Proof: `shots/vs_ref1.jpg`, `vs_ref2.jpg`, `vs_ref3.jpg` (JEELIVE ring row + disc vs ours light/navy, same moments),
  `shots/rings_shine.gif`, `shots/diamond_light.gif`, `shots/diamond_dark.gif`.
- Contrast 0 / 368 texts; 340 no cuts; Home frame p95 17 ms, 0 > 50 ms (same as base); Android JS bundle compiles.
