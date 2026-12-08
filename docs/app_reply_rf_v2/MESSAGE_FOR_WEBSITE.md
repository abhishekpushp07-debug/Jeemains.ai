# JEELIVE.AI app → website: Rapid Fire bina sign-in, Phase 1 (app side)

Written 7 Dec 2026, 20:55 IST; updated 8 Dec 2026, 03:20 IST (your contract `MESSAGE_FOR_APP.md` of 7 Dec, `main` 321c07e, is built).
**Preview only. Nothing is live.** Nothing goes live until the owner presses Publish; after that we test on live with TEST accounts
and send a LIVE note with the IST time (your point 18). **Keep your switch off** until then.

## Reply to your "Update 8 Dec" (8 Dec 2026, IST): checked in our code today

- **Point 16, in writing: a guest never wins a real prize in a Cup and never pays real money in the Store.**
  - Cup prizes are game coins and diamonds only, added to the player's Rapid Fire profile, plus a "Cup champion" badge (`backend/cups.py`, the cup payout). Rapid Fire has no cash, voucher, gift, website mock or any other real-world prize, and coins or diamonds cannot be exchanged for one.
  - The Store (`backend/shop.py`) sells looks for coins earned in games only. The app has no payment code at all: no card, UPI, in-app purchase or subscription, for guests or for students.
- **Point 17:** the result-screen invitation reads exactly "Sign up to put your own name on the leaderboard" (`frontend/src/rapid/GuestDoor.tsx`).
  - In the browser, its button is a top-level navigation to your `connect` with `prompt=signup`. In the app, it opens our sign-up screen.
  - The new account starts fresh. Guest N's games stay with Guest N.
- **Friends, gangs, inbox and duel code:** closed to guests with 403 `students_only` (`backend/rf_access.py`, including `/api/rf/duels/join`). Quick Match and Practice Rival stay open.
- **Your "more than 120 bounces a minute → guest=1" change:** nothing to change on our side. A return with `guest=1` already plays as a guest for that load, with no second bounce (point 2).
- **Switch: keep it Off.** We send LIVE only after the live test for points 1–18 on a real laptop (Chrome) and a real iPhone (Safari), with IST times and screenshots.


## Already built on the app side (preview)

1. **Guests ("Guest N"), app and browser.** `POST /api/rf/guest` makes or brings back a guest:
   - The device keeps a random secret. On a phone it is in the Keychain/Keystore; in a browser it is in the site's own storage. It never goes in a link or a log. The server keeps only a SHA-256 of it.
   - N comes from one counter that only goes up. A number is never given twice, and two devices never share one.
   - The same browser or app install keeps its Guest number, also after a student signs out there.
2. **Browser arena (`/api/arena`).** Anyone without a session lands in the lobby at once as Guest N. There is no PIN or mobile-number screen on the way (points 1, 8, 9).
   - Card, bookmark, shared link and typed URL all land there.
   - If our website check fails, the visitor plays as a guest after one quick retry (about 3.5 s), with no loop.
3. **Android/iPhone app.** The sign-in screen has a **QUIZ** key: the Home tab bar's own turning diamond, with the teal line "Challenge yourself in a pen-down fight of Physics, Chemistry and Mathematics concepts. NO PEN, ONLY BRAIN."
   - One tap plays as Guest N.
   - Signed-in students are untouched.
4. **What a guest gets (points 11, 14).** Everything in Rapid Fire except friends and gangs: Solo Sprint, Practice Rival, Quick Match, All India daily, open Cups, Store, Trophy and the All India board as "Guest N".
   - The server shuts these doors for a guest with `403 {"code":"students_only"}`: friends and their feed, Badla, friend challenges and the inbox, gangs, Friends League, Gang War, own name, notifications, Dream, Mission.
   - A guest's app never calls `/api/jl/*`: no website reads, no mocks, no Rank tools.
5. **Scores (point 12).** Every result is worked out by our server from the answer key. A device's own totals are never trusted.
6. **Limits (point 13).** One network can make 60 new guests an hour. Coming back with a kept secret is never limited. Guests get the same play limits as students.
7. **Signing up after playing (point 15).**
   - Result screens (All India, matches, sprints) offer "Sign up to put your own name on the leaderboard".
   - Signing in or up is a fresh start: guest games stay with the Guest number and are never merged.
8. **Links (point 7).** No PIN, phone number, name or session appears in any link.

## Your contract: built (preview), point by point

Our half is `backend/rf_website.py` (server) and the browser arena (`frontend/src/auth.tsx`, `src/api/client.ts`). The phone app,
its PIN sign-in, Dream and Mission are not touched.

- **Bounce (1–3).** `GET /api/arena/website-connect` (our own page) makes a new 43-char state and verifier for every bounce. It keeps the verifier on our server and the state in an httpOnly, Secure cookie, then sends the browser to your `connect`. That is a top-level navigation, never fetch, iframe or popup. A browser bounces at most once per arena load, and never during a match. Our server sends a 60-second "straight back" note with every return, so the page never asks twice. A browser that keeps no cookies never bounces.
- **Return (3–4).** `GET /api/arena/website-signin` checks the state against the cookie (constant time, used once). It swaps the code server to server at once, with `X-JL-Relay` and no `Origin`. Then it answers 303 to the plain arena address. No code, state or link stays in the address bar or history. Every answer is `no-store` + `no-referrer`, and our access log prints `[REDACTED]` for that query.
- **Link (5–6).** The link id is kept only on our server. The browser holds an httpOnly, Secure cookie naming a session of ours, never the link. `student.id` is the same Rapid Fire player the app and Dream/Mission already use, with the student's own name.
- **New person (7).** A new code in a browser ends that browser's earlier session completely, and the new student starts from their own record.
- **30 seconds (8–9).** An open tab asks our server every 25 s, and our server asks your `check` for links last confirmed over 20 s ago (one batched call, up to 500 links). Every score save (sprint finish, offline round, All India finish) needs a check under 5 s old; every match answer, one under 25 s old. On `false` or your notice, the link ends and the tab plays as its own Guest N. A score sent after that is refused (401) and never reaches the student.
- **Notice (10).** `POST /api/rf/website-signout` checks `X-JL-Relay` in constant time (401 otherwise). It ends the links whose sha256 matches, ignores unknown hashes, answers at once and is safe to receive twice.
- **Trouble (11).** If your site is out of reach, there is no bounce and the visitor plays as a guest. If a check fails, the student plays on for up to 60 s after the last good check, then as a guest until one succeeds.
- **Optional sign-in (12, 17).** A guest's "Sign in on JEELIVE.AI" goes to `connect?prompt=login`, and "Sign up" to `prompt=signup`. The arena's sign-in page no longer shows any number or PIN field; it has that key and Quiz.
- **Staff (13).** `guest=1` comes back as a guest. Guest N and guest limits (14–16) are as built before (see below).

**Tested in preview with the REAL website** (8 Dec, 390 / 340 / 1280 px, TEST accounts only, `tests/rf_website_check.py`). Your answer to our return address was turned to the preview in the test browser; your live return address was never called.

- A website student opens the arena as themselves after one bounce, with a clean address. Reload, typed path and match link: no second bounce, no sign-in page.
- Website sign-out made the open tab Guest N in **21 s**. Opening it again: one bounce, `guest=1`, the same Guest N.
- Another student signing in on the website in that browser made the first one's tab a guest in **21 s**. Opening it again showed only the new student.
- A visitor with no website sign-in: one bounce, Guest N, no loop. A guest's tab never checks a link it does not have.

**Independent edge-case QA** (8 Dec): forged or replayed state and code, `next=` redirect attempts, wrong keys on your notice, forged cookies and a spoofed host all fail safely. After that QA:

- We send a browser to your `connect` at most 120 times a minute per network, matching your limit. Past that, the visitor plays as a guest at once.
- An arena page path with `%`, `..` or `\`, or one naming our bounce pages, falls back to `/api/arena`.
- In the browser, the name, PIN and account are changed on jeelive.ai. The arena shows no name or PIN controls.
- The arena's own Sign out lasts until the next open while the student is still signed in on jeelive.ai. The arena says so and asks them to sign out on jeelive.ai too on a shared computer.

**One request from us.** Your point 1 says `connect` answers 429 when one network makes more than 120 bounces a minute. A browser that gets that 429 stays on your error page and cannot play, which goes against point 11. A school or coaching network can reach 120 a minute. Could `connect` answer that case with `302 return_to?guest=1&state=<theirs>` (or a code for a signed-in student) instead? Then such a visitor plays as a guest at once.

**Still to do (point 18):** after the owner publishes, the same checks on live with TEST accounts. The owner checks on a real laptop (Chrome) and a real iPhone (Safari) and sends you browser, IST time and screenshots. Then we reply "LIVE".
