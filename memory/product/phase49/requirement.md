# Phase 49: Speed and stability (owner: "2 / 100, target 92 / 100")

Version: phase-49. P0, before any more content. Engineering content is frozen (owner, 15 Dec 2026). This phase changes no college's content, only how fast and how safely it is delivered and shown.

## Why
The owner tested the Colleges section on his Android phone in Expo Go and called it "very, very slow" and "crashing", scoring it 2 / 100. Root measured these facts on 15 Dec:
- The API itself is fast (≈ 110–130 ms per cover / section through the preview URL).
- **Images are never cached in the preview.** The preview ingress rewrites every response to `cache-control: no-store`, although the backend sends `public, max-age=31536000, immutable`. So every photo downloads again on every open. Thumbs are ≈ 21 KB, mid ≈ 67 KB, full ≈ 135 KB.
- **Expo Go runs the dev-mode JS bundle**, which is several times slower than a real app. On native, the lazy Colleges chunk pulls in ≈ 2,006 modules over the tunnel on first open.
- **The mobile Metro and the backend restarted several times today** while builders worked (supervisor log). On the phone, each restart looks like a crash. Long test suites and batch runs also share the same backend and Mongo.

## CTO decisions (binding)
- **Measure first, then fix the biggest costs.** Every fix is tied to a number.
- **The client caches images itself.** Use expo-image with `cachePolicy="memory-disk"` and stable URLs (content-hashed keys, which already exist). Prefetch the next 2 tabs' images. Request the variant that fits the screen, and decode at display size. This works whatever the ingress does to headers. Thumbs ≤ 8 KB, mid ≤ 40 KB, full ≤ 90 KB (WebP, re-encoded from the stored originals, keys unchanged or versioned).
- **Data:** cover + first section in one request. The index and each viewed college are cached on the phone (stale-while-revalidate). GZip for JSON.
- **Native rendering:** no live blur on Android in the Colleges screens (use the Water Glass translucent-gradient look instead; the same look as on web). Memoised rows, FlashList for long lists, no re-render on tab tap (as 43c), no heavy shadows or elevation on scrolling items.
- **Stability:**
  - An error boundary around every Colleges screen, so a bad record shows a friendly card instead of crashing.
  - Images are downsampled to the screen size, so photo memory stays small.
  - A crash-free soak: 30 colleges opened and swiped through.
- **The owner's phone must see real speed: "Fast mode".** Provide a way for Expo Go to load the production-mode, minified JS (`expo start --no-dev --minify` or equivalent) on a stable URL that builder work does not restart. Only do it if it is safe for the platform's preview setup: investigate first, keep it reversible, and document it for the owner in one line. If it is not safe, document the closest safe option.
- **Builder hygiene:** heavy jobs (full test suites, batch runs, scratch servers) run at low priority (`nice`) and never restart the shared backend or mobile Metro. A service is restarted only when code needs it, and the report says when.
- **Speed score = 92 / 100**, defined as the numbers below (Lighthouse mobile ≥ 92 on the three Colleges routes, plus the budgets). The owner's own phone check in Fast mode is the final word.

## Functional requirements
- REQ-1152 [always] Colleges screens shall show photos through a client memory + disk cache, so a photo seen once opens from the phone the next time.
- REQ-1153 [always] The viewer shall prefetch the images of the next 2 tabs while the current tab is shown.
- REQ-1154 [always] Each photo request shall ask for the smallest stored variant that fills the screen, decoded at display size.
- REQ-1155 [event] When a college is opened, the system shall return the cover and its first section in one request.
- REQ-1156 [always] The phone shall keep the colleges index and every viewed college cached, show the cached copy at once, and refresh it in the background.
- REQ-1157 [always] The backend shall gzip college JSON responses.
- REQ-1158 [unwanted] If a college record or section fails to render, then the Colleges screen shall show a friendly error card and stay usable.
- REQ-1159 [state] While running on Android, Colleges screens shall use no live blur.
- REQ-1160 [always] The owner shall have a documented Fast mode to open the app in Expo Go with production-mode JS. (interpreted)
- REQ-1161 [always] Heavy builder jobs shall run at low priority, without restarting the shared backend or mobile Metro.
- REQ-1162 [always] No college's content (facts, sections, photos) shall change in this phase.

## Quality requirements
```
Q-478  Tag: Speed.Score (owner: "92 / 100")
       Scale: Lighthouse mobile Performance score (default mobile throttling)
       Meter: production web export, 3 runs each, median, on: Colleges home, a college page (AIIMS New Delhi), a story (IIT Delhi)
       Must: >= 92 on each
       Plan: >= 95
Q-479  Tag: Speed.OpenCached
       Scale: ms from tap to a college's content shown, second open
       Meter: production export, 4× CPU, Fast 3G, 5 colleges
       Must: <= 300
       Plan: <= 150
Q-480  Tag: Speed.OpenCold
       Scale: ms from tap to cover + first section shown, first open
       Meter: same profile, 5 colleges, 3 runs
       Must: <= 1000
       Plan: <= 700
Q-481  Tag: Speed.FirstPhoto
       Scale: ms to the first photo visible, cold / repeat
       Meter: same profile
       Must: cold <= 1200, repeat <= 200
       Plan: cold <= 800, repeat <= 100
Q-482  Tag: Size.Images
       Scale: KB per variant (thumb / mid / full), p95 over all stored pictures
       Meter: storage listing
       Must: <= 8 / 40 / 90
       Plan: <= 6 / 30 / 70
Q-483  Tag: Stability.Soak (owner: "crashing")
       Scale: crashes, red screens or page errors
       Meter: open 30 colleges one after another, swipe every section, go back; production export + dev bundle on web; then the owner on Fast mode
       Must: 0
       Plan: 0
Q-484  Tag: Device.Memory
       Scale: JS heap growth after the 30-college soak
       Meter: Chrome performance memory, production export
       Must: <= 20 MB
       Plan: <= 10 MB
Q-485  Tag: Ops.Restarts
       Scale: unplanned backend / mobile-Metro restarts during the phase
       Meter: supervisord.log
       Must: only those listed in the report with a reason
       Plan: <= 2
Q-486  Tag: Device.OwnerScore (human)
       Scale: the owner's score for the Colleges speed on his Android phone in Fast mode
       Meter: owner
       Must: >= 85 / 100
       Plan: >= 92 / 100
```
