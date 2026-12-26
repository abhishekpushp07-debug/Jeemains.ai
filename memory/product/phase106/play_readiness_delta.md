# Phase 106: Play readiness delta
- No new permissions, SDKs or data types. The speed meter is anonymous (random session id, no guest/user id, device model/RAM/OS only) and is kept for 30 days (TTL). The Data safety form should list "App info and performance → diagnostics, not linked to the user".
- Android no longer uses a live BlurView (tint material), which lowers GPU cost on low-end devices. No other change to the manifest.
- Store behaviour is unchanged. A new build is needed for any of this to reach a phone (no OTA).
- Part 2: no new permissions or native modules. `html2canvas-pro` was added; it is a web-only lazy chunk used by react-native-view-shot on the web and is not in native code. The service worker exists only in the exported web build. Phones get the deferred start-up work and the theme split once a **new Android build is published and installed** (no OTA updates).
