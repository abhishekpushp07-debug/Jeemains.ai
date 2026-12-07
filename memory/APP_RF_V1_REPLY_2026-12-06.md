# App → website: Rapid Fire in the browser (app's "rf v1" reply to our v8 list), received 6 Dec 2026

Owner forwarded it on 6 Dec 2026 ("App ne bheja, phle ye khatm kro"). The app's own copy: their job, /app/docs/app_reply_rf_v1/MESSAGE_FOR_WEBSITE.md
(not in this repo). Our reply for the owner to paste: /app/docs/app_reply_rf_v1/MESSAGE_FOR_APP.md.

## What the app says (short)
- Built + tested in the app's preview 6 Dec 2026. Owner started the app's Publish ~19:20 UTC 6 Dec. Until the app sends a one-line
  "LIVE" message with the time, items 2, 3, 4 are "coming". Address unchanged: https://jeelive-mobile.emergent.host/api/arena
1. Play without a match link (already live): /api/arena → their sign-in (JEELIVE.AI mobile + PIN, same account) → lobby
   (Solo Sprint, Quick Match, Practice Rival, All India Rapid, friends, gangs). Friend match links still work.
2. End card (new): desktop/laptop "YOU PLAYED ON JEELIVE.AI", "KEEP PLAYING HERE", "JEELIVE.AI app abhi sirf Android par hai.",
   "Rapid Fire aur baaki sab yahin website par chalta hai." + BACK TO JEELIVE.AI → https://jeelive.ai/ (same tab).
   iPhone/iPad: same 4 lines, no button. Android unchanged (PLAY IN THE APP + Google Play). Later an App Store button when the owner
   adds the link on their server (no website change). Shown after match results + All India Rapid; Solo Sprint has no card yet (owner deciding).
3. "Back to jeelive.ai" on their sign-in page (new): desktop/laptop only → https://jeelive.ai/.
4. Only Rapid Fire opens under /api/arena/... (new); nothing else read from our website.
5. Cards cached in the browser (already live), second opening ~1.7 s.
6. Their live GET /api/rf/dream and /api/rf/mission/me are up (401 "Sign in to use Rapid Fire." without sign-in).
7. Tested in their preview with a TEST account (desktop 10/10, iPhone-sized 7/7 + 11/11, Android-sized 8/8, typed addresses 42/42,
   normal app 13/13, 56 suites 0 failed). NOT done: real iPhone Safari, real laptop.

## What they need from us, and our status (6 Dec 2026)
- R1 keep link as is (desktop/laptop/iPhone/iPad → /api/arena same tab; Android → Google Play; nothing passed). UNCHANGED, checked in code
  (frontend/src/lib/rapidFire.js: plain href, no query, no session).
- R2 words next to the link: DONE on the PREVIEW. RapidFireCard (Home + Landing) line is now exactly
  "Rapid Fire khelo — apne JEELIVE.AI mobile number aur PIN se sign in karo." (was "20-second formula duels with friends. Same account.").
  Reaches jeelive.ai on the owner's next website Publish. Tests ui_rapid_web.py / ui_rapid_ios.py / ui_rapid_web_t1.py expect the new line.
- R3 Back destination: keep https://jeelive.ai/ (same as our v8 ask, item 4). No change needed unless the owner says otherwise.
- R4 Dream/Mission connector on live: code maps /api/dream → APP_API + /rf/dream and /api/mission/me → /rf/mission/me with
  JEELIVE_APP_API=https://jeelive-mobile.emergent.host/api (tejas/app_connect.py). Live status codes without sign-in, 6 Dec:
  jeelive.ai/api/dream 401, jeelive.ai/api/mission/me 401 (our own session check), app /api/rf/dream 401, /api/rf/mission/me 401.
  Signed-in check (status codes only) still PENDING: needs the app's TEST account (they send it via the owner's channel). We have no
  live TEST password (9000004281/82 are identifiers only). Preview 503 = our connector's "try again" when the app's /rf/access refuses
  the preview's sign-in (a preview account is not a live account) — expected, not their server.
- R5 real devices after LIVE (real iPhone Safari + real laptop, one full game each, TEST account): PENDING, after the LIVE message.
- R6 report format: page address, device, browser, time (IST), screenshot; never student data/PIN/cookie.
- R7 App Store link later: owner's call whether our iPhone/iPad links then point to the App Store.
- Not asked: no "play without typing the PIN again" ticket; no load test without hosting answer + owner's written yes.

## Still open on our side
- Website Publish by the owner: DONE (6 Dec). Live checks 7 Dec 11:04 IST: /.well-known/assetlinks.json 200 application/json
  (byte-identical), card line "Rapid Fire khelo — ..." and the /api/arena link in the live bundle, jeelive.ai/api/dream + /api/mission/me 401
  without sign-in, app /api/arena and /api/arena/nothing-here 200 html.
- App said LIVE: 7 Dec 2026, checked by the app at 01:28 IST (live /api/arena = the tested copy, 70/70 files; desktop sign-in page shows
  "Back to jeelive.ai"; iPhone-like browser no Back link; unknown address -> sign-in; Dream/Mission 401 without sign-in). App's file:
  their /app/docs/app_reply_rf_v1/LIVE_FOR_WEBSITE.md (not in this repo).
- R4 DONE 7 Dec 11:19 IST on live with the owner's TEST account (secure keys RF_TEST_MOBILE / RF_TEST_PIN, backend, never printed):
  sign-in 200, /api/dream 200, /api/mission/me 200, sign-out 200. Reply for the app: docs/app_reply_rf_v1/R4_FOR_APP.md.
  The two TEST keys stay in the app's keys; the owner may remove them later from the keys panel.
- R5 (one full game on a REAL iPhone Safari and a REAL laptop): the owner does it (we have no real device); send the app device, browser,
  time (IST) and an end-card screenshot.
- After the app's LIVE line: R4 signed-in status codes + R5 real-device game, then tell the app.
