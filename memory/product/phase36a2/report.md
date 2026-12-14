# Phase 36a2 — owner correction: pearl droplet Stories, Instagram band, orange Target, flat diamond turn

## What changed (looks only)
1. **Home Story face** (subject rings and "+ Dream College"): the deep dark face is gone. It is now a glossy pearl
   water droplet (`Droplet` + `Specular` in `src/objects/StoryRing.tsx`, tokens `storyRing.pearl / tint / iconLight`):
   - a translucent pearl-white body with a soft top-left specular highlight;
   - a gentle lower reflection, the droplet's soft inner edge, and a faint subject tint pooled low.
   - **Navy:** the same droplet as lucent glass with a pearl sheen, laid on the page surface. It is never a dark disc,
     and the band never shows through it.
   - **Icons:** deeper subject tones on the light pearl, and the bright ones on navy. Class numbers use the theme text
     (deep ink in light, white in navy).
   - The shine sweep is kept; it reads well on the pearl.
2. **Band:** an Instagram-like gold-yellow `#FDCB52` → orange `#FA7E1E` → magenta `#D62976` → purple `#962FBF`.
   - It keeps turning round the circle (4 s).
   - Seen rings have a calm grey band, standing still, on the same pearl face.
   - The other ring places (chapter rails, streak pill, Colleges Dream) wear the same new band, and their insides are
     unchanged.
3. **Target marks card:** glossy tangerine-orange glass (`rankSkin.orange`) with a luminous rim, a top-left gloss and
   deep-ink words (`orangeInk`).
   - It is the same clear orange in light and navy, like Rank World keeps its red.
   - Cut off and Rank World are unchanged.
4. **Diamond** (REQ-859–860): one flat, steady clockwise turn every 12 s at linear speed. The 3D tilt/rock is removed.
   - The art, rim, flame, glint and gold "QUIZ" are unchanged.
   - Native: a UI-thread `withRepeat(withTiming(from → from+1, 12 s, linear))` rotate that resumes from where it
     stopped (no jump after a pause).
   - Web: CSS `rotate` keyframes, 12 s linear.
5. Nothing else changed: ring sizes, spacing, labels, the disc and the rest of Home.

## Proof
- **Before/after at 390:**
  - `shots/rings_light.jpg`, `shots/rings_navy.jpg` (the Home Stories row);
  - `shots/rank_light.jpg`, `shots/rank_navy.jpg` (the Rank cards).
- **Band moving:** `shots/band_light.gif`, `shots/band_navy.gif`.
- **Diamond, ~12.4 s:** `shots/diamond_12s_light.gif`, `shots/diamond_12s_navy.gif`.
  - Measured web angle (deg) every 0.4 s, light:
    231, 243, 255, 267, 279, 291, 303, 315, 327, 339, 351, 3, 15, 27, 39, 51, 63, 75, 87, 99, 111, 123, 135, 147, 159,
    171, 183, 195, 207, 219, 231 (12.0 s), 243.
  - That is +12° every 0.4 s: exactly 30°/s, one clockwise turn in 12.0 s, with no back-and-forth. Navy is identical,
    offset by 1°.
- **Motion states:**
  - Running: 7 bands, 7 shines and 5 disc layers are `running`.
  - Tab hidden: bands off, disc `paused`.
  - Reduce Motion: bands still, 0 shines, 0 disc animations.
- **Contrast:** 0 failures out of 368 Home texts (JEE/NEET, light/navy, 340/390, top and scrolled).
  - Ring numbers are on the pearl.
  - Icons, worked out from their colours: light deep tones ≈ 5–6:1 on the pearl; navy bright tones ≈ 3.4–4.2:1 on the
    lucent face.
- **340:** no text cut.
- **Home frames** (prod builds, CPU 4×, 4 runs each): 36b base p95 17 ms with 0 frames > 50 ms; 36a2 p95 17 ms with 0 > 50 ms.
- **Native code paths:** the Android JS bundle builds. The diamond, rings and shine use Reanimated shared values on
  native.
- **Size:** JS +1.3 KB over the parked 36c build.
- Nothing committed.
- Backend (untouched): full suite 360/361. `test_phase19::test_midnight` failed once on a `rf_daily` lookup; it then
  passed alone (1/1) and with its file (4/4). Preview restarted; `/api/openapi.json` 200.

### Correction (root review)
The first `rings_navy.jpg` / `rank_navy.jpg` came from my first 36a2 build. That build had a see-through navy face
that showed the band through it, and a navy-tinted orange that read as copper. I had fixed both but not re-exported
the shots. All four before/after sheets are now retaken from the current build:
- **Navy faces:** clear, cool lucent glass with a pearl sheen, a white highlight and a faint subject tint, on a solid
  base. The colour sits only in the band. See `shots/rings_navy_3moments.jpg`: the same face at t = 0, 1.7 and 3.4 s
  (motion on); only the band moves.
- **Navy Target:** the same clear glossy tangerine as light, with deep-ink words.
