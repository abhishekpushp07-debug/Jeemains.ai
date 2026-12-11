# Phase 1 report: Foundation + Home look

Status: built and tested (testing agent iterations 1–2: JRN-1 to JRN-21 pass; JRN-22 = owner's pass, pending).

## Pockets
- **a** The old app moved to `/app/jeelive_reference/` (same sub-paths: `frontend/app|src|assets|constants|tests`, configs, `backend/` incl. `rapidfire/`, `rank_data/`, `rf_art/`, `neetlive/`, `tests/`, `test_reports/`, `memory/*.md`, other root folders in `root/`). All 4,526 tracked files are there, and none of them is git-ignored now. See its README.
- **b** Lean Expo app in `/app/frontend`: four tabs Home, Rank, Quiz, Me. Removed 18 packages the old app needed and this one doesn't (audio, contacts, notifications, webview, katex, share, view-shot, vector-icons, …). Added `expo-blur`.
- **c** FastAPI in `/app/backend`: `core/` (config, db, mongo helpers), `features/health`, `features/home`. Routes: `/api/health`, `/api/app/home`, `/api/openapi.json`, `/api/docs`. The home row lives in Mongo `home_config` (seeded once, insert-if-missing).
- **d** Design tokens: `src/theme.ts`.
- **e** Glass kit: `src/glass/Glass.tsx` (card, blurred surface for bar and note, lens, segmented, round button, pill, press-scale).
- **f** Icons: `src/icons/Icon.tsx`.
- **g** Backgrounds: `src/background/Backdrop.tsx`.
- **h** Typography: `src/type/Text.tsx`.
- **i–j** `src/motion/MotionProvider.tsx` (Reduce Motion, Smooth Mode).
- **k** `src/brand/Logo.tsx` + `wordmarkPath.ts`.
- **l–v** Screens: `app/choose.tsx`, `app/(tabs)/home|rank|quiz|me.tsx`; parts in `src/home`, `src/soon`, `src/nav`, `src/note`, `src/prefs`, `src/exam`.
- **w** `src/net/api.ts` + `src/home/homeConfig.ts`: the built-in row draws first, then the server row (validated, cached on the phone).
- **x** Compact layout under 370 wide or 760 tall.
- **y** The fetch helper only calls our own server's host. `scripts/no_old_app_guard.py` scans the live code and the web build: 0 hits.
- **z** Owner screenshots are in `shots/`. More fit screenshots are in `shots/fit/`, and the automatic check is in `shots/check_report.json`.

## Look
- **Font:** Geist (SIL OFL) in Regular 400, Medium 500 and SemiBold 600. Static, Latin-subset TTFs of 37 KB each, in `assets/fonts`. Tabular numbers are on everywhere.
- **Accent (one per theme):** ice periwinkle, `#A9BCFF` in dark and `#5D78EA` in light. It is used only for the logo spark, the dial arc, the orb tint and the soon-note spark.
- **Dark smoked glass:** graphite gradient `#17191F` → `#0A0B0E`, white glass at 2.5–8.5 %, rim `rgba(255,255,255,0.12)`.
- **Light pearl glass:** pearl gradient `#F5F6F9` → `#E3E6EC`, white frosted glass at 52–86 %.
- **Icons:** one thin line family, Lucide geometry (ISC), vendored as 14 SVG icons, stroke 1.5, round caps.
- **Glass objects:** the orb, dial, story rings and logo are all SVG. No raster images.

## Numbers
- **Q-4** production web export JS (gzip): **547 KB** (2.3 MB raw, one file). Must 1500, plan 900.
- **Q-5** `/api` p95 over 50 sequential calls:
  - health: 157 ms with a new connection each call, 107 ms with keep-alive
  - app/home: 156 ms with a new connection, 131 ms with keep-alive
  - inside the server, both are 2 ms or less
  - Must 300 is met. Plan 100 is met only at server level; the rest is the preview proxy and TLS.
- **Q-1** Home ready: median about 0.5–0.9 s on the production export (5 cold trials). Must 2500.
- **Q-2** exam switch: 50–60 ms (tester). Must 300.
- **Q-3** long tasks above 50 ms while Home loads and scrolls: 3 per trial (one ~110 ms script parse plus two ~55–65 ms renders), measured on this container's slow CPU. Must 3 is met; plan 0 is not.
- **Q-6** fit issues: 0. **Q-7** contrast: at least 4.5:1, measured on screenshot pixels. **Q-8** old-app requests and words: 0. **Q-9** reloads keep both choices.

## Deviations from requirement.md
1. **App identifiers.** `ios.bundleIdentifier` and `android.package` changed from the old app's id to `com.emergent.witcards.kt2g15`. A shared id would make a Wit Cards build replace the old app's store listing, and the old id contained the old name.
2. **Env files.** The old app's lines were removed from the live env files: `EXPO_PUBLIC_…_API` in frontend, and the API, email and branding lines in backend. Originals are kept in `jeelive_reference/frontend/.env` and `jeelive_reference/backend/.env`. `EXPO_PUBLIC_BACKEND_URL` and the packager URLs are unchanged.
3. **Preview port.** Added `RCT_METRO_PORT=3000` to `frontend/.env`. The `frontend` service ran Metro on 8081 while the preview routes `/` to 3000, so the preview answered 502.
4. **Android blur.** Android uses still glass (no live blur). `expo-blur` on Android needs a blur-target wrapper around the screen content, and still glass keeps 60 fps on mid phones. iOS and web get live blur on the tab bar and the note.
5. **iOS 26 tab bar.** iOS 26+ uses the system's native glass tab bar, with SF Symbols in a matching thin style. All other platforms use the Wit Cards capsule with a lens.
6. **Small additions.**
   - Chooser copy: "Choose your exam" and one hint line, since the spec gives none.
   - A "Soon" tag under each ring, small eyebrow labels, a "Back to Home" button on the soon tabs, hints on Me, and a version footer.
7. **Web routes.** Async web routes are off (`app.json`), so the web build is one JS file. This removes a chunk waterfall on first open.

---
# Revision 2 (10 Dec 2026): the old app's placement, our look
Status: built and tested (testing agent iteration 3: JRN-23 to JRN-34 and every still-valid Phase 1 journey pass). JRN-35 (the owner's pass) is pending.

## What changed (placement only; every approved visual is kept)
- **r2-a / r2-b bar:** 5 places: Home, Rank, the raised **Phoenix** "Quiz", Battles, Mission.
  - It is our custom floating glass bar on every platform, iOS 26+ included. This replaces deviation 5 (native tabs are gone).
  - The Phoenix is an SVG emblem (`src/objects/Phoenix.tsx`): a faceted gem carried by two swept line wings with glass veils, and a spark crest. It sits on a raised glass disc.
  - It is pearl on dark smoked glass and graphite on light pearl glass, with no fire colours.
  - It breathes slowly; it stays still under Reduce Motion and Smooth Mode level 2. An active Phoenix gets a thin accent rim.
  - The bar box includes the raise, so the whole key takes touches.
- **r2-c header:** logo + "Wit Cards" on the left, the round profile button on the right. The exam switch is removed from Home.
- **r2-d grid:** "Explore" plus a 2×2 grid (`src/explore/`).
  - JEE: Physics, Chemistry, Mathematics, Colleges. NEET: Physics, Chemistry, Biology, Colleges.
  - Each tile has a glass medallion carrying one line icon from the same family: atom, flask, π, DNA, college building.
  - The Rapid Fire and Rank cards are removed from Home. `src/home/FeatureCard.tsx` is kept, unused (never delete code).
- **r2-e / r2-f pages:**
  - `app/subject/[subject].tsx` (Phase 4 drops chapters in) and `app/colleges/index.tsx` (Phases 17 and 24), both "Jald aa raha hai" with a back button.
  - Unknown subject ids go back to Home.
- **r2-g / r2-h tabs:** `app/(tabs)/battles.tsx` shows the empty note and "Quiz kholo" (opens Quiz). `app/(tabs)/mission.tsx` shows "Jald aa raha hai".
- **r2-i Me:** moved from a tab to the stack screen `app/me.tsx`, opened from the profile button, with a back button.
- **r2-j / r2-k fit and shots:**
  - Fit issues: 0 at 390 and 340 in both themes (`scripts/phase1_r2_shots.py`).
  - Screenshots are in `shots/r2/`: Home (8), the bar close-up (2), Battles (2) and Me (2).

## Numbers after Revision 2
- **Q-4** web JS (gzip): 537 KB.
- **Q-1** Home ready: median 419 ms.
- **Q-3** long tasks: 1, the script parse of about 95 ms.
- **Q-8** old-app requests and words: 0.
- **Q-11** Phoenix contrast: 2 of 2 themes.
- **Q-12** clipped labels or overlapping keys in the bar: 0.

## Deviations
- The chooser hint now reads "You can change it any time in Me.", because the exam switch left Home.
- A subject that belongs to the other exam (e.g. /subject/biology while on JEE) still opens if typed as a URL. It is unreachable from the app.

---
# Revision 3 (10 Dec 2026): a real Phoenix, lucid glass, a scrolling Home, a warrior for Battles
Status: built and tested (testing agent iterations 4–5). JRN-47 (the owner's pass) is pending.

## What changed
- **r3-a / r3-b Phoenix:**
  - Traced with potrace from `design_refs/phoenix/phoenix_line_C.jpg`: threshold on the white strokes only, then cleaned up. The generated path lives in `src/objects/tracedArt.ts`, and a copy is in `phase1/brand/phoenix_traced.svg`.
  - It has a pearl → ice-blue sheen on dark and a graphite → slate-blue sheen on light.
  - It fills a raised glossy glass bubble: 68 pt, or 62 pt below 370 wide.
  - It breathes slowly and stays still under Reduce Motion and Smooth Mode.
- **r3-c Battles icon:** a warrior on a rearing horse, traced from `design_refs/battles/warrior_rearing_sword.jpg` as a thin filled outline (`phase1/brand/battles_warrior_traced.svg`). The tracer is `scripts/trace_line_art.py`.
- **r3-e background:** one live luminous backdrop sits at the app root, with three huge soft light orbs drifting over 23–29 s.
  - Dark: periwinkle, a hint of violet, a hint of teal. Light: lavender, ice and faint peach.
  - Tab screens are see-through. Pushed pages draw a still copy.
  - A see-through tab hides itself when it is not focused; this fixed the bleed-through found in iteration 4.
- **r3-d glass:**
  - Card fill is white at 5.5–10 % on dark and 34–50 % on light.
  - Live frost (backdrop blur) on iOS and web.
  - A bright 1 px gradient rim (top-left → bottom-right), a gloss band near the top, a soft inner shade at the bottom and a wide soft drop shadow.
  - Medallions, story rings and the Phoenix disc are thick glossy bubbles with a refraction ring, a refraction crescent and a specular dot.
- **Tile tint (REQ-88 / REQ-89):** the 2×2 tiles only. Light gets a whisper of baby pink and dark a whisper of blood red, in the fill corner, rim end and medallion edge.
- **Big cards (REQ-90 to REQ-96):**
  - Below the grid: Cut off (glass list), Rank World (the approved dial) and Target marks (glass target rings).
  - A tap opens `/rank?tool=cutoff|world|target`. The Rank tab shows the tool as an eyebrow, plus "Rank" and "Jald aa raha hai".
  - Home scrolls and keeps its position.
  - The cards fade and rise once on scroll. Under Reduce Motion or Smooth Mode they appear without motion.
- **Superseded but kept, per never-delete:**
  - The countdown, Dream college and share cards are built (`src/home/BigCards.tsx`, `countdown.ts`, `share.ts`) but not on Home.
  - `/api/app/home` still serves the countdown data (official JEE Main 2027 S1 date, NEET not announced) and the share link (`APP_SHARE_URL`).

## Numbers
- **Q-4** web JS (gzip): 546 KB.
- **Q-1** Home ready: median 467 ms.
- **Q-3** load long tasks: 2 (script parse ~95 ms and first render ~62 ms).
- **Q-15** scroll long tasks: 0 in each of 3 trials.
- **Q-6** fit issues: 0 at 390 and 340, both themes, at the top and the bottom of Home.
- **Contrast** on glass: 6.0–7.9 : 1 (tester).
- **Q-8** old-app requests and words: 0.

## Deviations
- **Android glass.** The cards use no live blur and no separate pre-blurred copy. Our backdrop is already fully blurred light with nothing sharp in it, so a translucent card over it shows exactly what a pre-blurred copy would. That costs no extra layers or scroll syncing and keeps 60 fps. iOS and web use real backdrop blur, and Smooth Mode drops it first.
- **Rank tab parameter.** Tapping the Rank tab after using a Rank card keeps the last `tool` until another card is tapped. Phase 13 can decide whether the plain tab should clear it.
- **Direct link without an exam.** A direct link such as `/rank?tool=…` with no exam chosen goes to the chooser and then Home. This is unchanged behaviour.

# Revision 4 — Phoenix inversion + motion, Instagram-style story boundary, royal text colours (Dec 2026)

## What changed
- **Phoenix key (REQ-97..100):** colours inverted against its bar. Dark theme: pearl glossy disc with graphite phoenix. Light theme: smoked graphite glossy disc with pearl phoenix. Same traced bird, 68/62pt, refraction ring and gloss kept.
- **Phoenix motion (REQ-101..103):** the trace is split into left wing, right wing and body. The wings flap a few degrees about the shoulder pivots (41,40)/(59,40) on a ~2.5 s loop while the body stays still. A rim-light arc turns once every 10 s. All on the UI thread (Reanimated).
- **Pausing (REQ-104):** motion stops under Reduce Motion and Smooth Mode, when the app is in the background (MotionProvider `appActive`), and when a pushed page (Me, subject, colleges) covers the bar.
- **Story boundary (REQ-105..107):** each of the 4 rings has a ~2.75 px gradient boundary with a thin gap to the glass bubble. Dark: periwinkle → violet → deep crimson. Light: periwinkle → lavender → baby pink → soft peach. It turns once every 12 s, is still under Reduce Motion or Smooth Mode, and stops off Home.
- **Text colours (REQ-108..113):** no pure black or white text anywhere.
  - Dark: primary is luminous royal red **#F8929B**, secondary rose-pearl **#EEC6CB**, tertiary **#E2B0B7**.
  - Light: primary is royal blue **#2341B0**, secondary blue-slate **#3B4C86**, tertiary **#4A5A8E**.
  - The CTA ("Quiz kholo") is a red-text glass pill in dark and a royal-blue pill with pearl text in light.
- **Icons** keep their neutral tones (new `iconMuted` token = the old secondary grey). None clashed, so none were changed.

## Numbers
- **Contrast** (conservative pixel audit across Home top and bottom, Me, Battles, subject and Rank, at 390 and 340, both themes): dark minimum **4.66:1**, light minimum **4.91:1**, 0 failures. Tester iteration 7 found the same (selected segments 5.18–5.74, ring numerals ≥4.65 even on the brightest highlight).
- **Q-16** idle on Home for 10 s: 0 long tasks. **Q-15** scroll: 0 long tasks in 3 trials.
- **Phoenix frames** 0.7 s apart differ visibly (mean pixel diff 7.1 dark, 6.4 light). With reduced motion they are identical.
- **Fit:** 0 issues. Pure black/white text: 0. Old-app guard: 0 hits.

## Deviations
- **Dark red shade.** The suggested #E5484D–#F06070 range measured only ~3.3:1 on the brightest lucid dark glass. To keep 4.5:1 I used a slightly lighter luminous royal red, #F8929B, and toned the dark glass down a touch: glass fill 7%/4% (still inside the 6–10% lucid range), orbs at 0.22, selected-segment lens at 9%/4%, and a softer highlight on the story bubbles.
- The unused periwinkle `accent` text tone stays in the theme, but nothing on screen uses it.

## Screenshots (`shots/r4/`)
bar_dark/light, home_{dark,light}_{390,340}_top, stories_dark/light, phoenix_{dark,light}_frame_a + frame_b_plus0.7s, phoenix_dark/light.gif, text_me_dark/light, check_report.json.

## Revision 4 — CTO refinement: true royal red with the WCAG large/small split
- **REQ-109 interpretation:** contrast follows WCAG 2.x. **Large text** (≥ 24 px, or ≥ 18.66 px bold) needs ≥ 3:1. **Small text** needs ≥ 4.5:1.
- **Large primary text (dark):** rich royal red **#F2445C** with a faint dark halo (text shadow rgba(14,3,6,0.75), radius 12). It covers:
  - the wordmark, greeting, page titles and Me's "Guest"
  - the card titles (24 px semibold, or 22 px bold when compact)
  - "Explore" and the tile titles, which are now 19 px Geist Bold (new local `Geist-700.ttf`, same OFL licence) so they count as large
- **Small primary text (dark):** **#FF889D**, the reddest shade that still reaches 4.5:1. Used for the active tab label, story numerals, the selected segment and CTA text.
- **Secondary text:** rose-pearl, unchanged. Light theme is unchanged (#2341B0).
- **Audit** (conservative pixel sampling, 390 and 340, both themes):
  - Dark large text: minimum **3.07:1** ("Cut off" over the brightest bottom glass). Dark small text: minimum **4.83:1**.
  - Light: large minimum 6.55:1, small minimum 4.91:1.
  - 0 failures, 0 fit issues, 0 long tasks. The guard found 0 hits.
- **Deviation:** #D92D45–#E0384F measured only 2.4–2.7:1 on the brightest dark glass, even with the halo. #F2445C is the richest red that passes 3:1 there.
- Refreshed in `shots/r4/`: home_dark_390_top, home_dark_340_top, text_me_dark, bar_dark (the whole set was re-shot).
