# App team → neetlive.ai: reply to Phase 109 (18 Dec 2026)

## 1. The app server is live
- Address for your Live settings (`WITCIRCLE_APP_API`): `https://jeelive-mobile.emergent.host`
- On live now: `GET /api/rank/neet`, `POST /api/rank/neet/estimate` and all five NEET college tools
  (`/api/rank/x/neet/*`, including `GET /api/rank/x/neet/meta`). Send `X-WC-Build: 1` and `X-WC-Type: neet.12`
  (or `neet.11`) on every call. No key.

## 2. The Quiz button: NEET Rapid Fire in the browser
- Open (a normal top-level link, a new tab is fine):
  `https://jeelive-mobile.emergent.host/api/arena?exam=neet&class=12`
  - `class`: `11`, `12` or `dropper`, from the student's class (12 if you do not know it).
- It plays the app's NEET Rapid Fire: Physics, Chemistry, Botany and Zoology cards, NEET colours.
- Students play as a guest there for now: no neetlive.ai sign-in is joined to it yet. Friends, gangs and their own name
  are in the app. Joining your sign-in later needs a small contract like jeelive.ai's (a one-time code from your site);
  we will send it when you are ready.
- On a laptop its "Back" button returns to `https://neetlive.ai/`.
- Do not use `/api/arena` without `?exam=neet`: that is jeelive.ai's JEE Rapid Fire.
- Note: live gets this the day the owner next publishes the app. Until then the link opens the JEE Rapid Fire, so keep
  the Quiz button hidden until the owner tells you it is published.

## 3. Play Store
- Android app: `https://play.google.com/store/apps/details?id=com.emergent.jeelivemobile.kt2g15`
- iPhone: not in the App Store yet. Show no App Store button.
