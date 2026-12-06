# Rapid Fire on the website (2026-12-05, preview; the owner publishes)

Owner: "complete pipeline but only for desktop and laptop and ios not android mobile. Android mobile jaisa hai waisa hi rhega."
Choices (ask_human): plain link, no ticket ("bina sign in ke bhi chale, sidha chale"); header button + iPhone QUIZ orb + Home card +
result link; Android tablet = Android phone (Google Play); name stays "Rapid Fire" (QUIZ only on the bottom-bar orb); the app's
browser Rapid Fire asks for mobile + PIN on its own page (`/api/arena/entry`) and the owner said that is fine.

## The one rule (frontend/src/lib/rapidFire.js)
- `IN_BROWSER = !ANDROID` (ANDROID from lib/appFirst.js, bot-safe). Laptop / desktop / iPhone / iPad (and bots) -> `ARENA` =
  `https://jeelive-mobile.emergent.host/api/arena`, same tab, no target. Android phone + tablet -> `PLAY_STORE`, new tab, every
  attribute exactly as before (aria-label, title, rel).
- `rapidLink()` / `rapidTitle()` used by `RapidFireMark` (BottomTabs.js, header + bottom orb) and the For you item (HomeParts.js).
- BottomTabs.js re-exports PLAY_STORE so AppFirst.js keeps importing it from there.

## New on non-Android only
- `components/home/RapidFireCard.js` + `rapidfire.css` (own rf-* classes): Home (after ChoiceCard) and landing (after PracticeGrid,
  testId `landing-rapid-fire-card`). Royal-blue orb, spinning diamond (quiz-spin), gold "Play now". <=360 px: pill under the text.
- Results.js: `results-rapid-fire` "Revise in Rapid Fire" in `results-review-shortcuts`.

## Changed text (consequence, not scope creep)
- AppleRapidDialog: iPhone / iPad Rapid Fire no longer shows the dialog; a Google Play badge (switch On) now says
  "JEELIVE.AI app abhi sirf Android par hai." / "Rapid Fire aur baaki sab yahin website par chalta hai." Admin note + AppFirst comment.

## Proof (all disposable bridges, DBs dropped; arena + Play Store were stand-in pages, nothing reached the live app)
- tests/ui_rapid_web.py 81/81 (6 devices) via tests/runners/rapid_web_ui.sh; testing agent iteration_336 186/186
  (tests/ui_rapid_web_t1.py, 8 setups, light + dark, reduced motion, App-first On).
- tests/ui_af314.py 80/80 (apple() rewritten for the new rule); ui_rapid260 16/16, ui_quiz313 17/17, ui_quiz_t1_313 48/48 now run
  as Android via tests/android_ua.py (CDP UA override + PostHog /flags stub: the preview PostHog script 401s only on Android UA).
- Production build in a copy: exit 0, prerender 13 pages, main JS +42 B gzip.

## Known edges
- Android tablet in Chrome "desktop site" mode sends a Linux UA -> gets the browser arena link (it still works there).
- At 800-820 px neither header nor bottom-bar mark is visible (existing CSS); For you item (+ the card on iPad) carries it.


## Safari-engine check, 2026-12-06 (owner: "Mujhe iphone nahi hai" -> plan Phase 1-5 approved; NO app code changed)
- Engine: Playwright WebKit 27.2 in /pw-browsers (`playwright install webkit` + `install-deps webkit`). Not a real iPhone: no notch,
  real keyboard, iOS fonts, Safari toolbar, and it paints on the CPU (no GPU).
- Phase 2 `tests/ui_rapid_ios.py` via `tests/runners/rapid_ios_ui.sh` (analysis_bridge196, port 8788): 109/109. iPhone 15, iPhone SE
  (320), old iPad ("iPad" UA), new iPad (Mac UA + 5 touch points), Mac Safari. Cards, QUIZ orb, For you, result link -> same-tab arena;
  switch On: Play badge -> new Apple card on iPhone / iPad, Google Play new tab on Mac.
- Phase 3 `tests/ui_ios_journeys.py` via `tests/runners/ios_journeys_ui.sh` (sol_bridge328, port 8806; that bridge KEEPS its DB, the
  runner drops this run's): 76/76. Landing, login (phone `tel`, PIN numeric keypad), sign-up, free mocks, AITS; 3-question High Chance
  paper (no AI): Start -> Begin -> A -> reload keeps A (server) -> submit -> score -> Revise in Rapid Fire -> solutions.
- Phase 4 `tests/ui_arena_ios_live.py` (READ-ONLY, 3 page views of the LIVE app page, nothing typed): 12/12. /api/arena -> /api/arena/entry
  sign-in (phone `tel`, PIN numeric), no page errors / sideways scroll. 401 auth/refresh is normal signed out. Game play NOT checked.
- Re-run after the <=360 px card CSS: tests/ui_rapid_web_t1.py 186/186.

## Findings for the owner (none acted on)
1. Result page in WebKit: ~6-10 frames/s (max gap 574 ms); with CSS filter / backdrop-filter off: 62. Chromium: 61. Not one culprit:
   ~11 backdrop blurs (a2 tiles, verdict, a2-bar) + header blur + drop-shadows. Same on the production build (not dev tooling). Real
   iPhones blur on the GPU, so the real effect is UNKNOWN. Probes: /root/p2/probe_ipad_result{3..7}.py.
2. 768-1023 px (iPad portrait, small laptops): `.header-nav .header-rapid{display:none}` (app-theme.css:67, older CSS) so the main menu
   has no Rapid Fire there (book 5.3 #2); For you item + Home card still carry it. DONE 2026-12-06 (plan Phase 1 below; the owner's
   plan gives Android TABLETS the button too, to Google Play; Android phones unchanged).
3. Apple card on iPhone: the title and line end with a lone "hai." FIXED 2026-12-06 (text-wrap: balance on .apple-rapid-card h2, p).
4. App side: the arena sign-in page has no link back to jeelive.ai (book 5.1 says Home in its bar after sign-in; not checkable here).

## Plan Phase 1, 2026-12-06 (owner pasted plan/plan.md + "Phle tum sb bna lo tb app se bnwaunga pipeline taki data mile tumko")
- Pocket A, header button at 768-1023 px. lib/rapidFire.js `HEADER_MID` = not (Android UA with "Mobile"); Shared.js HeaderNav adds
  class `header-rapid-mid` when HEADER_MID and imports '../rapidfire.css' (was only imported by the Home/Landing card); rapidfire.css:
  768-1023 show `.header-nav .header-rapid.header-rapid-mid` (beats app-theme.css:67, left as is); 768-819 icon only (span hidden,
  padding 0 9px, img flex:none + max-width:none, else the icon collapses to 0 px). Measured first (/root/p2/probe_mid_fit.py): with
  the label the nav grows 49 -> 70 px at 768-800; from 820 it fits (39 px spare). iPad/laptop -> arena same tab; Android tablet ->
  Google Play new tab; Android phone upright or sideways (851/915 px) -> no header button, as before. 767 and 1024+ unchanged.
- Pocket B, warm-up. lib/rapidFire.js `warmArena(signedIn)`, called from Header: useEffect(()=>{warmArena(!!user);},[user]). Not
  Android + signed in: 1.5 s after load (and after every new sign-in) adds <link rel=dns-prefetch> + <link rel=preconnect> to
  https://jeelive-mobile.emergent.host (data-rapid-warm); pointerover / touchstart / focusin on a Rapid Fire link re-warms, at most
  once per 8 s, old tags removed; sign-out removes the tags and stops it. No request, no data. Benefit NOT measured (small).
- Pocket C, note for the app team: /app/docs/app_reply_v8/MESSAGE_FOR_APP.md (Hinglish; no contact section, per the owner). Claims
  only in the owner's plan (match-link-only browser play, direct entry = app's remaining work) are written as "owner ke mutabik".
- Proof (disposable bridges, DBs dropped; arena + Play stubbed): tests/ui_rapid_mid.py via runners/rapid_mid_ui.sh 96/96 (15 setups);
  tests/ui_rapid_warm.py via runners/rapid_warm_ui.sh 38/38; after both pockets: ui_rapid_web 81/81, ui_rapid_ios 111/111, ui_af314
  80/80, ui_rapid260 16/16, ui_quiz313 17/17, ui_rapid_web_t1 188/188, ui_quiz_t1_313 47/48 (timing, below). Testing agent
  iteration_337 (its walk tests/ui_rapid_mid_t1.py): 92/94, both misses = the sign-out redirect below; then its warm-up note fixed.
- NOT checked: a real device; signing out and back in on the same page re-warming 1.5 s later (code reading only: `was` flag).
- Findings (none acted on): (a) sign-out from /home lands on /login?next=%2Fhome, not / (Protected's Navigate races nav('/') in
  Header.signOut; older than Phase 1; auth pocket, owner decides). (b) Minor test quirks, older tests left as is: ui_rapid260 "gem
  stands out above the bottom bar" measures the SPINNING gem (fails near 90 deg; orb + upright gem identical with/without Phase 1
  CSS, /root/p2/probe_gem2.py); ui_quiz_t1_313 "22.5 deg per 0.5s" has screenshots inside the sampling loop (first steps jitter,
  later steps 22-23 deg exactly).
- Next: Phase 2 only after the app team's changes are live (read-only checks). Phase 3 items each need the owner's own plan.

## WebKit test lessons (for later walks)
- Playwright route handlers with two parameters get (route, request): never use `async def h(route, ctx=ctx)`.
- Tests must REQUIRE the element they act on (a conditional `if count():` let a missing landing card pass silently, 6 Dec).
- WebKit reports navigator.maxTouchPoints 0: new-iPad walks need the init script (5). Old iPad descriptors use the "iPad" UA.
- Heavy pages paint at a few frames/s: Playwright's "stable" wait times out. Scroll with element.scrollIntoView, picture with
  page.screenshot(clip=box), give taps 60 s.
- Answer radios are 1 px inside label.answer-option: tap the tile's centre with page.touchscreen.tap (mouse.click on Mac).
- Phones: the navigator (with player-submit-button) is folded; submit via player-next ... player-finish.

## Header QUIZ orb (2026-12-06)
- Desktop / laptop (HEADER_ORB = !ANDROID && !APPLE) show the bottom bar's orb + QUIZ in the header; all tablets/phones keep the old
  button. Fixed 36px box so the nav pill (51px >=1024, 49px below) never grows. Walk: tests/ui_header_orb.py via runners/signin_ui.sh.
- Measuring tip: dev build wraps text in extra spans (display:contents, 0x0 box). Measure a label with a Range over its text node.

