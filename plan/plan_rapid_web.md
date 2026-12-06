# Rapid Fire in the browser (/api/arena) for iPhone, iPad, desktop and laptop — website team's v8 list (6 Dec 2026)
Owner's choices (6 Dec): build in preview, ask before Publish; "Back to jeelive.ai" link only on desktop/laptop
(iPhone/iPad will get the App Store id instead); the browser keeps the cards: in this job, its own pocket.

## Facts checked (not assumed)
- Live and preview serve the same browser copy (same hashed bundles, built 27 Nov). It needs no match link: open
  /api/arena → sign-in page (/api/arena/entry) → mobile + PIN → the Rapid Fire lobby. The website's belief ("only
  friends with a match link") came from the owner's 28 Nov wording and the end card, not from a lock in the code.
- RF1, played in the preview copy with TEST A (9000004281), with no website writes:
  - desktop 1366×768: Solo Sprint 30/30 cards to its summary; Practice Rival duel to its result.
  - iPhone-sized Chromium (390×844, iPhone user agent, touch): the same. Not Safari: no WebKit on this machine, so a
    real iPhone check is the owner's.
- The end card today (`src/rapid/GetTheApp.tsx`, at the end of a duel's result and of the All India daily result):
  - "YOU PLAYED IN THE BROWSER / PLAY IN THE APP / The full Rapid Fire lives in the JEELIVE.AI app", plus Google Play
    on desktop and Android, and "iPhone app coming soon" on iPhone. Wrong for iPhone and laptop, per the website.
- Live answers, read-only and not signed in: /api/rf/dream and /api/rf/mission/me answer 401 ("Sign in"), the same as
  on preview, so they are up. /api/dream and /api/mission/me are the website's own connector addresses (website →
  our /rf/...); its preview 503 comes from its side.

## Pockets (each one is checked at 390/340 and on desktop, then the full runner)
- RF2 End card by device (GetTheApp.tsx only):
  - Android: exactly as now.
  - iPhone/iPad with an App Store link set (switch `stores.ios`): as now, the App Store button.
  - iPhone/iPad without one, and desktop/laptop: no download button. The website's words instead: "JEELIVE.AI app
    abhi sirf Android par hai." and "Rapid Fire aur baaki sab yahin website par chalta hai."
  - Desktop/laptop only: a "Back to jeelive.ai" button → https://jeelive.ai/ (from the app's own website address,
    not hard-coded).
- RF3 "Back to jeelive.ai" on the sign-in page, desktop/laptop only (entry.tsx, in the browser copy only).
- RF4 The browser keeps the cards: first measure what a second opening waits for, then keep only what helps. Cards
  are already kept for the offline Solo Sprint (src/offline).
  - Measured 6 Dec, desktop, preview copy, TEST A, second opening: the lobby is drawn at 1.73 s. The page itself
    takes 0.14 s. Starting the 4.0 MB of code (from the browser's cache) takes about 0.94 s. The website session
    check takes 0.29 s, then the Rapid Fire access 0.29 s. The Rapid Fire list (rf/catalog) is ready at once.
  - Already kept in this browser: the cards (`kept.bank.JEE.v1` + IndexedDB `jeelive-kept-v1`), the Rapid Fire
    list (`cache.rf.catalog.JEE.portrait`) and the profile. The bundles carry a 1-year immutable cache.
  - So nothing about the cards needed building. What remains is the sign-in check, kept on purpose. A possible later
    step, only with the owner's yes because it touches sign-in: start the Rapid Fire access together with the session
    check (about 0.3 s).
- RF5 Rebuild the browser copy (`scripts/build_arena_web.sh`) and check it at /api/arena: RF1 again on desktop,
  iPhone-sized and Android; end card and Back link per device.
- Then: the reply for the website (what is live and when, the end card's final words, address unchanged, a TEST
  account way to check), and the Publish question to the owner. Publish carries all of preview together (Stories, the
  new ring, Redis settings): it is the owner's call.
- Address `/api/arena` does not change.

## Done 6 Dec (preview, not published)
- RF1 direct play checked. RF2 end card and RF3 sign-in Back link built. RF4 measured: nothing to build. RF5 copy
  rebuilt and checked per device.
- Testing agent iteration 193: everything asked passed; its one LOW note (a typed /api/arena/(tabs) mounted Home
  under the lobby) is fixed for every non-Rapid Fire route by src/arenaGate.tsx (navigator screenLayout, arena only).
- Testing agent iteration 194: the gate verified; it found typed unknown paths (/api/arena/nothing-here) and
  /api/arena/_sitemap showed expo-router's own pages (they sat above the root layout; older than this work). Fixed
  by app/+not-found.tsx and app/_sitemap.tsx (same pages, now inside the root layout): the arena sends them to the
  lobby or sign-in; the app shows them as before. Gate check 42/42 at 390 and 340. Two intermittent regression
  suites made deterministic in the tests only (same assertions).
- Reply for the website: docs/app_reply_rf_v1/MESSAGE_FOR_WEBSITE.md.
- Open for the owner:
  - Publish: when, and with everything else in preview.
  - A real-iPhone game and a laptop game before telling the website it is live.
  - Should the Solo Sprint summary also get the end card (with "Back to jeelive.ai" on desktop)?

## LIVE — 6 Dec 2026, 19:58 UTC
- Owner published. Live /api/arena = preview copy (70/70 files). Read-only live checks passed (desktop Back link, iPhone none, typed path → sign-in, Dream/Mission 401 signed out).
- Website did R1–R3. Open: R4 signed-in status codes, R5 real iPhone + laptop game (website, TEST account via owner). Note: docs/app_reply_rf_v1/LIVE_FOR_WEBSITE.md.
