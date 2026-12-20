# Phase 73a: App icon, splash and first-open moment

Phase version: phase-73a

## Goal
Give Wit Cards a premium, unforgettable first impression that matches the Liquid Glass look (Phase 63): an app icon, an adaptive Android icon, a splash screen and a smooth hand-off into Home. The owner: "impress the student… everything should feel like wow."

## Functional requirements
- REQ-7301 [always] The system shall use one app icon: a glossy liquid-glass droplet or orb with glowing ruby-red magical liquid inside (echoing the Quiz portal), on a deep navy-indigo aurora field, with a clean white "W" glyph or wordmark-free symbol. It must stay legible at 48 px.
- REQ-7302 [always] The system shall provide an Android adaptive icon (foreground and background layers, safe zone respected), a monochrome themed icon, an iOS icon (no transparency) and a web favicon/PWA icons, all from the same master art.
- REQ-7303 [always] The system shall show a splash screen with the same orb centred on the aurora, in both light and dark system modes.
- REQ-7304 [event] When the app finishes loading, the system shall hand off from the splash to Home with a short (≤600 ms) fade/scale so the orb appears to settle into the Quiz portal. Under Reduce Motion this becomes a plain fade.
- REQ-7305 [always] The system shall add no runtime weight beyond the static assets: total new assets ≤ 400 KB in the app bundle, with no new libraries except expo-splash-screen configuration if it isn't already used.
- REQ-7306 [always] The system shall leave all existing behaviour, routes and testIDs unchanged.

## Quality requirements
```
Q-7301 Tag: Perf.ColdStart
       Scale: cold start to interactive Home, before vs after
       Meter: 3 runs on the web preview export (estimate)
       Must: +100 ms
       Plan: +0 ms
Q-7302 Tag: Visual.Icon
       Scale: icon legible and distinctive at 48 px and 192 px on light and dark launchers
       Meter: rendered previews checked by the tester and by the owner on his phone (human)
       Must: legible, no clipping in the adaptive safe zone
       Plan: owner says "wow"
```
