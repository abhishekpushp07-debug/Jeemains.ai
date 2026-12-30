# Phase 137 evidence: Android release crashes (Fold7) + Match native drag

## Confirmed cause of all 6 fatal crashes (owner's Samsung bug report, 31 Dec 01:38–01:50)
`[Worklets] Tried to synchronously call a Remote Function. Called "anonymous" on the UI Runtime.` JS stack `LevelSliderTsx4`.
- `LevelSliderTsx4` = the 4th worklet in `src/match/ui/setup/LevelSlider.tsx` (1 `at`, 2 `onBegin`, 3 `onUpdate`, **4 `onFinalize`**).
  `onFinalize` ran `pos.set(withTiming(frac(last.get())))`; `frac` was a plain arrow const (= "anonymous"), so on the UI runtime it is a
  Remote Function and calling it throws a C++ exception -> the process dies. Every level drag ends in `onFinalize`, hence
  "level badalne par sabse zyada crash". On web worklets run on the JS thread, so the preview never showed it.
- **Fix (confirmed):** `frac` is a `"worklet"` function. The old file fails the static check (`worklet calls "frac"`), the new one passes.
- Log: 10× `LevelSliderTsx4`, 26× "Remote Function", 6× `am_crash` - no other JS worklet name appears.

## Worklet audit (REQ-13711) - every worklet in app/ and src/ (488 files)
`scripts/check-worklets.js` (Babel AST) visits gesture callbacks (onBegin/onStart/onUpdate/onChange/onEnd/onFinalize/onTouches*),
useAnimatedStyle/Props/DerivedValue/Reaction/ScrollHandler/GestureHandler/FrameCallback, withTiming/withSpring/withDecay/withRepeat
completion callbacks, runOnUI/scheduleOnUI and `"worklet"` functions, and fails on a call to a captured non-worklet function.
Phase 137 widened it: a React setState, a prop/param callback (`onChange`), a useCallback/useMemo result and any import outside
Reanimated/Worklets/RNGH are now caught; `runOnJS(x)`/`scheduleOnRN` wraps are allowed. A planted file with setState, a prop
callback, useCallback, an app import (haptics) in onEnd/useAnimatedReaction/withTiming-callback produced 6 failures; the app: 0.
Result after the fix: **0 findings** (Match board/tile drag, Wit Cards deck swipe, Stories/Chapter-stories viewers, sheets, kit
sliders, RF arena, LiquidOrb). Guard: `backend/tests/test_phase137.py::test_no_worklet_calls_a_plain_function...` runs it in the suite.

## Level-change path (JRN-13710), each finding labelled
| Area | Finding | Label |
|---|---|---|
| Level slider gesture | `frac` called from `onFinalize` on the UI runtime | **confirmed** (the crash) - fixed |
| Picker UI | no FlatList/scrollToIndex/initialScrollIndex in the level picker (Pan slider + −/+ steps) | not present |
| Slider maths | `inner = max(1, w − 2·PAD)` - no ÷0/NaN before layout; `tierOf(NaN)` falls back to the top tier | checked, safe |
| Round rebuild | an empty/1-set level window: `startRound` threw `MatchError bad_config` inside async `begin` -> stuck spinner | **confirmed** - now `openRound` returns null -> "Not enough sets at this level yet - coming soon. Try a lower level." |
| Duel deal | same throw path for a duel config | suspected - same guard |
| Network race | `begin` already had a newest-start-wins token; added an unmount bump so an in-flight start never lands after close | hardened |
| Rapid taps | −/+ and slider only set local state (no request per change); the round starts once on Play | checked, safe |
| Reanimated on unmount | worklets capture only shared values + `runOnJS` targets; no layout entering/exiting on the board/slider | suspected-safe (no device repro) |
Test: `node scripts/level-test.mjs` - 20 fast level changes × 6 chapters (empty, 1, 2, 3 sets, high-only, real chemistry): 764
checks pass (valid board or "not enough sets", never a throw, no NaN); race: only the newest level lands, nothing after unmount.

## Match tiles not moving on native (REQ-13711)
- Root `GestureHandlerRootView`: present in `app/_layout.tsx` (checked).
- **Confirmed (code):** the board sits in a react-native `ScrollView`; Android's scroll view claims the vertical swipe before
  the RNGH pan (minDistance 10) activates. Fix: native uses RNGH's `ScrollView` and the board pan `blocksExternalGesture(scrollRef)`;
  web keeps its old path. The board worklets now capture only `onSwipe`/`setScroll` (not the whole props object with every tile).
- Motion flags: the board's functional motion is not behind the static tier (checked).
- Needs the owner's next build to confirm on the Fold7 (no device here).

## Android hardening
- Generated config (temp prebuild, deleted after): `configChanges="keyboard|keyboardHidden|orientation|screenSize|screenLayout|uiMode|smallestScreenSize|assetsPaths|density"`
  (plugin `plugins/withFoldConfigChanges.js`; fold/unfold no longer recreates the activity), `resizeableActivity="true"`,
  `MainActivity.onCreate(null)` (Expo default, kept), `compileSdk 37`, `targetSdk 36`, `versionCode 2`.
- `android.enableMinifyInReleaseBuilds=false`, `enableShrinkResourcesInReleaseBuilds=false`. Supported by the log's
  `ViewManagerPropertyUpdater: Could not find generated setter` for safe-area-context, rnscreens and expo view managers (R8 stripped
  them). Keep rules for `com.th3rdwave.safeareacontext` and `fr.greweb.reactnativeviewshot` added too.
  Size cost: not measurable here (no Android SDK in the preview container); expected +5–8 MB APK from unminified dex - read it off the next EAS artifact.
- Error screen: Details toggle + Copy (`route-error-details-toggle`, `route-error-copy`). Fatal native error: a note is saved and the next
  open shows "The app closed last time" once (`last-crash-card`) with Details/Copy.
- Crash reports: `POST /api/telemetry/client-error` now carries `fatal` + `route`; masked (phone/PIN/token/email), no user id,
  rate-limited (10/session, 60/min/IP); owner-only list `GET /api/perf/v1/owner/client-errors` (404 without the owner token),
  shown as "App crashes" on the owner speed page.
- Android export `--no-bytecode`: OK. tsc: 0 errors. `tests/test_phase137.py`: 5 passed.
- Error-screen (non-fatal) cases: still unexplained - release strips console; the new Details + crash list will capture them.
