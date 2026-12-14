# Phase 40 report: College Stories engine

## Pocket 1: the "vertical / stuck" problem, reproduced before any code change (REQ-959)

**How it was measured.** `phase40/harness.py` runs Chromium in the screenshot tool with:
- touch emulation (`has_touch`, `is_mobile`), with taps and swipes sent as real touch events through CDP;
- CPU 6× via `Emulation.setCPUThrottlingRate`;
- slow 3G (400 ms RTT, 400 kbit/s) switched on once the app shell had loaded.

It times the gap from the touch to the first painted frame after the "n / N" line changes, and records every frame longer than 50 ms.
The videos are in `perf/before_390.webm`, `before_340.webm`, `before_340_vertical.webm` and `before_340_vertical_iitb.webm`; the numbers are in the matching `.json` files.

**Steps:**
1. Open `/colleges/test-engineering` (or `/colleges/test-medical` in NEET, or IIT Bombay).
2. Tap the Campus ring.
3. Tap right 20 times.
4. Swipe the sections left and right 4 times.
5. On IIT Bombay, drag up on each info page.

| | 390×844 test-engineering | 340×720 test-medical (NEET) |
|---|---|---|
| Ring → first page | 387 ms | 396 ms |
| Tap → next page drawn, p50 / p95 / max | **195 / 254 / 254 ms** | **211 / 280 / 280 ms** |
| Frames > 50 ms during 20 taps | **24** (most 83–167 ms) | **24** |
| Swipe → next section, frames > 50 ms | 742–773 ms, a 150 ms frame on every turn | 732–750 ms, an 83–133 ms frame on every turn |

**Vertical:** on IIT Bombay at 340×720, the info "page" of a story runs far below the 720 px screen:
- About ends at 745 px;
- Admission ends at **1098 px**.

A touch drag scrolled About by 65 px and Admission by 345 px. The owner's phone does the same, because a native ScrollView scrolls under the finger. On the test fixtures the pages are short, so they fit only by luck.

**Photos on slow 3G:** each photo page first shows a grey empty frame for about 1–2 s (see `before_390.webm`). Only the very first photo of a story was fetched ahead.

### Root cause
1. **The whole story is one page.** The 39b viewer puts a story's summary, every card, its own blocks (fees table, cut-off table, news, contact rows) and the sources on one info page inside a ScrollView. Long stories (IIT Bombay About, Admission) are taller than the screen, so the student scrolls up and down. This is exactly the owner's "you chose to show the whole content on one page".
2. **Every tap re-renders the whole viewer.** The tap position lives in the shared ChapterViewer's state (`pos`). Each tap also creates new `stepAt` / `onTap` callbacks, which breaks `TopicPage`'s `memo`. So all 3 mounted faces re-render on every tap, each with its InfoPage, Blocks, Facts and photo. At CPU 6× that costs 195–280 ms per tap and 1–2 long frames: the "stuck" feeling.
3. **A section turn re-renders mid-animation.** `go()` calls `setIndex` first and starts the cube spring at the same time. React then mounts the new neighbour face and re-renders the other two while the cube is turning, which causes the 83–167 ms frame on every turn.
4. **Photos aren't ready.** A photo page mounts its image only when it becomes the page in front, and only the next photo inside the same story is fetched ahead. On a slow network every new page starts grey.
5. **The page data changes under the viewer.** The story route calls `useCollege` and re-fetches the college every time it opens. When the fresh copy arrives (a new object with the same content), every `useMemo` in the viewer recomputes and the viewer re-renders once more.

### Native path (Expo Go), from the code
On a phone the cube itself runs on the UI thread (Reanimated), but everything above runs on the JS thread:
- the re-render on each tap (2);
- the re-render mid-turn (3);
- the vertical ScrollView (1).

So taps answer late and pages scroll vertically: what the owner describes. The hold-to-pause long press (260 ms) also competes with the ScrollView's own drag.

Chapter Stories uses the same engine but has no vertical-content problem of this size: its Wit Cards are short. Per the rules it is not changed. The college viewer is rebuilt as its own lean module (below).

## Pockets 2–25: what was built

**Module.** The college viewer is now its own lean module, `src/colleges/viewer/`, and `app/colleges/story/[id].tsx` uses it.
- **Untouched:** the shared ChapterViewer (Chapter Stories) and `src/stories/Viewer.tsx` (Home Stories). The college viewer only imports `Face`, `useSheetMotion`, `SPRING` and `BACKDROP` from `stories/Viewer`.
- **Removed:** the 39b `src/colleges/Story.tsx`. Nothing else imported it.

| Pocket | Where | How |
|---|---|---|
| 2 Tab model + adapter | `viewer/tabs.ts` | One story becomes one section of 1–6 tabs. Tab kinds: photo, text, points, table, links, end. The adapter reads today's v2 cards (summary, cards, rankings, programmes, admission, fees, placements, clinical, news, updates, contact); 39b's v1-mapped stories read the same way. |
| 3 Horizontal only | `viewer/Viewer.tsx` | Tap right = next tab, tap left (left 30 %) = previous tab. Past the last tab the cube turns. A sideways swipe turns sections. There is no ScrollView anywhere. |
| 4 Overflow guard | `tabs.ts` `tabHeight` / `fits` / `chunk` | Each tab's height is estimated at the 340 px width with the real type sizes; the limit is 430 px of glass. At most 4 points, 5 table rows or 4 links per tab; anything longer goes to a "(contd.)" tab. Long summaries split at sentence ends. Over 6 tabs is counted in `trimmed`, never scrolled; it is 0 for all 5 test colleges. |
| 5 Segment bars | `Bars` | One bar per tab. The current bar fills over 60 s as a Reanimated 4 CSS animation (`css.keyframes`, compiled once). On web it runs on the compositor and on native on the UI thread: no JS per frame. Its `animationPlayState` follows pause / hold / background. |
| 6 60 s timer | `SectionFace` | One `setTimeout` per tab. The time left is kept across pauses; each new tab starts fresh. The end tab has no timer. |
| 7 Pause + hold | pause button; a 260 ms hold on the tap layer | Both pause the timer and the bar. A hold also fades the header. |
| 8 Close | pan (down, more than 120 px or a fast flick), the X button, Esc on web | Android back pops the route (Stack). Seen marks are flushed on unmount. |
| 9 Header | section name · college short name · `n / N · Story k / m` | The testIDs are kept from 39b (`college-story-topic`, `-chapter`, `-place`). |
| 10 Photo tab | `TabView.PhotoTab` | Full-bleed expo-image (720 px "mid" on phones, `cachePolicy="memory-disk"`). The tiny `preview` placeholder shows first, then a 200 ms fade-in. Caption (max 3 lines) and credit sit on a scrim. |
| 11 Info tab | `TabView.InfoTab` | One aspect on calm glass over the section's photo (thumb), dimmed. The sources line is on every info tab. |
| 12 Prefetch / unmount | `SectionFace` `warm`; `Engine` `visible` / `far` | The next tab is mounted invisibly, after the tap's frame. The next section shows only its first tab. At most 3 sections are mounted; a new far neighbour mounts one frame after a turn lands. |
| 13 Per-tap render budget | memo `SectionFace` / `TabView` / `Bars` / `Names` / `Scrim`; stable boxes | A tap only swaps which of the two mounted tabs shows. The tab's testIDs follow one frame later. The tap layer is a bare responder: no Pressable state, so a touch causes no re-render. |
| 14 Native path | Reanimated + RNGH | The cube / cross-fade is `withTiming` on the UI thread. The pan is recognised on the UI thread. The bars are a native CSS animation. React updates only after the turn lands. **react-native-pager-view was not used:** it has no cube page transformer on iOS, it would nest a second native scroller under our tap / hold layer, and Reanimated already gives a UI-thread transition with the Reduce Motion cross-fade built in. |
| 15 Tap zones vs buttons | the responder | Links and buttons inside a tab take the touch first, so they run and never change the tab (Updates, News, Contact, Sources, end tab). |
| 16 Seen + resume | `viewer/seen.ts` | A tab counts as seen after 2 s in front, or when tapped past. Seen marks are batched and written on a section turn, on close and on background, never mid-tab. Opening without a section (the hero photo, `college-hero-open`) resumes at the first section with an unseen tab. |
| 17 Rings | `flushSeen` → 39b `markStorySeen` | A section with every tab seen turns its cover ring grey. A ring opens its section at tab 1. |
| 18 End tab | `TabView.EndTab`, last tab of the last section | Dream, Compare (same stream), Cut off dekho (Rank preselect) and Agla college, as in 39b. |
| 19 Reduce Motion | `useMotion().reduceMotion \|\| smoothLevel > 0` | The faces cross-fade (`Face` `fade`, opacity only); no cube. |
| 20 Offline | `useCollege` | Every opened college's JSON is kept on the phone (the last 12). If the network fails, it opens from there. Photos come from expo-image's memory / disk cache. A college never opened shows the glass error with Retry. The same fresh copy no longer re-renders an open viewer. |
| 21 Memory | harness `mem_cids` | 5 colleges viewed fully, twice over, in one session (10 colleges): the JS heap after GC grows **+4.1 MB** (23.9 → 28.0 MB). |
| 22 Background | `useMotion().appActive` | It pauses the timer and the bar, and flushes seen. |
| 23 Perf harness + proof | `harness.py`, `profile.py`, `fit.py`, `func.py`; `perf/*.json` / `*.webm` / `*.gif` | Below. |
| 24 Regression | see "Regression" below | |
| 25 Report + owner sheet | this file; `owner_sheet.jpg` | |

## Proof

### Speed

**Web build** (`expo export -p web`, served locally; touch emulation; `harness.py`; `perf/meter_*.json`):

| Meter | Target | 390×844 | 340×720 |
|---|---|---|---|
| Q-392 tap → next tab drawn, CPU 6×, 20 taps × 3 runs | p95 ≤ 50 plan / ≤ 100 must | p50 **59**, p95 **80** ms | p50 **60**, p95 **75** ms |
| same at CPU 4× | | p50 **45**, p95 **54** ms | |
| Q-393 frames > 50 ms at CPU 4× (60 taps + 6 section swipes) | 0 | **0** | |
| Q-394 ring → first tab, CPU 4×, fast 4G, 5 opens | ≤ 350 ms | test-engineering 331 / 219 / 135 / 116 / 131; IIT Bombay 262 / 142 / 140 / 132 / 134 | |
| Q-395 heap after 10 colleges viewed fully (5 × 2), after GC | flat | **+4.1 MB** (23.9 → 28.0) | |
| vertical drag on every info tab (IIT Bombay, 340×720, touch) | 0 px | **0 px** on all 10 tabs tried | |

**Dev preview** (the Metro dev bundle, which Expo Go also runs; React dev mode is about 2× slower):

| Meter | Before (39b) | After |
|---|---|---|
| CPU 6×, touch, slow 3G, tap → next page | p50 195 / p95 254 ms, 24 frames > 50 ms over 20 taps | tab p50 92 / p95 126 ms (60 taps, video recording on) |
| Section swipe | 742–773 ms, 1 frame of 150 ms on every turn | ~900 ms including the 420 ms cube; 83 ms frames |
| Vertical on IIT Bombay | About scrolled 65 px, Admission 345 px | 0 px |

**Plan target missed:** the plan target (p95 ≤ 50 ms at 6×) is met at CPU 4× but not at 6× (p95 75–80 ms). The must (≤ 100 ms) is met.

**Where the rest of the time goes:** I profiled 10 taps of the web build at 6×.
- JS is about 30 ms per tap. That is the touch event, RNGH's pointer handling, the one small commit and the CSS bar restart.
- The rest is the browser drawing the new full-screen photo (2 frames at 6×).
- A tap no longer re-renders the tab itself; it only flips which of the two mounted tabs shows.

Videos (touch, CPU 6×) are in `perf/`, each as `.webm` plus a 14 s `.gif`:
- `before_390`, `after_390` (test-engineering, slow 3G);
- `before_340`, `after_340` (test-medical, NEET, slow 3G);
- `before_340_vertical_iitb`, `after_340_vertical_iitb` (drag up on each info page).

The owner's one-page summary is `owner_sheet.jpg`.

### Fit check (REQ-961, Q-396)
`fit.py` walks every tab of each college with ArrowRight. A tab fails if:
- any box in the viewer can scroll;
- the glass or the end buttons leave the screen or run under the header;
- any text is clamped or cut.

| | 340×720 light | 390×844 light | 340×720 navy |
|---|---|---|---|
| IIT Bombay | 23 tabs, 0 failing | 23 / 0 | |
| NIT Trichy | 23 / 0 | 23 / 0 | |
| RVCE | 20 / 0 | 20 / 0 | |
| TEST engineering | 54 / 0 | 54 / 0 | 54 / 0 |
| TEST medical (NEET) | 35 / 0 | 35 / 0 | 35 / 0 |

**Adapter test:** `node --experimental-strip-types src/colleges/viewer/tabs.test.ts` checks all 155 tabs against the height estimate.
- Each section has 1–6 tabs, at most 4 points, 5 rows or 4 links per tab, and nothing is trimmed.
- Exactly one end tab, which is the last tab.
- Planted long content (a 400-character summary, 11 points, 12 facts) splits into 6 tabs, and the overflow is counted.
- Medical fees (8 rows) split 5 + 3.

The viewer always uses the story palette, so light and navy look the same.

### Behaviour (`func.json`, touch)
- **Links:** an Updates link opens josaa.nic.in and the tab stays.
- **Pause, hold and background:**
  - The pause button sets the bar to `paused` and play back to `running`.
  - A finger hold pauses, and the tab stays on release.
  - A hidden page pauses the bar; it runs again when the page is back.
- **Swipe down:** closes to the cover.
- **Seen and resume:** after watching sections 1–3, Campus, Campus life and Hostel life turn grey and About stays coloured. The hero photo then resumes at "1 / 6 · Story 4 / 12".
- **Offline:**
  - A viewed college reopens with its photos in the same session.
  - A college never opened shows `college-story-error` and `college-story-retry`.
  - Preview limit: on the web preview, the ingress sends `no-store` for pictures, so photos need a live session there. Production sends `immutable`, and native uses expo-image's disk cache.
- **Reduce Motion:** no `rotateY` on any face, and the section still changes.

### Testing agent
- **iteration_47:** 13 of 14 areas passed. **Critical:** on web the invisible next tab took taps, because react-native-web re-enables the children of `box-none`.
  - **Fix:** nothing in a tab uses `box-none` / `auto` now. A hidden tab or a face not in front is `none` for its whole subtree. The credit on photos is compact, so the rest of its row steps.
- **iteration_48:** the fix was confirmed by an elementFromPoint scan of 112 tabs: no hidden element can be hit. **High:** a "ghost click": on phone browsers the click that follows a tap landed on the new tab's link or button.
  - **Fix:** a newly shown tab ignores touches for 350 ms; the tap layer stays live. The 4 reproductions now only step the tab, and a deliberate tap on a link still opens it. The end-tab testIDs are now only set when that tab is in front.
- **Left as is (minor):** opening the credit's licence line moves the credit about 18 px up, as on the cover. CreditLine is shared, so this was not changed.

### Regression
- **Unchanged files:** `src/chapterstories/ChapterViewer.tsx`, `src/stories/Viewer.tsx`, `src/home/*`, Rank, Rapid Fire, Colleges home, Dream and Compare. Their file times are all from before Phase 40.
- **Tested:** both testing-agent rounds re-checked Chapter Stories, Home Stories rings and the cover's Cut off preselect, and all passed.
- **Backend:** untouched. The full suite, run alone, gave **423 passed in 741 s**. `/api/openapi.json` returns 200. No commit.

### Files
- **New:** `src/colleges/viewer/Viewer.tsx`, `TabView.tsx`, `tabs.ts`, `tabs.test.ts`, `seen.ts`.
- **Changed:**
  - `app/colleges/story/[id].tsx` now uses the new viewer.
  - `src/colleges/api.ts`: the `useCollege` offline copy; the same fresh copy no longer causes a re-render.
  - `src/colleges/CollegePage.tsx`: the hero photo is now a "resume stories" button, with the look unchanged.
- **Removed:** `src/colleges/Story.tsx`.
- **Proof tools:** `phase40/harness.py`, `profile.py`, `fit.py`, `func.py`.

## Follow-up to iteration_49 (root): first tap + Reduce Motion

**1. First tap and steady taps at 4×**

**Cause:**
- **First tap:** the open section mounted its tab 2 one frame after the viewer opened, so a quick first tap found nothing ready.
- **Steady taps:** the next tab was kept at `opacity: 0`. The browser skips painting (and decoding) an opacity-0 layer until it is shown, so each tap paid for the full-screen photo decode and paint.

**Fix (`Viewer.tsx`):**
- The section in front at open has tab 2 mounted from the first render (with its testIDs on). The next section's first tab is mounted from the start too, as before.
- The next tab now sits fully drawn **under** the tab in front (`front` zIndex 1 / `under` zIndex 0, both on an opaque story background), so its photo is decoded and painted before the tap.
- The tab under it is `pointerEvents="none"` for its whole subtree; a scan finds 0 hit-testable elements there.

**Measured** with touch (`perf/*q392b*.json`). The harness now times the first tap after each open (300 ms after the first tab is drawn) and separates tab taps from section turns by the "Story k" part of the header:

| Build | CPU | First tap after open (8 opens) | Tab taps, 60 taps p50 / p95 | Frames > 50 ms |
|---|---|---|---|---|
| web build | 4× | 44–56 ms, p95 **56** | **46 / 49** ms | **0** (incl. 4 swipes) |
| web build | 6× | 55–68 ms, p95 **68** | 59 / **67** ms | 0 |
| dev preview (Metro, what Expo Go runs) | 4× | 62–91 ms, p95 **91** | 57 / **75** ms | 6 (100–117 ms, during section turns) |

Every tap, including the first, is ≤ 100 ms p95 at 4× on both builds. On the web build, the 50 ms plan target is now met at 4×.

**2. Reduce Motion cross-fades**
Section changes under Reduce Motion or Smooth Mode now use a 180 ms opacity fade with `reduceMotion: ReduceMotion.Never`; an opacity fade is motion-safe. The system setting no longer makes Reanimated skip to the end.

Measured with `prefers-reduced-motion: reduce`, sampling the faces every frame: face 4 → 5 went 1.00/0.00 → 0.95/0.05 → 0.76/0.24 → 0.43/0.57 → 0.16/0.84 → 0.02/0.98 → 0/1 over about 180 ms. No face had `rotateY`.

**Retest iteration_50: both fixes pass.**
- **Taps at 4× with touch:**
  - First tap after open: p95 61 ms (390, test-engineering) and 67 ms (340, test-medical).
  - Tab taps: p95 66 ms (390) and 57 ms (340).
- **Tab underneath:** none of its elements can be hit, and nothing shows through, on all 54 tabs.
- **Reduce Motion:** the cross-fade shows in-between opacities every frame and no rotation. With Reduce Motion off, the cube is unchanged.

**Regression found and fixed by the tester:** react-native-web gives every View `z-index: 0`, so the front tab (`zIndex: 1`) covered the header.
- **Fix:** `zIndex: 2` on `chromeScrim` and `chrome`. Native needs it too, because the tab wrappers and the header are siblings.
- **Checked after the fix:**
  - The 340×720 fit shots show the header on every kind of tab.
  - The fit check gives 155 / 155 tabs and 0 failing.
  - Hit tests land on the pause and close buttons with and without Reduce Motion.
