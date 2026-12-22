# Phase 99 journeys: smooth and stable

- id: JRN-9901
  steps: In a dev build, inject an error into each route (Home, a Wit Card, Chapter Stories, Important, Rapid Fire, Rank, Colleges, Match setup, Match play, a duel, a room, a cup).
  expected:
    - Each route shows "Something went wrong" with Retry. Retry recovers.
    - Tabs and back navigation still work.
    - A report shows in `python -m features.telemetry summary`.

- id: JRN-9902
  steps: Stall the network for 10 s on each main screen, then restore it.
  expected:
    - After 8 s each screen shows "Slow connection — Retry". Nothing spins forever.
    - The screen recovers after Retry, or by itself once the network is back.

- id: JRN-9903
  steps: Go offline on Home, open a cached Wit Card chapter, then come back online.
  expected:
    - An offline banner shows and the cached cards stay readable.
    - Nothing crashes.
    - The banner clears by itself and fresh data loads.

- id: JRN-9904
  steps: Run 100 virtual students for 10 minutes against a server capped at 0.25 CPU and 1 GiB. The mix is Home, Wit Cards, Stories, Rapid Fire rounds, Rank, Match rounds and duels.
  expected:
    - Top routes: p95 ≤ 300 ms.
    - 0 unexpected errors.
    - /api/health is always ≤ 300 ms.
    - Event-loop lag stays ≤ 100 ms.

- id: JRN-9905
  steps: Cold-open the production web export with 6× CPU throttling and Fast 4G.
  expected: Home is interactive in ≤ 3 s, and the first-paint requests show no waterfall of more than 2 serial calls.

- id: JRN-9906
  steps: Play 30 Match swipes, flip 20 Rapid Fire cards, swipe through 15 Story slides, and fling the longest Wit Cards and Rank lists (4× CPU).
  expected:
    - Match: ≤ 2 dropped frames per 30 swipes.
    - No blank list cells longer than 100 ms.
    - Transitions are smooth.

- id: JRN-9907
  steps: Run a mixed 20-minute soak across the app.
  expected:
    - JS heap growth is ≤ 10%.
    - No growth in leaked timers or listeners.

- id: JRN-9908
  steps: Run the Play Store readiness check and read app.json.
  expected:
    - Package com.witcards.app, versionCode 1+.
    - Only the permissions in use.
    - Adaptive icon and splash present.
    - Privacy policy reachable in-app and at a public URL.

- id: JRN-9909
  steps: The owner installs the APK on a real phone and runs the checklist (cold start, Home, a Wit Card, Stories, Rapid Fire, Match round, duel vs rival, background/resume, airplane mode).
  expected: Every item is smooth with no crash. The owner reports any lag point, and it is fixed.

- id: JRN-9910
  steps: Compare the before/after results of every Phase 95–98 check and the RF suites.
  expected: Everything behaves exactly as before.
