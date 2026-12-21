# Phase 75: Owner's ruby logo on the splash, Home header and sign-in screens

Version: phase-75. Delivers F-53. Product context: [overview](../overview.md). Earlier icon/splash work: [phase73a](../phase73a/report.md).

## Goal
Bring the owner's ruby-crystal logo into the app so the first seconds feel premium. The splash shows the logo on its gold glow. Inside the app, only the ruby word sits on our existing glass. Everything else stays as it is.

## Owner decisions (20 Dec 2026)
- **Source art (use this one):** `phase75/ref/owner_logo_witcards.webp` (1504×1680, SHA-256 b67a17a7…5dd8). The owner supplied the "Witcards" lettering himself: ruby-crystal script, gold-silver swoosh, a small gold caption "WITCARDS" between rules, on a warm gold/peach glowing background. The earlier "Witcard" file (`owner_logo_witcard.webp`) is superseded; keep it only for reference.
- **The app name stays "Wit Cards"** (app.json name, store name, all screen text). The logo is artwork.
- **Where:** splash, Home header, sign-in screens. **The red-orb app icon stays unchanged.**
- **How:** the splash shows the logo on its gold glow. Inside the app, just the ruby word on our glass (dark smoked glass / light pearl glass). The gold background does not come into app screens.
- Owner: "Beautiful banana", i.e. make it beautiful.

## CTO decisions
- **No AI editing of the lettering.** The owner's own "Witcards" art is used exactly as given. Image-model spend for this phase is $0.
- Android 12+ native splash can only show a centred image on a flat colour. So the native splash is a flat gold-peach colour sampled from the art plus the cut-out ruby wordmark. The full gold-glow art then shows in the JS BootSplash and the web `#boot-splash`, with no visible jump between them.

## Functional requirements
- REQ-7501 [always] The system shall keep the app name "Wit Cards" in app.json, the web manifest and all screen text.
- REQ-7502 [always] The system shall keep the existing red-orb app icon, adaptive icon, monochrome icon, favicon and PWA icons byte-identical.
- REQ-7503 [always] The system shall render the lettering exactly as in the owner's "Witcards" art, with no redrawn, regenerated or distorted letterforms.
- REQ-7504 [event] When the app cold-opens on a phone, the system shall show a native splash of the ruby wordmark centred on a flat gold-peach colour sampled from the owner's art.
- REQ-7505 [event] When the JS layer is ready, the system shall show the full gold-glow logo art (BootSplash) with no visible jump from the native splash.
- REQ-7506 [event] When the web app cold-opens, the system shall paint the gold-glow logo splash from `index.html` before any script runs.
- REQ-7507 [always] The system shall show the splash caption "WITCARDS" exactly as in the owner's art.
- REQ-7508 [event] When the first screen is ready, the system shall hand off in ≤600 ms: the ruby wordmark glides and shrinks into the Home header wordmark while the gold glow dissolves into the theme background.
- REQ-7509 [event] When the first screen is the chooser or a deep link, the system shall fade the splash out in ≤600 ms.
- REQ-7510 [state] While Reduce Motion is on, the system shall replace the hand-off with a plain 300 ms fade.
- REQ-7511 [always] The system shall show the cut-out ruby wordmark in the Home header in place of the current orb + Geist "Wit Cards" wordmark, with no gold background (interpreted: "just the ruby word").
- REQ-7512 [always] The system shall show the ruby wordmark on the sign-in screens: the exam chooser, phone + PIN entry, forgot PIN and recovery code (interpreted).
- REQ-7513 [always] The system shall keep the orb LogoMark on Me and the Rank big cards (not in scope).
- REQ-7514 [always] The system shall render the wordmark with clean alpha edges: no orange or white fringe and no leftover glow box, on both dark smoked glass and light pearl glass.
- REQ-7515 [unwanted] If the wordmark lacks contrast on light pearl glass, then the system shall add only a subtle dark-ruby edge shadow, keeping the letters' colour.
- REQ-7516 [always] The system shall keep the existing testIDs `home-logo`, `chooser-logo` and `chooser-wordmark` on the elements that replace them.
- REQ-7517 [always] The system shall keep the Home header height fixed, with no layout shift (interpreted).
- REQ-7518 [always] The system shall leave every other screen, route, testID and behaviour unchanged.
- REQ-7519 [always] The system shall add no new runtime libraries.

## Quality requirements
```
Q-7501 Tag: Brand.Fidelity (cosmetic / trust)
       Scale: visible differences in letterforms, swoosh or colour vs the owner's "Witcards" art at 200% zoom side-by-side
       Meter: human (orchestrator review of the side-by-side) + owner
       Must: 0
       Plan: 0
Q-7502 Tag: Brand.Crispness (cosmetic)
       Scale: header wordmark sharpness at 1x/2x/3x on 340, 390 and 430 wide phones
       Meter: screenshots at 300% zoom, dark + light
       Must: no blur, jaggies, fringe or halo box visible
       Plan: as sharp as the owner's art at the same size
Q-7503 Tag: Performance.ColdStart (it's slow)
       Scale: ms from navigation start to Home interactive, production web export, 390×844
       Meter: 5 cold loads, median, same method as phase73a
       Must: ≤ phase73a median + 100 ms
       Plan: ≤ phase73a median
Q-7504 Tag: Performance.Weight
       Scale: bytes of new assets in the web build and the native bundle
       Meter: file sizes after optimisation
       Must: ≤ 450 KB total (estimate)
       Plan: ≤ 300 KB
Q-7505 Tag: Motion.HandOff
       Scale: ms of the splash → Home hand-off, plus frame drops on the web
       Meter: performance trace, 3 runs
       Must: ≤ 600 ms, no white flash, no layout jump
       Plan: ≤ 540 ms
Q-7506 Tag: Reliability.NoRegression (it's broken)
       Scale: failing journeys from phase73a, 63 and 66
       Meter: e2e_tester
       Must: 0
       Plan: 0
Q-7507 Tag: Cost.Spend
       Scale: $ of image-model spend for this phase
       Meter: wc_spend or the integration ledger
       Must: 0
       Plan: 0
```
