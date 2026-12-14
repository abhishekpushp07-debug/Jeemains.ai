# Phase 7 journeys · Outside connections answer "not available"

Cumulative with phases 1–6 (JRN-1..69 stay valid).

- id: JRN-70
  steps: As a TEST student call GET/POST rank, GET dream, dream mocks, dream cheered, mission/me.
  expected: Each 503 with the try-again body; the outbound recorder sees 0 requests; a following profile call is 200 (still signed in).

- id: JRN-71
  steps: In an isolated test, set the app server to an address that never answers; call each relay 10 times.
  expected: Every reply is a 503 within 2000 ms; student still signed in.

- id: JRN-72
  steps: Open the Rank, Dream and Mission screens at 340, 390 and 1440 px.
  expected: Each shows its try-again state, no blank screen, no console error other than the expected 503.

- id: JRN-73
  steps: Walk landing, Home, the header and bottom bar, a result page and the series hub at 390 and 1440 px.
  expected: No QUIZ / Rapid Fire button, card or link anywhere.

- id: JRN-74
  steps: Call the Rapid Fire connect, exchange and check doors.
  expected: Each answers "not available"; no outbound request.

- id: JRN-75
  steps: Open the site root with an Android user agent.
  expected: The website loads (no glimpse, no app redirect).

- id: JRN-76
  steps: Call the CEO API and CEO signups with no key and with a made-up key.
  expected: 503 (or 401) with no data.

- id: JRN-77
  steps: Trigger the IndexNow job on the preview.
  expected: Nothing sent (log line says skipped).

- id: JRN-78
  steps: Read the paid-AI audit and call the student automatic AI solving route.
  expected: The audit lists every paid path with its owner-press guard and file:line; the student route answers 410.

- id: JRN-79
  steps: Read SWITCH_LEDGER.md and compare with the Super Admin switch screens.
  expected: Every switch listed with current value, default, store, changer; student-exposure switches all Off (as at G0).

- id: JRN-80
  steps: Run the all-outside-empty isolated suite.
  expected: Full student journey sign-up → Home → paper → submit → result → analysis passes.

- id: JRN-81
  steps: Re-measure the speed baseline.
  expected: Within +5 % of SPEED_BASELINE.md.
