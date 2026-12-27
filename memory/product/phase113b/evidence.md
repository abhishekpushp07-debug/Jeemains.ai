# Phase 113b · Light & Lightning: evidence (26 Dec)

Every heavy job ran with `nice -n 19 ionice -c3`, with at most one headless browser at a time.
"Before" (web) = the P113 export `web_c`; "after" = `web_f`. Both are production web exports.

| Pocket | Result |
|---|---|
| 1 Job hygiene | 60 public API requests (6 routes), 1 per second, during a headless pixel-harness run: **p50 146 ms, p95 183 ms, max 215 ms, 0 over 2 s**, all 200 (`probe.json`). |
| 2 Compression + ETags | Gzip was already on for every JSON response ≥ 1 KB. Added `core/etag_mw.py` (pure ASGI, inside gzip): strong ETag (SHA-1 of the JSON) + `Cache-Control: no-cache` on rank meta, NEET meta, state meta/data, x-meta and the Match catalog. A repeat load with If-None-Match is **304 with 0 body bytes** on rank/meta, neet/meta, neet/state/meta, neet/state?state=MH, match catalog, colleges index and syllabus (the last two already had ETags). |
| 3 Icon font | Not replaced by SVG: SVG outlines drew 1 px off and anti-aliased differently (126–487 px differed on Rapid Fire / Rank). Instead the **font is subset to the 237 icons used** (every icon-name literal in src/ and app/; a test guards it), keeping the original hmtx/bounds (the font sets head.flags bit 1). Size 1.28 MB → **35 KB TTF (phones, embedded by expo-font) / 16 KB woff2 (web)**. Under FreeType, 0 of 201 checked glyphs differ. The old plugin that embedded the full font is removed. `mdi_subset.py` regenerates it. |
| 4 Fonts | Geist was not subset: Geist-700 carries Latin Ext (ĵ, Ā, Ḡ are in our content), sub/superscripts and Greek, so dropping glyphs would change text. Instead the web uses **woff2** of the same files (lossless): Geist ×4, Figtree ×5, Roboto Mono ×2, **409 KB → 173 KB**. Phones keep TTF. Preload and the service worker now use `/fonts/v2/*.woff2`; the v1 TTFs are moved to `frontend/archive/public-fonts-v1/`. |
| 5 Images / sfx | No change: there is no webp/AAC encoder in the pod (no ffmpeg, no cwebp), and re-encoding lossy files changes pixels and audio. Unreferenced files: only 2 licence texts, which are not bundled. |
| 6 Dependencies | **Nothing removed.** `expo-notifications` is used: dynamically imported by the night revision reminder (`src/reminder/night.ts`, toggled on Me). The other 8 deps with no direct import are runtime/peer deps (metro-runtime, expo-asset, expo-system-ui, react-dom, react-native-web, screens, worklets) or html2canvas-pro (used by react-native-view-shot on the web). |
| 7 Android shrinking | `expo-build-properties` 58.0.12: `enableMinifyInReleaseBuilds`, `enableShrinkResourcesInReleaseBuilds`, keep rules for Reanimated, Worklets, Hermes, JNI, TurboModules, Expo modules and react-native-svg. Prebuild check (in a /tmp copy): gradle.properties has both flags, they are applied only in the `release` buildType, `hermesEnabled=true`, and the subset icon font is embedded. Per-ABI delivery comes from the AAB (no buildArchs restriction, so dev builds still run on emulators). |
| Pixel compare | 6 screens (Home, Rapid Fire, Match, Me, Colleges, Rank) × light/dark at 412×915: **0 px differ** (`p113b_pixels.mjs`). The final build differs only in Rapid Fire's live daily countdown clock. |
| Speed Score | Same hour, median of 3: before (HEAD build) **75**, after **75**; S1 cold 3,567 → 3,423 ms. |
| Rules | Goldens 86/86. |

## Size table
| | Before | After | Target |
|---|---|---|---|
| Web initial JS (entry + common + runtime), raw / gz / br | 3,350 / 854 / **671 KB** | 3,350 / 854 / **671 KB** | ≤ 560 KB br (Plan 450): **NOT MET** |
| Web bundled assets | 3.26 MB | **1.81 MB** | ≤ 2.0 MB (Plan 1.2): Must met |
| Web /fonts (preloaded) | 235 KB | 89 KB | |
| Web export total | 8.44 MB | 6.67 MB | |
| Android JS (`expo export --platform android --no-bytecode`), raw / gz | 4.89 / 1.24 MB | 4.74 / 1.20 MB | |
| Android bundled assets | 3.50 MB | 2.28 MB | |
| Android est. arm64 download | n/a | about 2.5 MB smaller from fonts (bundled + embedded copies), plus R8/resource shrinking | smaller than today: yes (estimate) |

- The Android Hermes bytecode size can't be measured here: `hermesc` is an x86-64 binary and the pod is aarch64. The table uses the JS bundle instead. The exact APK/AAB size needs a release build after Publish.
- Initial JS: 433 KB br is the `__common` chunk. Reanimated alone is 641 KB raw and gesture-handler 267 KB, plus app code that Metro puts in common because 2+ routes share it. Getting to 560 KB br needs those routes restructured; that is not done here.

## Independent test
Iteration 97: backend 16/16. It found 2 HIGH bugs (Bihar seat-type default; the guide's buttons sat under the Play dock) and 6 icons missing from the subset font. It also fixed `/api/rf/daily` 500 (`features/daily/daily.py` unpacked 2 of 3 pool fields after a P110 change). Iteration 98 confirmed the guide and icon fixes and found a stale-response race when switching states back. Iteration 99: fixed (the seat type is kept per state, and late answers are dropped).
