# Phase 75 report: the owner's ruby logo (splash, Home header, sign-in)

## What was built
- **Assets.** All made from `ref/owner_logo_witcards.webp` with code: no AI, no redrawing, $0. The scripts are in `tools/` and run in order 1 → 2 → 3 → 3b → 4.
  - **Ruby word and swoosh cut-out.**
    - A trimap: ruby core (G < 0.52·R, or dark), closed.
    - The swoosh is found as the long low-saturation metal band under the letters. Its bright silver interior is marked as certain foreground.
    - Small specular holes are filled.
    - Closed-form alpha matting (pymatting, installed in /tmp only, not an app library) with a 5 px unknown band, plus ML foreground estimation. This removes the glow's colour from edge pixels, so there is no orange or white fringe and no glow box.
    - Resizes use premultiplied Lanczos, then libimagequant PNG.
  - **Caption "— WITCARDS —".** A difference matte against the local glow, lifted out of the art at its exact place.
  - **Glow plate.** The art with the word and the caption filled in from the surrounding glow. It covers any screen.
  - **Flat splash colour.** `#FBC28D`, the median of the art's outer ring.
- **Native splash** (`app.json`, expo-splash-screen):
  - The ruby word (`brand/wordmark@3x.png`) on `#FBC28D`, the same in light and dark.
  - iOS `imageWidth` 303. Android `imageWidth` 180, so the word fits inside Android 12+'s 192 dp icon circle.
- **BootSplash** (`src/boot/BootSplash.tsx`) and the web `#boot-splash` (`public/index.html`) use an identical layout, all derived from the art's geometry:
  - flat gold;
  - the glow plate covering the screen;
  - the caption at its place;
  - the word 303 dp wide, centred.
- **Native start.** Phones bloom from the native splash (flat colour + word) into the full glow art in 240 ms. On Android the word also grows from 180 to 303. There is no jump: the first frame matches the native splash.
- **Web start.** The HTML paints the gold-glow logo before any script. The JS layer swaps in once its three pictures are decoded.
- **Hand-off.**
  - **Home:** the ruby word glides and shrinks onto the header wordmark's measured rectangle in 460 ms (web: the DOM rectangle; phones: `measureInWindow`, through `src/boot/handoff.ts`). The gold glow dissolves in 380 ms. The header word stays hidden until the flying word lands, then the two swap on the same frame, so there's no double logo.
  - **Chooser or deep link:** a 400 ms fade.
  - **Reduce Motion:** a 300 ms plain fade (`ReduceMotion.Never`).
  - **Threads:** phones run it on the UI thread (Reanimated); the web uses CSS transitions.
  - **Readiness:** the "wait until the first screen is in the page" logic is kept. The landmark for Home is now `home-screen` + `home-logo`. Touches are never blocked.
- **Home header** (`src/home/HomeHeader.tsx`).
  - The ruby word (36 pt tall; 32 pt on compact screens) replaces the orb and Geist "Wit Cards".
  - The row height is still 52, and the profile button, greeting and Quiz orb are at the same pixel positions as before (measured at 340, 390 and 430 wide).
  - The testID `home-logo` is kept, with the accessibility header label "Wit Cards".
- **Sign-in screens.**
  - Chooser: the testIDs `chooser-logo` (wrapper) and `chooser-wordmark` (image) are kept. The word is 94 pt tall (78 on compact screens).
  - `entry`, `forgot-pin` and `recovery-code`: AuthShell gets an opt-in `brand` prop, which shows the word (66 pt; 56 compact) above the title. New testID `<screen>-wordmark`. The other AuthShell screens are unchanged.
  - No edge shadow was needed on light pearl: the ruby-on-pearl contrast is strong.
- **Unchanged:** the orb LogoMark on Me and the Rank big cards (`src/brand/Logo.tsx` is untouched), the app name "Wit Cards" (app.json, manifest, `<title>`), the Quiz portal, Stories, the Important deck, Rapid Fire, Rank and Colleges.
- **No new runtime libraries.** expo-image was already in the app.
- **/app/mobile** is a symlink to frontend, so there was nothing to sync.

## Asset sizes (bytes)
| File | Bytes | Used by |
|---|---|---|
| `assets/images/brand/wordmark-header.png` / `@2x` / `@3x` | 3,575 / 9,415 / 17,880 | phones: Home header |
| `assets/images/brand/wordmark.png` / `@2x` / `@3x` | 15,875 / 52,011 / 105,831 | phones: splash, chooser, sign-in |
| `assets/images/brand/splash-glow.webp` | 38,614 | phones |
| `assets/images/brand/splash-caption.png` / `@2x` / `@3x` | ~1.7 K / 3.5 K / 5.1 K | phones |
| `public/brand/wordmark.png` (2x), `wordmark-header.png` (3x), `splash-glow.webp`, `splash-caption.png` (3x) | 113,628 total | web only |

- **Native bundle:** +253.8 KB.
- **Web build:** +113.6 KB. That is net +81.9 KB after removing the superseded `public/splash-orb.png` (31.7 KB).
- **All new files together:** 367.5 KB. This meets the Q-7504 Must (≤ 450). Each build on its own is ≤ 300.
- **JS bundle:** +8.3 KB (4,298,777 → 4,307,095 B).

## Measurements
- **Cold start** (Q-7503). Production web export served locally, 390×844, 5 cold loads each, the same method as 73a: ms to the `home-screen` mount, plus a Rank tap that navigates.

  | | Runs (ms) | Median |
  |---|---|---|
  | Before (the same tree without the phase 75 files) | 906, 884, 875, 895, 879 | **884** |
  | After | 919, 884, 873, 875, 917 | **884** |

  Difference: **+0 ms**.
- **Hand-off** (Home's first render → the splash layer gone), dev preview, 390×844:

  | Case | Runs (ms) |
  |---|---|
  | Dark, 5 runs | 478, 478, 478, 478, 478 |
  | Light | 477 |
  | Reduce Motion | 312, 314, 313 |
  | Chooser (fade) | 418 |
  | Production export, with a Rank tap during the hand-off | 500, 496, 511, 489, 496 |

  All are ≤ 600, inside the Q-7505 Plan of ≤ 540. On the web the motion runs on the compositor.
- **No white or navy flash.** The page body is rgb(251,194,141) from the first paint. In the first ~100–300 ms on the web, before the pictures decode, only the flat gold shows, which is the native splash's colour too.
- **Icons byte-identical** (sha256 the same before and after):
  - icon `40f41642…a5fd`
  - adaptive-icon `abca4b6c…c7e4`
  - adaptive-bg `e60eefdf…5ccb`
  - adaptive-mono `f38d8ca0…7c627c`
  - favicon `99b40a8b…a7528`
  - favicon-32 `be958c85…e677`
  - icon-192 `767e9a9e…4dd3`
  - icon-512 `a35041cd…a476`
- **Checks.**

  | Check | Result |
  |---|---|
  | p62j-rh-tapthrough-5runs | PASS |
  | p62-important-red-deck-stars | PASS |
  | p61-important-route-deck | PASS |
  | p63d-liquid-orbs-animate-pause (Quiz portal liquid) | PASS |
  | p63-tabbar-droplet-lens | PASS |
  | regression-home-stories-rings | PASS |
  | subject-pages-tabs-counts | PASS |
  | corrupt-exam-shows-chooser | PASS |
  | p36c-chooser-tints-switch | PASS |
  | p63-a11y-fallbacks | PASS |
  | fit-contrast-reduced-motion | PASS |
  | rank-shell-details-world | PASS |
  | rank-home-link-chart-share | PASS |
  | rank-neet-soon | PASS |
  | home-cold-load-speed | PASS |

  - The last five failed when run 4 at a time alongside two web exports. Re-run one at a time, all passed.
  - Not run: checks that create real accounts.
  - tsc 0 errors; eslint clean.

## Screenshots (`shots/`)
- `coldopen_splash_handoff_dark.jpg`, `coldopen_splash_handoff_light.jpg`: splash, mid hand-off (+184 ms), +367 ms, settled.
- `fades_chooser_deeplink_reducemotion.jpg`: the chooser fade, a deep link to /cards/important, and Reduce Motion.
- `home_header_dark_light_340_390_430.jpg`.
- `header_wordmark_300pct_dark_light.png`: the 3x device pixels shown 1:1, so 300%.
- `signin_4_screens_dark.jpg`, `signin_4_screens_light.jpg`: chooser, phone + PIN, forgot PIN, recovery code. The recovery screen was opened with a mocked sign-in reply in the browser; nothing reached the backend.
- `side_by_side_owner_vs_app_200pct.jpg`: the owner's art crop vs the in-app wordmark (dark and light) at the same size, 200%.

## Not verifiable here
- A native device run: the iOS/Android splash images and the Android 180 dp → 303 dp bloom.
- The owner's look.

## Files changed
- **Modified:** `app.json` (splash plugin only), `public/index.html`, `src/boot/BootSplash.tsx`, `src/home/HomeHeader.tsx`, `app/choose.tsx`, `src/account/ui.tsx` (AuthShell `brand` prop), `app/entry.tsx`, `app/forgot-pin.tsx`, `app/recovery-code.tsx`.
- **New:** `src/boot/handoff.ts`, `src/brand/RubyWordmark.tsx`, `assets/images/brand/*` (12 files), `public/brand/*` (4 files).
- **Removed:** `public/splash-orb.png` (the 73a web splash orb, superseded).
- **Untouched:** the backend, supervisor, content lanes and `/api/openapi.json` (still 200).

## Polish 75p: wordmark matte (follow-up to iteration_111's improvement item)
- **Problem:** on dark navy at 300%, thin gold glints sat between the bottoms of c-a-r-d and the swoosh, and a faint orange rim showed on letter edges.
- **Fix (asset pipeline only):** new `tools/2b_polish_matte.py`, run after `2_matte.py`. It:
  - estimates the local glow colour B from the art's own background pixels;
  - lowers alpha, in the letters-to-swoosh band only, on gold/pale glow pixels that connect to the true background. It uses the projection onto (F_ref − B) and only ever lowers alpha.
  - un-premultiplies every semi-transparent edge against B, F = (I − (1−a)B)/a, then clamps the remaining gold spill on ruby edges.
- **Protected and unchanged:**
  - the ruby and 2 px around it (the bezel);
  - anything enclosed by the ruby (facet highlights);
  - the swoosh body between its smoothed top and bottom edges, including its silver highlight and its own edge colours;
  - the bronze/dark metal;
  - every opaque pixel's colour.
  - The script reports 0 protected pixels changed and 0 opaque pixels recoloured. 5,005 alpha changes, all inside the band.
- **Export:** new `tools/3c_polish_export.py`, the same box as before (master 1264×422, aspect 1264/424). Run on the first matte, it reproduces the 6 shipped files byte-identically.
- **Regenerated:** `wordmark-header{,@2x,@3x}.png`, `wordmark{,@2x,@3x}.png` (sign-in, chooser, splash word; `wordmark@3x.png` is also the native splash image), `public/brand/wordmark.png`, `public/brand/wordmark-header.png`.
- **Not touched:** the plate, the caption, the icons, all code and `app.json`.
- **Sizes:** the brand assets total 365,654 B, down from 367,452 B, under the 450 KB limit. Pixel dimensions are unchanged.
- **Header in the app:** 95.4×32 @18,16 at 340 wide; 107.3×36 @20,14 at 390/430, in both dark and light. Unchanged.
- **Proof** (`shots/polish/`):
  - `header_300pct_{dark,light}_before_after.png` and `header_300pct_{dark,light}_after.png`, made the tester's way: the 3x header file at 300% on the app's sampled glass, navy rgb(21,31,67) and pearl rgb(241,239,249);
  - `band_before_after_600pct.png`;
  - `inapp_home_logo_390_{dark,light}_dpr3.png`, the real app at DPR 3.
- **Left as is:** a few single-pixel gold specks inside enclosed letter joins (inside the a/d bowls). These are outside the band and are the art's own glow seen through the letters.
