# Phase 113 · NEET Rapid Fire: student plays under their own NeetLive name

Phase version: phase-113 (the app team calls this their "Phase 110 prompt"; our phase110 folder is the cancelled local Quiz, so this is 113).

## Goal
The app team has built their half: the NEET browser arena (`https://jeelive-mobile.emergent.host/api/arena?exam=neet&class=…`) can follow a NeetLive sign-in. NeetLive builds its half, the 4 server doors, plus one secret Rapid Fire key the owner gives to the app. A signed-in NeetLive student then plays NEET Rapid Fire under their own first name. The app never gets a phone number. Guests stay guests.

The doors already exist, inherited from JeeLive (`backend/tejas/rapid_fire_link.py`, `frontend/src/features/RapidFireContinue.js`). On NeetLive they are forced shut today: `APP_API=''` under the witcircle profile, `RAPID_FIRE_RETURN_URLS` is empty, and exchange returns `mobile`. This phase opens them for NeetLive with the app team's NEET contract. JeeLive behaviour stays byte-for-byte unchanged.

Context: product/overview.md, phase107 (app API envelope, X-JL-Relay), phase111 (launch switch `rapid_fire` On), phase112 (Quiz button, class link).

## App team's contract (verbatim facts)
- Return address, exact: `https://jeelive-mobile.emergent.host/api/arena/neetlive-signin`
- Sign-out push: `POST https://jeelive-mobile.emergent.host/api/rf/neetlive-signout`, header `X-JL-Relay: <key>`, body `{"links_sha256": ["<sha256 hex>"], "reason": "signed_out"}`. Sending it twice is fine.
- Every answer uses the `{"data", "error", "meta"}` wrapper.
- Key: random, at least 32 characters, server-only. The owner pastes the same key into the app.

## Functional requirements
- REQ-754 [always] On NeetLive, `GET /api/rapid-fire/state` shall answer 200 with `data.ok = true` in the wrapper. The existing `one_sign_in` field stays as an additive field.
- REQ-755 [always] On NeetLive, the only accepted return address shall be the built-in `https://jeelive-mobile.emergent.host/api/arena/neetlive-signin`. A non-empty `RAPID_FIRE_RETURN_URLS` env value overrides it. (interpreted)
- REQ-756 [unwanted] If `return_to` is anything else, or `state` / `challenge` is malformed, then `GET /api/rapid-fire/connect` shall answer 400.
- REQ-757 [event] When a signed-in student's browser visits connect, the system shall 302 to `return_to?code=<43-char one-time code>&state=…`. The code is valid once, for 60 seconds, and only with this challenge.
- REQ-758 [event] When nobody is signed in and `prompt=none`, connect shall 302 to `return_to?guest=1&state=…`.
- REQ-759 [event] When nobody is signed in and `prompt=login` or `prompt=signup`, connect shall show NeetLive's own sign-in or sign-up page. After success, it shall return to `return_to` with a code.
- REQ-760 [unwanted] If a staff / owner account is signed in, then connect shall 302 with `guest=1`.
- REQ-761 [unwanted] If one network sends more than 120 connect visits in a minute, then connect shall 302 with `guest=1`, never a 429 page.
- REQ-762 [event] When the app server calls `POST /api/rapid-fire/exchange` with a valid Rapid Fire key and `{code, verifier, return_to}`, the system shall answer `data = {student: {id, name}, link}`. `id` is stable and 8–61 characters long, the same student id the Phase 107 app account API returns. `name` is the first name only. `link` is 43 random characters.
- REQ-763 [always] The exchange answer shall never contain the phone number or any other field beyond `student.id`, `student.name` and `link`.
- REQ-764 [unwanted] If base64url(SHA-256(verifier)) ≠ challenge, the code was already used, the code is older than 60 s, or the student's session has ended, then exchange shall answer 400 with the error in the wrapper.
- REQ-765 [event] When the app server calls `POST /api/rapid-fire/check` with a valid key and up to 500 links, the system shall answer `data.links = {"<link>": true|false}` within 3 seconds.
- REQ-766 [unwanted] If exchange or check comes without a valid Rapid Fire key, then the system shall answer 403 in the wrapper, and read nothing.
- REQ-767 [event] When a student signs out, changes PIN, uses Forgot PIN, gets an owner PIN reset, is blocked or deletes the account, the system shall end that student's links at once. It shall then POST the sign-out push to `https://jeelive-mobile.emergent.host/api/rf/neetlive-signout` with the key, body `{"links_sha256": [...], "reason": "signed_out"}`, with retries.
- REQ-768 [unwanted] If the push fails, then the sign-out or other action shall still complete. The check door shall report those links as false.
- REQ-769 [optional] Where the owner opens Super Admin › App connection (or a Rapid Fire card), the system shall let the owner create the Rapid Fire key: 43+ random characters, shown once with a Copy button. The owner can retire an old key, and at most 2 are active for rotation.
- REQ-770 [always] The Rapid Fire key shall be separate from the Phase 107 app account / test keys. A Rapid Fire key shall not open any account / test door, and an app account key shall not open the Rapid Fire doors. (interpreted)
- REQ-771 [always] The key shall never appear in logs, the frontend bundle, git or any API response except the one-time "shown once" answer to the owner. It shall be stored encrypted at rest, because NeetLive must send it on the push. (interpreted)
- REQ-772 [state] While no Rapid Fire key exists, connect shall answer `guest=1`. Exchange and check shall answer 503 "Rapid Fire is not available right now." in the wrapper, so no code is ever minted that nobody can use. (interpreted)
- REQ-773 [always] Under the JeeLive profile, all four doors, the push address (`{JEELIVE_APP_API}/rf/website-signout`), the response shapes and the keys shall stay exactly as today.
- REQ-774 [always] The Super Admin card shall show whether a key exists, when it was created, and the last exchange / check / push time and result. It shall never show the key again after the first time.

Out of scope: the app's own screens (red diamond for Rapid Fire, light-teal water droplet for Rank on its sign-in page). That is the app team's Expo work, not NeetLive's. No change to the Quiz button link from Phase 112.

## Quality requirements
```
Q-122 Tag: Privacy.RapidFireExchange
      Scale: exchange / check / push payloads containing a phone, PIN, session id, token or full name
      Meter: isolated suite inspecting every response and the stand-in app server's received bodies, 50 exchanges
      Must: 0
      Plan: 0
Q-123 Tag: Security.OneTimeCode
      Scale: codes accepted twice, after 60 s, with a wrong verifier, or for a different return_to
      Meter: isolated suite, 10 concurrent replays of one code + expiry + wrong-verifier cases
      Must: 0
      Plan: 0
Q-124 Tag: Correctness.SignOutReach
      Scale: seconds from website sign-out to check answering false for that link
      Meter: isolated suite with stand-in app server, 20 trials
      Must: 1
      Plan: 0 (immediate)
Q-125 Tag: Speed.Check
      Scale: ms for check with 500 links on a disposable DB
      Meter: 20 runs, p95
      Must: 3000
      Plan: 500
Q-126 Tag: Lockout.GuestLoop
      Scale: connect visits that end on an error page or loop (instead of code or guest=1) across none/login/signup, staff, rate-limit and no-key states
      Meter: browser walk + isolated suite
      Must: 0
      Plan: 0
Q-127 Tag: Regression.JeeLive
      Scale: JeeLive rapid_fire_link behaviour or bytes changed
      Meter: existing rapid_fire_link_adv / ui_rapid_* suites under the JeeLive profile
      Must: 0
      Plan: 0
```
