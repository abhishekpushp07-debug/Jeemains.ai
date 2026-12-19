# Phase 112 · Quiz button opens the app's NEET Rapid Fire (JeeLive model)

Phase version: phase-112
Context (19 Dec 2026): the app team built a NEET browser Rapid Fire: `https://jeelive-mobile.emergent.host/api/arena?exam=neet&class=12`, where `class` is 11, 12 or dropper. It has guest play only for now, "Back to neetlive.ai" at the end, and an app card on Android. Guests are limited to 60 new per network per hour. Two things are still pending:
- **It is live only after the app team's next Publish.** Until then, the live link opens the JEE Rapid Fire. A read-only check on 19 Dec got 200 with the generic arena shell titled "JEELIVE.AI".
- **The Play Store listing** (`com.emergent.jeelivemobile.kt2g15`) is still titled "Jeelive.ai: JEE Mains & BITSAT" (checked 19 Dec).

There is no iPhone app, so there is no App Store button.

NeetLive's Quiz / Rapid Fire button (`lib/rapidFire.js`, `lib/appLinks.js`) opens:
- on a browser device: `REACT_APP_RAPID_FIRE_ARENA_URL`;
- on Android: `REACT_APP_PLAY_STORE_URL`.

Both are empty, so the button is hidden.

**CTO decisions:**
1. The code adds the student's class to the arena link; the configured value holds only the base `…/api/arena?exam=neet`.
2. On NeetLive, Android falls back to the browser arena while no Play Store link is set, so NEET students on Android can play now instead of seeing no button.
3. The owner sets the arena value only after the app team confirms that the NEET arena is live on their live host. The Play Store value is set only once the listing shows the NEET / Witcircle app.

## Functional requirements
- REQ-748 [event] When a student taps the Quiz / Rapid Fire button on NeetLive, the system shall open the arena base with `class` added: 11, 12 or dropper from the student's `class_level`, or 12 when signed out or unknown. Every other query part shall be kept unchanged.
- REQ-749 [state] While `REACT_APP_PLAY_STORE_URL` is empty and the arena address is set, Android devices on NeetLive shall open the browser arena too.
- REQ-750 [state] While both addresses are empty, the Quiz / Rapid Fire button shall stay hidden exactly as today.
- REQ-751 [always] No App Store button shall appear. The JeeLive behaviour (Android → Play Store, the arena unchanged, no class added) shall be unchanged.
- REQ-752 [always] The link shall carry nothing of the student's session, phone, PIN or name, only `exam` and `class`.
- REQ-753 [always] The docs (PENDING_OWNER, APP_GO_LIVE) shall give the owner the two values and the order:
  1. the app team publishes and confirms the NEET arena on live;
  2. the owner sets `REACT_APP_RAPID_FIRE_ARENA_URL = https://jeelive-mobile.emergent.host/api/arena?exam=neet` and redeploys;
  3. the owner sets the Play Store value later, when the listing shows NEET / Witcircle.

## Quality requirements
```
Q-120 Tag: Correctness.QuizLink
     Scale: Quiz button opens with a wrong/missing class, a session value in the URL, or shows on NeetLive with both addresses empty
     Meter: unit tests (lib/rapidFire.test.js extended) + a preview walk with a stand-in arena value set only in a test build
     Must: 0
     Plan: 0
Q-121 Tag: Regression.JeeLive
     Scale: JeeLive Rapid Fire link / Android Play Store behaviour changed
     Meter: JeeLive-profile unit tests
     Must: 0
     Plan: 0
```

## Addendum 112b (19 Dec 2026) · built-in NEET arena address
The owner skipped the secure card twice. The arena is published and verified NEET (title "NEET Rapid Fire", PCB content), and the address is public, not a secret. So:
- REQ-752 [ubiquitous] The NeetLive site config shall carry the default arena address `https://jeelive-mobile.emergent.host/api/arena?exam=neet`. A non-empty `REACT_APP_RAPID_FIRE_ARENA_URL` still overrides it.
- REQ-753 [ubiquitous] The JeeLive profile shall keep no built-in arena address, so its behaviour is unchanged.
- The Play Store stays empty, so Android opens the browser arena. There is still no App Store button.
- Owner step: Redeploy only.
