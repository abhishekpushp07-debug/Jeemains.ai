# Phase 105 journeys · Wit Card feed client

- id: JRN-540
  steps: With every `WITCARD_*` variable unset, run the Witcircle feed suites and the byte-diff tool, and open the Witcircle owner card as the owner.
  expected: Witcircle feed responses, relays and the owner card are byte-identical to before. A Wit Card card shows "off" (key not set).
- id: JRN-541
  steps: On a disposable DB, set `WITCARD_FEED_KEY`. Pull `/api/feed/v1` signed with it while the Wit Card switch is Off, then turn the switch On and pull again.
  expected: The first pull is 503 {off: true}. After the switch turns On, the same pull returns the v1 index.
- id: JRN-542
  steps: With only Witcircle On, pull signed with the Wit Card key. Then, with only Wit Card On, pull signed with the Witcircle key.
  expected: Both pulls are 503 {off: true}. Each switch opens only its own app.
- id: JRN-543
  steps: With both apps On, pull every feed from cursor 0 with each key.
  expected: The records, cursors and pseudonyms are identical. No phone, PIN, name or session appears. Feed pictures load for both.
- id: JRN-544
  steps: Send a burst over the rate limit with the Wit Card key, then pull once with the Witcircle key.
  expected: Wit Card gets a calm 429 with Retry-After, while Witcircle is served normally. Log lines and counters are split per app.
- id: JRN-545
  steps: The owner sets `WITCARD_FEED_KEY_NEXT`, pulls with it, retires the old key, then tries to retire the last remaining key.
  expected: Both keys work during the switch-over. After retiring, only the next key works. Retiring the last key is refused.
- id: JRN-546
  steps: Set the Wit Card key equal to the Witcircle key.
  expected: The Wit Card key is not accepted, and the Wit Card card shows "Wit Card ki key Witcircle se alag honi chahiye". Witcircle keeps working.
- id: JRN-547
  steps: Pull with `WITCARD_SANDBOX_KEY` and `X-Feed-Sandbox: 1`.
  expected: Only the frozen TEST sandbox set is returned and the database is never read. A sandbox key without the header is refused.
- id: JRN-548
  steps: The owner opens Super Admin and looks at the partner cards at 390 and 1440.
  expected: The Witcircle card is unchanged. The Wit Card card shows switch, health, lag, cursors, fingerprints (never a key) and retire, in Hinglish, with 0 console errors.
- id: JRN-549
  steps: Read `WITCARD_HANDOVER.md`.
  expected: It gives signing, pulling, cursors, pictures, sandbox and deletions, with Python + JS examples that run against the sandbox. It states that Rank / Dream / Mission / Rapid Fire come from Witcircle's server.
- id: JRN-550
  steps: Full regression (guards, e1_tests, Phase 93–103e suites, journey P92, A/B speed, yarn build).
  expected: All green and speed ≤ +5 %. Student paths are unchanged.
