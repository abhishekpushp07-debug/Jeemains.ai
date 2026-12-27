# Phase 117 journeys: security hardening

superseded: none.

- id: JRN-11701
  steps: Try 20 wrong PINs on one account, then a recovery code 20 times, from one IP and from two.
  expected: Backoff and lockout apply, the messages never reveal whether the account exists, and the right PIN works after the cooldown.

- id: JRN-11702
  steps: With user A's session, call every user-scoped route with user B's ids.
  expected: All are refused (403/404), and no data of B is returned.

- id: JRN-11703
  steps: Hit the dev, admin and lab routes against a production-mode server.
  expected: 404, except the owner token routes with the token.

- id: JRN-11704
  steps: Check the CORS from a foreign origin and the response headers on web.
  expected: The foreign origin is refused, the headers are present, and the app still works.

- id: JRN-11705
  steps: Flood the beacon, result and duel routes and send oversized bodies.
  expected: They are rate-limited and the oversized bodies refused. Honest traffic is unaffected.

- id: JRN-11706
  steps: Join a duel WebSocket with a forged player id.
  expected: Rejected.

- id: JRN-11707
  steps: Scan the web export and the logs for secrets and personal data.
  expected: None found.
