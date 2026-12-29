# Phase 133b journeys: real-world speed

superseded: none.

- id: JRN-13321
  steps: On the India-mid lab profile, open the production web export for the 2nd time.
  expected: Home is usable in ≤ 1.5 s, painted from the device cache, with 0–1 blocking API calls. Fresh data replaces the cached data in the background without a jump.

- id: JRN-13322
  steps: First visit with an empty cache on the same profile.
  expected: Home is usable in ≤ 5 s. After that, the likely next screens' data downloads in the background.

- id: JRN-13323
  steps: On a repeat visit, open Subject, a chapter, Formula/Stories, Rapid Fire lobby, Match setup, Rank / Meri chances, Colleges, Battles, Me and Settings.
  expected: Each paints in ≤ 600 ms from the cache. Long lists scroll with no blank rows.

- id: JRN-13324
  steps: Switch the network to offline and reopen the app (web).
  expected: The app shell opens from the service worker. Cached screens show with the existing offline notes. Online-only actions say so.

- id: JRN-13325
  steps: Deploy v2 in the harness while a v1 tab is open, then relaunch.
  expected: At most one launch on v1, then v2 with a one-line "Naya version aa gaya" refresh. There is no reload loop.

- id: JRN-13326
  steps: On the 6× CPU profile, let the app run its frame probe, then open Settings.
  expected: Auto has switched to Lite visuals (no live blur, no looping animations). "Smooth mode: Auto / On / Off" is shown and remembered. Off gives the normal look.

- id: JRN-13327
  steps: Call the public GETs (catalog, chapter, cards, formula SVG, rank state view) and a personal one (profile).
  expected: Public responses carry Cache-Control public + ETag (304 on repeat); personal ones are private/no-store. The edge cache header is reported.

- id: JRN-13328
  steps: Send a telemetry beacon in production mode, and open the owner speed page with and without the owner token.
  expected: The beacon is accepted (rate-limited, no PII). The page opens only with the token.

- id: JRN-13329
  steps: Play JEE RF, JEE Match and a Battles Replay, and use Meri chances, in normal mode.
  expected: Everything works and looks as before. The full suite, goldens and bundlecheck are green.
