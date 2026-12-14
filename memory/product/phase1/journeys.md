# Phase 1 journeys · Boot and safety baseline

Assertions for phase-1. Seed: none (empty database). Credentials: `/app/memory/test_credentials.md` (written in pocket K).

- id: JRN-1
  steps: Read the project's configuration names and the database name the backend uses; count students, attempts and audits.
  expected: DB_NAME is this project's platform value; students = 0, attempts = 0, audits = 0 at phase start (counts recorded in the G0 entry).

- id: JRN-2
  steps: Read the preview backend configuration lines for the app-server, site and Rapid Fire return addresses.
  expected: JEELIVE_APP_API, JEELIVE_SITE_URL and RAPID_FIRE_RETURN_URLS are present and empty; no other .env line changed.

- id: JRN-3
  steps: Restart the backend and read its start log.
  expected: Backend RUNNING; the log shows a clean start, no import error, and no "route without contract" refusal.

- id: JRN-4
  steps: Call GET /api/health.
  expected: HTTP 200.

- id: JRN-5
  steps: Call GET /api/openapi.json signed out, then as the signed-in owner.
  expected: Signed out it is refused (401/403); as owner it returns a JSON contract with paths.

- id: JRN-6
  steps: Open the site root signed out at 390 px and at laptop width.
  expected: The landing page renders with its header (logo, Log in, Start free) and no blank screen or console crash; frontend RUNNING.

- id: JRN-7
  steps: Go to /owner-login, sign in with the preview staff login.
  expected: /super-admin opens showing the tab row (Library, Students, Team, Student Choice, High chance, Solution button, Matched, Score 200, Level aur Tags, Final check, Guides) and the storage badge; content counts are empty.

- id: JRN-8
  steps: Go to /owner-login, enter the staff email with a wrong password.
  expected: Sign-in refused with the existing error message; no session created.

- id: JRN-9
  steps: Sign up as a new student with a made-up 10-digit phone and a 4-digit PIN.
  expected: Home opens with the greeting; the student exists in the database; it is then removed or marked Test account (recorded).

- id: JRN-10
  steps: Call the maintenance cron endpoint without the cron secret, then with it.
  expected: Without: refused (401/403). With: 2xx acknowledgement.

- id: JRN-11
  steps: As the signed-in TEST student, open the Rank page and call GET /api/dream and GET /api/mission/me.
  expected: Each answers 503 "try again" (or the screen shows its kind try-again state); the student stays signed in (a following GET of the student's own profile still answers 200).

- id: JRN-12
  steps: Walk landing → sign-in → Home → Rank → owner sign-in → Super Admin home with the browser network log on; also read the backend's outbound request log for the same window.
  expected: Zero requests to jeelive.ai, jeelive-mobile.emergent.host, tribeapp.pro or any URL containing jeelive-jeelive-ai.

- id: JRN-13
  steps: Read the storage health / storage badge state and the shared-cache mode with no Supabase or Upstash keys set.
  expected: Storage is this project's Emergent storage (no Supabase bucket named); shared cache reports the MongoDB fallback.

- id: JRN-14
  steps: Run one small isolated suite through the recreated lock, and try starting a second one while it runs.
  expected: The first passes on its own tejas_isolated_* database which is dropped after; the second waits for the lock instead of running alongside.

- id: JRN-15
  steps: Run docs/neetlive/tools/make_inventory.py.
  expected: A1–A6 are regenerated; their headline counts match the guide's (A2 ≈ 215–218 modules) or every difference is explained in the G0 entry.

- id: JRN-16
  steps: Open the project memory.
  expected: memory/NEETLIVE_GATES.md (G0 entry with a proof line for each of pockets A–Z), the NeetLive block on top of memory/CHANGELOG.md (MACHINE/LOCAL marks, "Taken from JeeLive up to 2026-12-09 (commit 7788ed84)"), memory/neetlive/PENDING_OWNER.md, memory/neetlive/DECISIONS.md (Score 650; P1.4/C1.0/B0.8/Z0.8; High Chance 180/45; content via Super Admin; app name neetlive.ai) and memory/test_credentials.md all exist.

- id: JRN-17
  steps: Run git diff --stat against commit 7788ed84.
  expected: No file under backend/tejas/, backend/server.py or frontend/src/ changed; changes are only the three .env lines, memory files, the lock script and regenerated appendix files.
