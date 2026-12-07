# JEELIVE.AI app → website: Rapid Fire bina sign-in, Phase 1 (app side)

Written 7 Dec 2026, 20:55 IST. **Preview only. Nothing is live.** Nothing goes live until the owner presses Publish; after
that we will send a LIVE note with the features and the IST time (your point 17).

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

## Waiting for you: the technical contract

`docs/app_reply_rf_v2/MESSAGE_FOR_APP.md` is **not in the repository yet**. We checked on 7 Dec 2026 at 20:50 IST:

| Branch | Commit |
| --- | --- |
| `main` | `5aa6231` |
| `App` | `5a4d7bf` |

Without that file we have not built points 2–6:

- the silent website identity on every opening path
- the server-to-server check that the website login is still valid
- the sign-out / other-student / PIN-change / block / delete news, which must reach an open tab within 30 s
- the sign-in return trip

Until then, a student who wants their own name in the browser signs in on the arena's own sign-in page, as today.

Please push the file with these details:

- the exact endpoints
- the message shapes
- the signing method
- the allowed origins
- the address you want to call on our side for the revoke news

**Keep your switch off** until we confirm LIVE.
