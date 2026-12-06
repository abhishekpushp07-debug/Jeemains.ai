# Sign-out landing + homepage sign-in pop-up (2026-12-06, preview; the owner publishes)

Owner's words (6 Dec): "Sign-out Landing: Make signing out from any page land on the public home page instead of the login page.
Lekin mobile pr . Website on desktop and laptop and safari pr." Then (ask): public homepage with the sign-in at the top right ONLY on
Android (phone or tablet, as today, no pop-up); everyone else (desktop, laptop, Safari, anything else): "our beautiful homepage, and after
5 seconds of opening the beautiful homepage, a pop-up will come requesting sign-in/sign-up. They can also ignore it, and then that
pop-up will disappear." Choices: today's homepage (not the Android glimpse Home) + pop-up; "Mobile number + PIN form pop-up mein; Niche
ek sign up ka button"; after ✕: "Har baar homepage par"; owner / reviewer signing out of Content Studio / Super Admin: "Owner login page
par, jaisa abhi".

## Pocket 1, sign-out -> '/'
- Cause: React Router 7 runs every navigation as a transition, so logout()'s commitUser(null) renders first, still on /home, and
  Protected's <Navigate to=/login?next=...> wins over Header.signOut's nav('/'). Every device, every page that needs sign-in.
- Files: lib/signOutHome.js (new: leaving(path) / stay() / leavingHere(path)); components/Shared.js Header (signOut marks the page,
  clears it on Cancel or an error; an effect clears it once '/' opens or a user is set); App.js Protected: one line after the glimpse
  line: `if (!user && !staff && leavingHere(loc.pathname + loc.search)) return <Navigate to="/" replace />`.
- Unchanged: staff pages (owner login with ?next=), a lapsed session or later visit still -> /login?next=, the Android glimpse (switch
  On: Home again, as before), sign-in itself, lib/auth.js, the backend. Android switch Off now -> '/' (public homepage, no pop-up).

## Pocket 2, the homepage sign-in pop-up
- Files: components/home/SignInNudge.js (in Landing, tiny: !ANDROID && !BOT, signed out; 5 s from the moment the visit is known to be
  signed out, also right after signing out on '/'; ✕ resets on the next visit / sign-in), components/home/SignInPop.js (lazy chunk,
  portal: mobile number (+91) + 4-digit PIN -> POST /auth/phone (same as /login) -> setUser -> /home; Forgot PIN; "New student? Sign up"
  -> /signup; the login page's PIN / privacy notice; ✕, Esc, or a pointerdown anywhere outside closes it and that tap still works),
  components/home/signinpop.css (sp-* only; right card 384 px, 24 px from the edges; phones <768: bottom sheet; opaque in dark;
  inputs 16 px+ so iPhone does not zoom; note + helper 11 px; reduced motion = no animation), lib/appFirst.js: `BOT` now exported (one
  word), Landing.js: one line. The 5 s restart on every opening of '/' (useLocation().key; the logo clicked on '/' too; '/' has no #links).
- Not in the prerendered HTML (plain Node, no JS); production build: pop chunk 1.7 KB JS + 1.0 KB CSS gzip, loaded at 5 s; main JS
  130,090 gzip (+714 incl. Phase 1), main CSS 95,251 gzip (+77).

## Proof (disposable tests/signin_bridge.py DBs, each dropped; arena / Play / PostHog stubbed)
- tests/ui_signout_home.py 105/105; tests/ui_signin_pop.py 295/295 (both via tests/runners/signin_ui.sh <walk>; shared parts
  tests/signin_walk_kit.py). Testing agent /app/test_reports/iteration_338.json: no product bugs; its LOW items (logo on '/', 10 px text)
  fixed. Its own walk: tests/ui_signin_t1.py. Regression: rapid_web 81, rapid_mid 96, rapid_warm 38, ios_journeys 76, af314 80, quiz313 17,
  quiz_t1 48, rapid_web_t1 188, rapid_ios 111 all pass; rapid_ios got a test-only calm_pop() (after a signed-out homepage opens it waits for
  the pop-up and closes it with ✕, as a student would; before it a slow WebKit tap landed after 5 s under the card); rapid260 gem check =
  the known spinning-gem timing quirk.
- NOT checked: a real iPhone / iPad (keyboard over the bottom sheet, autofill), real students' accounts, production.

## Findings, not acted on
- /login's PIN box was 14 px (iPhone Safari zoomed in on tap). FIXED 2026-12-06: PIN boxes on /login, /signup, /forgot-pin are 16 px.
- The preview's CDN (Cloudflare /cdn-cgi/challenge-platform) starts a blob: worker on every full page load; WebKit can report
  "blob ... due to access control checks" when the next page loads mid-way. Not the app; the kit counts it apart (NOTE lines).
- WebKit (/pw-browsers/webkit-2370) disappeared after an environment restart: reinstall with
  `PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python -m playwright install webkit` (test tool only).
