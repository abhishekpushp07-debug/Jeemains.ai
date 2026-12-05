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
