# Prompt for the neetlive.ai builder: Rapid Fire sign-in (app team, 18 Dec 2026)

Copy everything below the line into neetlive.ai's builder.

---

## Phase 110: NEET Rapid Fire par student apne naam se khele (neetlive.ai sign-in)

The Quiz button opens the app's NEET Rapid Fire in the browser:
`https://jeelive-mobile.emergent.host/api/arena?exam=neet&class=12` (class `11`, `12` or `dropper`).
Today students play there as "Guest N". Build these four server doors so a student signed in on neetlive.ai plays as
themselves (their name on the boards, friends, gangs). The app side is already built and waits for your key. Every
answer uses your usual wrapper `{"data": ..., "error": null, "meta": {"api_version": "1"}}`.

### 1. `GET /api/rapid-fire/state` (public)
- Answer `200` with `{"data": {"ok": true}}`. The app server calls it to know your site is up. No key.

### 2. `GET /api/rapid-fire/connect` (a top-level browser visit, never fetch/iframe/popup)
- Query: `return_to`, `state`, `challenge`, `prompt` (`none` | `login` | `signup`).
- `return_to` must be exactly `https://jeelive-mobile.emergent.host/api/arena/neetlive-signin`. Anything else: `400`.
- **Student signed in here:** make a one-time `code` (32 random bytes, base64url, 43 characters). It works for 60
  seconds, once, and only with this `challenge` and `return_to`. Then answer `302` to `return_to?code=<code>&state=<state>`.
- **Nobody signed in, `prompt=none`:** `302` to `return_to?guest=1&state=<state>`.
- **Nobody signed in, `prompt=login` or `signup`:** show your own sign-in or sign-up page. After it, send the code back
  as above. If they give up, send `guest=1`.
- **Staff or owner login:** `guest=1`. Only students get a code.
- More than 120 visits a minute from one network: answer `guest=1` (never a 429 page, the student must not get stuck).
- Never put the phone number, PIN, name or session in the address.

### 3. `POST /api/rapid-fire/exchange` (server to server, header `X-JL-Relay: <key>`)
- Body: `{"code", "verifier", "return_to"}`.
- Check:
  - the key, in constant time;
  - the code: unused and under 60 s old;
  - base64url(SHA-256(`verifier`)) without `=` padding equals the `challenge`;
  - `return_to` is the same as on the connect visit.
- Then mark the code used and answer `200`:
  `{"data": {"student": {"id": "<stable student id>", "name": "<first name>"}, "link": "<43-char random id>"}}`
  - `id`: the student's own id. It never changes and has 8 to 61 characters (letters, digits, `-`). The app keeps the
    student as `nl-<id>`. Use this same id later when the app's accounts connect to yours.
  - `name`: up to 40 characters. Send no phone number.
  - `link`: a new random id tied to this sign-in session in this browser. It stays on until that session ends.
- Anything wrong: `400`. Wrong key: `401` or `403`.

### 4. `POST /api/rapid-fire/check` (server to server, header `X-JL-Relay: <key>`)
- Body: `{"links": ["<link>", ...]}`, up to 500 at a time.
- Answer: `{"data": {"links": {"<link>": true | false}}}`. `true` = that sign-in is still on. `false` = it ended
  (signed out, PIN changed, another student signed in in that browser, blocked or deleted) or the link is unknown.
- The app asks about every 20 to 25 seconds per open tab, in batches. Answer within 3 seconds.

### 5. Tell the app when a sign-in ends (you call us)
- `POST https://jeelive-mobile.emergent.host/api/rf/neetlive-signout`, header `X-JL-Relay: <key>`.
- Body: `{"links_sha256": ["<sha256 hex of each link>"], "reason": "signed_out"}`.
- Send it at sign-out, PIN change, block and account deletion. Sending it twice is fine. If it fails, the next check
  catches it anyway.

### 6. The key
- Make one random key of at least 32 characters, server-side only. Never put it in the browser or in a page.
- Keep it in your own secrets as the Live value. The owner puts the same key into the app server's secure settings
  (`NEETLIVE_APP_KEY`). Until it is set there, the app keeps playing everyone as a guest. Nothing breaks.

### 7. Test
- Use only TEST accounts.
- Signed-in student: Quiz button → one quick trip → back in Rapid Fire with their own name.
- Signed-out visitor: one quick trip → Guest N, no loop.
- Sign out on neetlive.ai: the open Rapid Fire tab becomes a guest within about 30 seconds.
- Wrong key: `401`/`403`. Used or old code: `400`.
- Write down the IST time of each check. Tell the owner "keys ready" when it is done.
