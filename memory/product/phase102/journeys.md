# Phase 102 journeys: whole app fast and stable, Colleges first

- id: JRN-10210
  steps: Cold-open the app (6× CPU, Fast 4G). Scroll Home top to bottom and back twice. Open each Home tile and each Stories bubble, then go back.
  expected:
    - Home is interactive in ≤ 3 s, and art appears with no layout shift.
    - Scrolling holds ≥ 55 FPS median with no blank flash.
    - Each tile and bubble opens a usable screen in ≤ 1.5 s (Must ≤ 2.5 s), with a skeleton shown within 100 ms.

- id: JRN-10211
  steps: Open Physics, then Botany, in a fresh browser profile with an empty cache (the old > 60 s first syllabus load).
  expected:
    - The chapter list is usable in ≤ 2 s.
    - The offline card never appears on a healthy network.

- id: JRN-10201
  steps: Cold-open Colleges, search for a college, apply two filters, fling the list to the end, and open three college details with their images and drawings (6× CPU, Fast 4G).
  expected:
    - The list and each detail are interactive in ≤ 1.2 s, and never more than 2.5 s.
    - There are no blank flashes over 100 ms while flinging.
    - Images appear with no layout shift.

- id: JRN-10202
  steps: Set a Dream college, run the cutoff/rank tools, and go back to Home.
  expected:
    - Each step responds within 300 ms of a tap.
    - The Dream ring updates.
    - Nothing stutters.

- id: JRN-10203
  steps: In a dev build, inject an error on every route (Home, a Wit Card, Stories, Important, Rapid Fire, Rank, Colleges list and detail, Match setup and play, a duel, a room, a cup).
  expected:
    - Each route shows "Something went wrong" with Retry, and Retry recovers.
    - Tabs and back navigation still work.
    - A report appears in the telemetry summary.

- id: JRN-10204
  steps: Stall the network for 10 s on each main screen, then restore it. Separately, go fully offline and come back.
  expected:
    - The stall shows "Slow connection — Retry" by 8 s, and the screen recovers afterwards.
    - Offline shows a banner, keeps cached screens readable, and clears by itself when the network returns.

- id: JRN-10205
  steps: Run 100 virtual students for 10 min against a server capped at 0.25 CPU / 1 GiB, mixing Home, Wit Cards, Stories, Rapid Fire, Rank, Colleges, Match and duels.
  expected:
    - p95 ≤ 300 ms on the top routes, with 0 unexpected errors.
    - Health stays ≤ 300 ms.
    - Loop lag stays ≤ 100 ms.

- id: JRN-10206
  steps: Cold-open the web export (6× CPU, Fast 4G). Then do 30 Match swipes, 20 Rapid Fire flips and 15 Story slides, and fling the longest lists (4× CPU). Then run a 20-min mixed soak.
  expected:
    - Home is interactive in ≤ 3 s.
    - Match drops ≤ 2 frames per 30 swipes.
    - There are no blank cells.
    - Heap growth is ≤ 10%.

- id: JRN-10207
  steps: Run the Play readiness check and read app.json.
  expected:
    - Package com.witcards.app with a versionCode.
    - Only the permissions in use.
    - Adaptive icon and splash present.
    - A reachable privacy policy.

- id: JRN-10208
  steps: The owner installs the APK on a real phone and runs the checklist: cold start, Home, Colleges, a Wit Card, Stories, Rapid Fire, a Match round, a duel against the rival, background/resume, airplane mode.
  expected: Every item is smooth with no crash. Any lag point is fixed.

- id: JRN-10209
  steps: Compare all Phase 95–101 checks and the RF suites before and after.
  expected: Everything behaves exactly as before.
