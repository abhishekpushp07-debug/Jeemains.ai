# Rapid Fire with no sign-in wall — Phase 1 (website → app team), 7 Dec 2026 (updated 8 Dec)

## Update 8 Dec (after your guest-play report)
- Done as you asked: more than 120 bounces a minute from one network no longer give an error page. `connect` answers its usual 302 to
  your return address with `guest=1&state=<yours>` (no code). A bad return address / state / challenge is still 400 (never a redirect).
- Owner's answers: guests without Friends, gangs, inbox and duel code — yes, accepted. Open Cups and Store for guests — keep as built,
  on one condition (point 16): please confirm in writing that a guest never wins a real prize in a Cup and never pays real money in the Store.
- Please also confirm the result-screen invitation uses exactly: "Sign up to put your own name on the leaderboard" (point 17).
- The website switch stays Off until your LIVE reply for points 1–18.

Hi team. The website (jeelive.ai) half of "Rapid Fire with no sign-in wall" is built. It is switched off in practice: nothing calls it until you
ship your half, and the website card keeps today's words until the owner flips the Super Admin switch "Rapid Fire: ek hi sign-in" after you say LIVE.
Below: (A) what the website gives you, exactly; (B) the 18 points your half must meet — each one is also the done check.

## A. What the website gives you

Shared secret: the existing `APP_SERVER_KEY` (same value on both servers, already set). Sent in header `X-JL-Relay`. Never in a browser.
Registered return address (exact, no query): `https://jeelive-mobile.emergent.host/api/arena/website-signin`.
Any other return address is refused; to change it, tell us the new exact address first.
JSON answers use the website's usual wrapper: `{"data": <the answer below>, "error": null, "meta": {"api_version": "1", "request_id": "..."}}`;
on an error `data` is null and `error` is `{"code": "http_400", "message": "..."}`. The 200 shapes below are what sits in `data`.

1. Browser bounce — `GET https://jeelive.ai/api/rapid-fire/connect`
   - Query: `return_to` (the registered address), `state` (16–128 chars, A–Z a–z 0–9 _ -), `challenge` (PKCE S256 of your verifier, 43 chars base64url, no padding),
     `prompt` = `none` (default) | `login` | `signup`.
   - Must be a top-level navigation (location change or link). Not fetch, not iframe, not a popup: Safari only sends the website cookie that way.
   - Answer is always a 302 (Cache-Control: no-store, Referrer-Policy: no-referrer):
     - a student is signed in on jeelive.ai in this browser → `return_to?code=<43 chars>&state=<yours>`
     - nobody signed in, or a staff/owner login (staff play as guests) → `return_to?guest=1&state=<yours>`
     - `prompt=login` / `prompt=signup` and nobody signed in → the website's normal sign-in / sign-up page; after it, the student comes back through the
       same door and lands on your return address with a code (or `guest=1` if they gave up).
   - 400 = bad return address / state / challenge. 422 = unknown prompt. More than 120 bounces a minute from one network: the usual 302
     back to your return address with `guest=1&state=<yours>` (no code; the student can sign in a minute later).
   - The website sign-in itself is unchanged; the bounce may quietly renew the website's own cookies, exactly as a normal website visit does.

2. Code swap (server to server) — `POST https://jeelive.ai/api/rapid-fire/exchange`
   - Headers: `X-JL-Relay: <APP_SERVER_KEY>`, `Content-Type: application/json`, no `Origin`.
   - Body: `{"code": "...", "verifier": "...", "return_to": "<the registered address>"}` (verifier 43–128 chars, PKCE alphabet).
   - 200: `{"link": "<43-char link id>", "student": {"id": "...", "name": "...", "mobile": "+91..."}}` (name is "Learner" if the student set none).
   - 400 `This Rapid Fire sign-in code is not valid any more. Ask the website again.` — used already, older than 60 s, wrong verifier, other return
     address, or that website sign-in ended. A code works once: the first attempt with the key spends it, right or wrong.
   - 403 without the key or with a wrong one (does not spend the code).

3. Status check (server to server, the truth) — `POST https://jeelive.ai/api/rapid-fire/check`
   - Same headers. Body `{"links": ["<link id>", ...]}`, 1 to 500 ids per call (422 above 500). Up to 3000 calls a minute.
   - 200: `{"links": {"<link id>": true|false, ...}}`. `true` = that website sign-in is still on. `false` = ended for good (signed out, another
     person signed in on that browser, PIN changed / Forgot PIN / owner PIN reset, blocked, deleted, or expired) — never true again; unknown ids are false.
   - 403 without the key.
   - A link lives exactly as long as the website sign-in it came from. There is no separate Rapid Fire timer.

4. Sign-out notice (website → your server) — `POST https://jeelive-mobile.emergent.host/api/rf/website-signout` (you build this)
   - Headers: `X-JL-Relay: <APP_SERVER_KEY>`, JSON body `{"links_sha256": ["<hex sha256 of a link id>", ...], "reason": "signed_out" | "another_sign_in" | "pin_changed" | "blocked" | "deleted"}`.
   - Sent the moment a website sign-in ends. Retried at +2 s and +10 s only on 5xx, 429 or no answer. Answer 2xx fast.
   - It only ever ends links. If you miss one, your check catches it.

## B. Your half: 18 points (each is a done check)

1. **No sign-in wall.** Opening the arena from anywhere — website card, bookmark, shared link, typed address — never shows a login, PIN or phone screen.
   A browser with no link does one silent bounce (`prompt=none`) and plays immediately as student or guest.
2. **One bounce, no loops.** Bounce at most once per arena load; after `guest=1`, stay guest for that load. Bounce again only on a fresh open, never
   during a match.
3. **State and PKCE.** New random state and verifier for every bounce, kept on your side (httpOnly cookie or your server). On return, reject if the
   state does not match. Swap the code server to server within 60 s, with the key.
4. **Clean address.** The return address removes `code` and `state` at once (redirect to the plain arena). No code, state or link id stays in the
   address bar, history, Referer, analytics or logs.
5. **Link kept safely.** Keep the link id only on your server or in an httpOnly, Secure cookie on your domain. Never in a URL, localStorage or page script.
6. **Right person.** Map `student.id` to the same Rapid Fire player your existing Dream/Mission connection uses. Show the student's own name.
7. **Same browser, new person.** If a swap returns a different student than the one this browser had, the old one is replaced completely: no score,
   name or history of the previous student remains visible or writable.
8. **Sign-out within 30 seconds.** While an arena tab is open, check its link at least every 25 s (batch up to 500 per call) and also before saving
   every score. On `false`, or on the sign-out notice, that browser becomes a guest within 30 s of the website sign-out. A score saved after that
   moment never goes to the student.
9. **Global invalidation.** PIN change, Forgot PIN, owner PIN reset, block and delete end every link of that student on every device (the website
   reports `false` and sends the notice) — your side follows the same 30 s rule.
10. **Notice receiver.** Build `POST /api/rf/website-signout`: check `X-JL-Relay` against `APP_SERVER_KEY` in constant time (401 otherwise), end the
    links whose sha256 matches, ignore unknown hashes, answer 2xx within 2 s, safe to receive twice.
11. **Website or app trouble → guest.** If the bounce, swap or check cannot reach the website, play as guest; never block the game. If no check has
    succeeded for 60 s, the browser plays as guest until a check succeeds or a fresh open bounces again.
12. **Optional sign-in.** A guest sees "Sign in on JEELIVE.AI" (top-level navigation to `connect` with `prompt=login`) and comes back signed in. It is
    always optional; the game never waits for it.
13. **Staff are guests.** Owner/reviewer logins come back as `guest=1`; they play as guests with no staff rights in Rapid Fire.
14. **Guest N.** Every guest gets a permanent, unique, sequential "Guest N", never reused. The same browser (or Android install) keeps its number, and
    gets the same number back after a student signs out there.
15. **Guest play and limits.** Guests play all Rapid Fire modes, matches and leaderboards. Scores are computed on your server only. Guest creation is
    limited per network per hour; normal play limits apply.
16. **Guest boundaries.** Guests never get phone, PIN, Dream, Mission, rank tools, website mocks, prizes, admin rights or paid AI.
17. **Sign-up offer.** Guests see "Sign up to put your own name on the leaderboard" (`connect` with `prompt=signup`). The new account starts fresh;
    the Guest N history stays with Guest N.
18. **Nothing else changes, then LIVE.** Android Play Store / app links, existing app sign-ins, Dream, Mission and the Back link stay exactly as today
    (native "Continue with JEELIVE.AI" is Phase 2, not now). Before saying LIVE, run on a real laptop (Chrome) and a real iPhone (Safari), TEST
    accounts only, never a real student: points 1, 4, 7, 8, 9, 12, 13, 14 and 17, plus "bookmark opens signed in" and "after website sign-out the
    browser gets the same Guest N back". Send us, per device: browser, IST time, and a screenshot of each result. Then reply "LIVE"; the owner turns
    the website switch On and the card reads "Rapid Fire khelo" (signed in) / "Rapid Fire khelo, no sign-up needed" (everyone else).

Questions about the website half: reply to this message; the website does not change anything on your side.
