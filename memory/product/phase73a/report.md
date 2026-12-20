# Phase 73a report: app icon, splash and first-open moment

## Built
- **Icon set** (all generated from the approved master by `tools/gen_icons.py`: Lanczos resizes, then libimagequant quantisation and zlib optimisation; the script reproduces the files byte for byte)
  - `assets/images/icon.png`: 1024, opaque palette PNG with no alpha. Used as `icon` and `ios.icon`.
  - `assets/images/adaptive-icon.png`: 512 foreground.
    - The orb is cut from the full-bleed art with a circular alpha mask and a 3 px feathered edge, plus a soft ruby under-glow.
    - The orb is 57 % of the canvas, inside the 66 dp (61 %) safe zone. The halo is at most 6/255 alpha at the 72 dp viewport edge.
  - `assets/images/adaptive-bg.png`: a drawn navy-indigo aurora (violet and cyan ribbons).
  - `assets/images/adaptive-mono.png`: white orb outline, liquid and W silhouette.
  - `assets/images/favicon.png` (48): Expo builds `favicon.ico` from it.
  - `public/favicon-32.png`, `public/icon-192.png` (also the apple-touch icon), `public/icon-512.png`.
    - The 512 serves both "any" and "maskable": the master's orb is 70 % wide, inside the 80 % maskable circle.
  - `public/manifest.json`.
  - The old `splash-icon.png` (944 KB) was removed.
- **app.json**
  - `ios.icon` is set.
  - `android.adaptiveIcon`: foreground, backgroundImage, monochromeImage and backgroundColor `#0B1036`.
  - `web`: name, shortName, themeColor and backgroundColor.
  - expo-splash-screen: image `adaptive-icon.png`, imageWidth 288 (orb 164 dp), background `#0B1036` in both light and dark.
- **Web cold open** (`public/index.html`)
  - The body is navy `#0B1036`, plus an HTML `#boot-splash` (the orb, 260 px) that paints before any script runs.
  - The manifest, favicon and apple-touch links are added here.
- **Hand-off** (`src/boot/BootSplash.tsx`, mounted last in `app/_layout.tsx` ThemedRoot)
  - It is a copy of the splash. It removes the HTML splash once it has painted.
  - On the web, it waits until the first screen is really in the page: `home-screen` + `tab-quiz-orb`, or `chooser-screen`, at most 3 s. Lazy routes in production made this necessary.
  - Then the settle plays, 40 + 540 ms (≤ 600 ms):
    - The orb glides to the Quiz portal centre and scales to the portal size, then melts into it over the last 170 ms.
    - The veil fades over 420 ms.
  - On the chooser or a deep link, the orb swells to 1.12× and fades instead.
  - Reduce Motion gives a plain 300 ms fade. `ReduceMotion.Never` is needed, otherwise Reanimated skips the fade and cuts.
  - Phones animate on the UI thread (Reanimated). The web uses CSS transitions (the compositor), so Home's first JS work cannot stall it.
  - It takes no touches (`pointerEvents="none"`, aria-hidden). It plays once per launch.
- No new libraries.

## Weight (REQ-7305: ≤ 400 KB)
New assets total **398,011 bytes (388.7 KiB)**. That includes `index.html` (1.9 KB) and `manifest.json` (0.5 KB).
- icon 223.2 KB
- adaptive foreground 35.2 KB
- adaptive background 16.4 KB
- mono 6.7 KB
- favicon 48: 2.9 KB
- favicon 32: 2.1 KB
- PWA 192: 16.2 KB
- PWA 512: 59.9 KB
- web splash orb: 31.0 KB

The four replaced files had been 2,036,004 bytes, so the repo shrinks by about 1.6 MB.

The JS bundle grows by about 4.6 KB (4,222,766 → 4,227,334 B on the web export). The web build ships about 112 KB of the new assets; the native build ships `adaptive-icon.png` once (as splash and hand-off orb).

## Cold start (Q-7301): production web export served locally, 390×844, three runs each
Time to interactive Home (the `home-screen` mounts and a tap on Rank immediately navigates):

| | Run 1 | Run 2 | Run 3 | Mean |
|---|---|---|---|---|
| Before | 867 | 848 | 868 | ≈ 856 ms (6 runs) |
| After | 868 | 854 | 859 | ≈ 861 ms (12 runs) |

The difference is **+5 ms, which is noise** (the limit is +100). The first paint is now the navy splash at about 150–300 ms, instead of a white page until about 850 ms.

Home is fully uncovered at Home mount + about 640 ms. A tap made while the splash is still up goes through: the smoke test tapped Rank mid hand-off and it navigated.

## Verification
- Contact sheet: `shots/icon_contact_sheet.jpg`.
  - The icon at 48/96/192/512 on light and dark launchers.
  - Favicons 32/48.
  - The adaptive icon under circle, squircle and rounded-square masks (light and dark).
  - A safe-zone proof (72 dp viewport and 66 dp circle).
  - The themed mono icon.
- Cold open, 3 frames (splash, then hand-off at +~120 and +~330 ms, then Home):
  - `shots/coldopen_dark_3frames.jpg`
  - `shots/coldopen_light_3frames.jpg`
  - `shots/coldopen_reduce_3frames.jpg` (plain fade)
  - `shots/coldopen_chooser_3frames.jpg`
  - The page body was navy (rgb 11,16,54) from its first paint.
- After open: `shots/after_open_home_rank_rf_witcards.jpg` (Home, Rank, Rapid Fire arena, Wit Cards subject, Important deck; `tools/smoke.mjs` all ok, 0 page errors).
- Browser checks, run with `tools/runcheck.mjs` / `runall.sh`.
  - **Pass:**
    - Rank: rank-shell-details-world, rank-home-link-chart-share, rank-neet-soon
    - Stories: p62j-rh-tapthrough-5runs, regression-home-stories-rings
    - Important: p62-important-red-deck-stars, p61-important-route-deck
    - Home and tab bar: home-cold-load-speed, corrupt-exam-shows-chooser, p63-tabbar-droplet-lens, p63d-liquid-orbs-animate-pause
    - Wit Cards: subject-pages-tabs-counts
    - Fallbacks: p63-a11y-fallbacks, fit-contrast-reduced-motion
  - **Fail identically with the hand-off switched off** (A/B: BootSplash and index.html removed), so these are older failures, not 73a:
    - Rapid Fire: rf-jee-picker, rf-start-sprint-lom, rf-answer-outcomes, rf-finish-after-12
    - chooser-and-home-per-exam (an old toast text)
    - themes-system-and-look
    - favourites-star-unstar, deck-ends-and-row-star (`cards-deck` not found)
    - p54-cutoff-chips-rank (its API request goes to the Expo host)
    - phoenix-disc-animates (`phoenix-key` was retired)
- tsc 0 errors; eslint clean on BootSplash and `_layout`.

## Not verifiable here
- A native device run. On Android 12+ the system splash may size the icon slightly differently from the 288 dp overlay. The orb is inside the 192 dp icon circle either way, but there may be a small size step at hide.
- The owner's "wow" check on his phone.

## Environment incident (during this pocket)
- The container restarted at about 23:55. The post-restore `yarn install` failed with ENOSPC because the /app volume was full: df showed 9.8 G used while du shows only 3.4 G. The space is not held by any process visible here. The preview was down (502).
- Fix applied:
  - Deleted the regenerable `frontend/.metro-cache` (290 MB).
  - Re-ran `yarn install --frozen-lockfile --prefer-offline`. It succeeded with no package changes.
  - Created `/tmp/.frontend_deps_ready` and restarted frontend and mobile.
- **/app is still at 97 % (about 300 MB free) and the metro cache grows back.** The hidden ~6 GB needs a platform look.

## Fix after iteration 107 (the splash cleared about 765 ms after Home; the target is ≤ 600 ms)
- **What changed:**
  - The settle now starts on Home's first render, with no delay and no extra readiness frames.
  - Web: a MutationObserver sees Home and the Quiz portal in the same task as their first render. It then sets the CSS transitions directly on the veil and orb DOM nodes, without a React re-render.
  - New timings:

    | | Duration |
    |---|---|
    | Settle | 460 ms |
    | Veil fade | 360 ms |
    | Orb fades into the portal | last 150 ms of the settle |
    | Reduce Motion plain fade | 260 ms |
    | Unmount | 20 ms after the end |

  - Phones use the same timings on the UI thread. Touches are still never blocked.
- **Time from Home's first render to the splash layer leaving the DOM** (dev preview, 390×844, 5 cold opens each):

  | Case | Runs (ms) | Max | Mean |
  |---|---|---|---|
  | Dark | 477, 478, 480, 477, 477 | 480 | 478 |
  | Reduce Motion (light) | 277, 277, 277, 278, 278 | 278 | 277 |
  | Dark, with a Rank tap during the hand-off | 614, 604, 588, 592, 545 | 614 | 589 |
  | Light, with a Rank tap during the hand-off | 586, 540, 555, 545, 542 | 586 | 554 |
  | Reduce Motion, with a Rank tap during the hand-off | 527, 489, 497, 514, 520 | 527 | 509 |

  - In the tap cases, the tap navigated in about 320 ms every time. The fade itself still finishes on schedule; only the removal of the layer waits for the page to finish the navigation the tap started.
- **Sampled animation:**
  - Veil opacity: 1.00 → 0.43 at 181 ms → 0 by 356 ms.
  - Orb: glides down to the portal (+347 px, scale 0.37), then fades out over 356–440 ms. It leaves the DOM at about 440 ms.
- tsc 0 errors; eslint clean.
