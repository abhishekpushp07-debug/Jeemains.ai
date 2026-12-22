# Phase 99 (S1): Smooth and stable, ready for the Play Store

Version: phase-99. This is inserted ahead of W10 by owner priority (22 Dec 2026).

Owner's words: "मेरे student को Play Store पे app एकदम butter smooth मिले। कहीं भी उसको थोड़ा भी lag या crash ना हो।" The product is in [overview](../overview.md).

## Goal
Every screen of the Android app is smooth and never crashes or freezes. That includes Home, Wit Cards, Chapter Stories, Important, Rapid Fire, Rank, Colleges, Match, duels and group play.

This must hold on a low-end Android phone with a slow network. The backend must stay fast on the small production pod (0.25 vCPU, 1 GiB).

The app must be ready for the Emergent Play Store build. Package: `com.witcards.app`. Name: "Wit Cards".

## Decisions (CTO)
- **Stability and speed come before new features.** W10–W12 content and polish come after S1.
- **Target device:** a low-end Android phone (3 GB RAM, Helio G35 / Snapdragon 4xx class) on a 4G network with 150 ms RTT. A real-device check comes from the owner's APK and the Play internal testing track.
  - In the pod, the measurements are proxies:
    - the production web export under Chrome CPU throttling of 6×, on the Fast-4G network preset;
    - JS-thread frame timing;
    - backend load tests on a CPU-capped server (0.25 core, 1 GiB).
- **Our own crash and error reporting, $0, with no third-party SDK.**
  - Each route has an error boundary that shows "Something went wrong" with Retry instead of a white screen.
  - Global handlers catch JS errors and unhandled promise rejections.
  - Reports go to `POST /api/telemetry/client-error`, which is rate-limited, holds no personal data beyond the uid, and keeps a capped collection.
  - The owner CLI is `python -m features.telemetry summary`.
  - Backend 5xx errors and slow requests are logged with route and timing to a capped `app_slow_log`.
- **The backend never blocks the event loop.** Every CPU-heavy or bulk step runs in a worker thread or is chunked; this is the lesson of the R1 outage. Unbounded aggregates get limits or caches.
- **Never wait without end.** Every network call has a timeout (8 s by default) and a friendly retry. Spinners never run forever. Losing the network never crashes a screen.
- **Smoothness comes from the UI thread.**
  - Animations use Reanimated worklets: Match tiles, Rapid Fire card flips, Stories, ring transitions.
  - Long lists are virtualised.
  - Images use expo-image with correct sizes and caching.
  - Heavy screens are lazy-loaded.
  - Home does no work that isn't needed for the first paint.
- **Nothing changes for students:** no behaviour, content or data change. It is the same app, faster and safer.
- **Owner steps, not code:**
  - the Google Play Developer account ($25 one-time);
  - Publish → Publish to Play Store → Generate new build;
  - the store listing;
  - installing the APK on a real phone;
  - optionally, a production resource tier upgrade (Grow: 0.5 vCPU / 2 GB) if Monitoring shows CPU or memory near 100%.

## Functional requirements
- REQ-9901 [unwanted] If a screen throws an error, then the app shall show "Something went wrong" with a Retry button and keep the rest of the app usable.
- REQ-9902 [event] When the app catches a JS error or an unhandled promise rejection, the system shall send a report of the screen, the error, the app version and the device class to the backend at most 10 times per session.
- REQ-9903 [unwanted] If a network request has no answer within 8 s, then the screen shall show "Slow connection — Retry" instead of spinning.
- REQ-9904 [unwanted] If the device goes offline, then the app shall show an offline banner, keep cached screens readable, and recover by itself when the connection returns.
- REQ-9905 [always] The backend shall answer `/api/health` within 300 ms while any background job runs.
- REQ-9906 [always] The backend shall log every request slower than 1 s, and every 5xx, to a capped slow log.
- REQ-9907 [event] When the owner runs `python -m features.telemetry summary`, the system shall list the top client errors and the slow routes of the last 24 h.
- REQ-9908 [always] Every animation in Match, Rapid Fire, Stories and Home shall run on the UI thread.
- REQ-9909 [always] Every list longer than 30 items shall be virtualised.
- REQ-9910 [always] The Android config shall be Play-ready: package com.witcards.app, versionCode set, only the permissions in use, adaptive icon, splash, and a privacy policy URL in the app.
- REQ-9911 [always] Student data, content and every feature shall behave exactly as before S1.

## Quality
```
Q-9901 Tag: Crash.WhiteScreen   Scale: screens that white-screen on an injected error   Meter: dev fault-injection on every route              Must: 0      Plan: 0
Q-9902 Tag: API.Speed           Scale: p95 ms of the top 30 student routes             Meter: locust, 100 virtual students, 0.25-CPU server   Must: ≤ 600  Plan: ≤ 300
Q-9903 Tag: API.Errors          Scale: % non-2xx/4xx-expected under that load          Meter: same                                            Must: 0      Plan: 0
Q-9904 Tag: Loop.Lag            Scale: max event-loop lag ms under load + content load Meter: probe coroutine                                 Must: ≤ 250  Plan: ≤ 100
Q-9905 Tag: Start.Speed         Scale: s to interactive Home, cold                     Meter: web prod export, 6× CPU, Fast 4G (proxy)        Must: ≤ 5    Plan: ≤ 3
Q-9906 Tag: Frames.Match        Scale: dropped frames per 30 Match swipes              Meter: web prod export, 4× CPU (proxy)                 Must: ≤ 4    Plan: ≤ 2
Q-9907 Tag: Frames.Scroll       Scale: blank-cell flashes over 100 ms while flinging long lists   Meter: same proxy                            Must: 0      Plan: 0
Q-9908 Tag: Memory.Soak         Scale: JS heap growth over a 20-min mixed soak         Meter: Chrome heap snapshots                           Must: ≤ 25%  Plan: ≤ 10%
Q-9909 Tag: Net.NoHang          Scale: screens that spin > 8 s on a stalled request    Meter: network stall injection on every route          Must: 0      Plan: 0
Q-9910 Tag: Device.Real         Scale: owner checklist items passed on a real phone (APK)   Meter: owner                                      Must: all    Plan: all
```
