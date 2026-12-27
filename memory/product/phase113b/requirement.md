# Phase 113b: Light & Lightning (smaller app, faster server)

Version: phase-113b (27 Dec 2026). Owner: "Server kyu slow ho gya. I want my app to be lightening fast and very small in size. Use your brilliance." It runs right after P113, before P114.

## Facts (root's check, 26 Dec 22:48 UTC)
- **The server itself is fast.**
  - Locally the backend answers in 2–3 ms (`/api/health`, story rings, colleges index).
  - Through the public preview link it takes 110–200 ms (network + ingress).
  - **One colleges request stalled for 37 s** while the builder's headless Chromium speed harness was using ~96 % of a core in the same pod. Three repeats took 0.12–0.17 s.
  - The "host slower today" lab scores were the same effect: the lab measurer, the tests, PDF parsing and AI batches all share the preview pod with the app.
  - Production runs on separate infrastructure with none of this.
- **Size today:**
  - Web: `__common` 2.27 MB + `entry` 1.14 MB raw (≈ 795 KB gz / 628 KB br), plus a lazy `html2canvas-pro` (228 KB) and `rank` (321 KB).
  - `assets/` is 2.8 MB: arena 680 K, images 700 K, sfx 468 K, fonts 440 K (4 Geist TTF weights), avatars 344 K, emblems 124 K.
  - The Material Design Icons font is **1.3 MB** and is used from 3 files.
- **Dependency facts:**
  - `expo-notifications` is a dependency with **0 imports**. It adds native code and the notification permission.
  - `expo-blur` is used in 1 file; Android no longer uses blur.
- **Android:** there is no `expo-build-properties`, so R8 minify and shrinkResources are not set.

## Functional requirements
- REQ-11351 [always] The system shall run every heavy builder job (headless browsers, PDF parsing, AI batches, full suites) at low CPU priority (`nice -n 19`, `ionice -c3`), with at most 1 headless browser at a time, so the preview stays responsive (p95 public API ≤ 300 ms while jobs run).
- REQ-11352 [always] The system shall serve all JSON over gzip/brotli. Large static indexes (colleges index, catalog, syllabus, rank meta, state data) get strong ETags and `Cache-Control` (revalidate), so a repeat load is a 304 with 0 body bytes.
- REQ-11353 [always] The system shall replace the 1.3 MB icon font with SVG components for only the icons actually used, pixel-identical at the used sizes; the font stays installed but unimported (interpreted).
- REQ-11354 [always] The system shall subset the Geist fonts to the glyphs used (Latin + digits + symbols + Devanagari only if used), as woff2 on the web, with identical rendering.
- REQ-11355 [always] The system shall recompress the bundled images and sounds (lossless or visually lossless webp; sfx as small mono ogg/m4a). Every bundled file that is never referenced is listed and dropped from the bundle (kept in git history only if referenced nowhere; otherwise moved out of `assets/` to an archive folder outside the bundle).
- REQ-11356 [always] The system shall remove unused dependencies from package.json, starting with `expo-notifications` (0 imports; re-added later in P135 if reminders ship), and verify nothing imports them. Each removal is its own pocket with a clean build.
- REQ-11357 [always] The system shall enable Android release shrinking through `expo-build-properties`: R8/ProGuard minify + shrinkResources, Hermes on, the AAB with per-ABI delivery, and no x86 in release if the platform allows. Release-safety keep-rules apply for Reanimated, Worklets, Hermes and Expo modules.
- REQ-11358 [always] The system shall report the size before/after: web common + entry (raw, gz, br), the Android JS bundle (Hermes bytecode via `expo export --platform android`), the total bundled assets, and the estimated Android download size.
- REQ-11359 [always] The system shall leave the look (pixel compare 0, Reduce Motion), the behaviour, the data and the goldens (86/86) unchanged, and the Speed Score shall not drop.

## Quality requirements
```
Q-11351  Tag: Size.Web
         Scale: KB br of the initial web JS (common + entry)
         Meter: production export
         Must: ≤ 560 KB br (−10 %)
         Plan: ≤ 450 KB br
Q-11352  Tag: Size.Assets
         Scale: MB of bundled assets (fonts + images + sfx + icons)
         Meter: du on the export
         Must: ≤ 2.0 MB (from ~4.1 MB incl. the icon font)
         Plan: ≤ 1.2 MB
Q-11353  Tag: Size.Android
         Scale: MB estimated Android download (arm64)
         Meter: the export + native estimate; the real number from the owner's Publish
         Must: smaller than the current build
         Plan: ≤ 20 MB
Q-11354  Tag: Server.Responsive
         Scale: ms p95 public API while builder jobs run
         Meter: a 60-request probe across the main routes during a harness run
         Must: ≤ 300 ms, 0 requests > 2 s
         Plan: ≤ 200 ms
Q-11355  Tag: Server.Repeat
         Scale: bytes on a repeat load of the large indexes
         Meter: curl with If-None-Match
         Must: 304 + 0 body
         Plan: 304 + 0 body
```
