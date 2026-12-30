# Phase 137: Android app crashes on the Galaxy Z Fold7 (release build)

Version: phase-137 (30 Dec 2026). Owner: "App bna but crash boht ho rha har jagah — Match, Wit Cards, Rapid Fire, sab jagah." Confirmed with the owner: it is the **new Android release app** on a **Galaxy Z Fold7**. Sometimes the app closes to the home screen, sometimes the app's error screen shows. It happens on opening Match / Wit Cards / Rapid Fire, on tapping inside them, and randomly after some use. No device logs yet.

This is the first Android release build that passed (compileSdk 37, commit ea285fff). R8 minify and resource shrinking were turned on on 27 Dec and have never been run on a device. Phase 136 (NEET Match round 3) pauses at a safe checkpoint until this is delivered.

## Confirmed cause (owner's Samsung bug report, 31 Dec 01:38–01:50)
All **6 fatal crashes** (`am_crash` ×6, PIDs 4207, 5862, 6555, 7398, 16783, 17033) are the same native exception:
`com.facebook.jni.CppException: [Worklets] Tried to synchronously call a Remote Function. Called "anonymous" on the UI Runtime.`
JS stack: `LevelSliderTsx4` ← `runWorklet_reactNativeGestureHandler_useAnimatedGestureTs3` ← `reactNativeGestureHandler_useAnimatedGestureTs6`. Native stack: `PanGestureHandler.onHandle` → `GestureHandler.end` → state-change event → reanimated EventHandler.
Meaning: the Match **level slider's** pan gesture worklet, at the end of a drag, calls a plain JS function (for example setLevel or onChange) directly on the UI thread instead of through `scheduleOnRN` / `runOnJS`. That matches the owner's "level badalne par sabse zyada crash".
Also in the log, not fatal: `ViewManagerPropertyUpdater: Could not find generated setter` for safe-area-context, react-native-screens and expo view managers. R8 stripped the generated prop setters, so reflection is used instead (slower). This supports turning minify off.

Known facts (read-only audit, 30 Dec):
- The app's error screen (src/boot/Stability.tsx RouteError) shows "Something went wrong" with no error details.
- `installErrorHandlers` reports JS errors through `report()`. Where it sends them is not yet confirmed.
- The R8 keep list has no rules for react-native-safe-area-context or react-native-view-shot.
- No foldable handling: there is no configChanges for smallestScreenSize/density, and fold/unfold may recreate the activity.

## Functional requirements
- REQ-13701 [always] The system shall find the cause of each crash with evidence (device bug report from the owner, prebuilt native project, bundle checks). It shall label each cause confirmed or suspected.
- REQ-13702 [always] The system shall ship a safe release build: minify and resource shrinking OFF (the Expo default) until a device run proves a keep list. It shall record the size cost (interpreted).
- REQ-13703 [always] The system shall fix every confirmed JS cause (Hermes-missing APIs, unguarded web-only globals on native, module-init throws) in code reached by Match, Wit Cards, Rapid Fire and the app root.
- REQ-13704 [always] The system shall keep the app running when the Fold7 is folded or unfolded: no crash, no lost screen, and the layout adapts to the new screen size (interpreted).
- REQ-13705 [event] When a screen hits a JS error, the system shall show the existing error screen plus a "Details" toggle: the error name, message, top stack lines, app version and screen. It shall offer a Copy button and show no personal data.
- REQ-13706 [event] When the app restarts after a fatal crash, the system shall show a one-time "The app closed last time" card with the same details and a Copy button.
- REQ-13707 [always] The system shall send crash reports (error name, message, trimmed stack, route, app version, platform, device model, OS version, no phone / PIN / token / user name) to the backend, rate-limited per device (interpreted).
- REQ-13708 [always] The system shall list crash reports on the owner page (owner-only): newest first, grouped by message, with counts, so the owner can see production crashes after a deploy (interpreted).
- REQ-13709 [always] The system shall bump the Android versionCode so the new build installs over the old one.
- REQ-13710 [always] The system shall leave the look, both modes, the web app behaviour, the content and the game rules unchanged.
- REQ-13711 [always] On the Android app, Match tiles shall drag: a tile follows the finger without lag, drops onto an anchor, snaps or returns, and the round completes. Owner (31 Dec): "Match game sabse zyada bekar atak raha. Tiles move nahi ho rahe. UI perfect hai. But motion nahi."
- REQ-13712 [always] The system shall run Match drag motion on the UI thread (gesture-handler + reanimated or equivalent), not through JS state updates on every move, so the board never freezes during a drag (interpreted).

## Quality requirements
```
Q-13701  Tag: Stability.Native
         Scale: crashes (app closes or error screen) in a 10-minute owner session on the Fold7 across Match, Wit Cards, Rapid Fire, including 5 fold/unfold cycles
         Meter: owner session + crash list on the owner page
         Must: 0
         Plan: 0
Q-13702  Tag: Diagnostics
         Scale: JS crashes that reach the owner crash list with name + message + stack
         Meter: forced test error in a dev build + backend test
         Must: 100 %
         Plan: 100 %
Q-13703  Tag: Privacy.CrashReports
         Scale: crash reports containing a phone number, PIN, token or name
         Meter: backend test with seeded personal data in the error text
         Must: 0
         Plan: 0
Q-13704  Tag: Size.Android
         Scale: MB increase of the release bundle from turning off minify/shrink
         Meter: build output
         Must: recorded
         Plan: ≤ 15 MB (estimate)
```
