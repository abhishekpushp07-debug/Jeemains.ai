# Phase 5 journeys · Configuration map

Cumulative with phases 1–4 (JRN-1..47 stay valid; JRN-7 and JRN-10 now use the new staff login and cron secret from test_credentials.md / .env).

- id: JRN-48
  steps: Read CONFIG_MAP.md; compare with a fresh script listing every env name read by backend and frontend code.
  expected: Every name appears once with meaning, class and value source; no value is written anywhere in the file.

- id: JRN-49
  steps: Sign in as owner at /owner-login with the new preview staff login from test_credentials.md; then try the old staff password.
  expected: New login opens /super-admin; old password refused, no session.

- id: JRN-50
  steps: Present a session token signed with the pre-rotation JWT secret (made by the builder's test helper from the old value in git history, inside an isolated test) to a signed-in route.
  expected: 401; no session created.

- id: JRN-51
  steps: Sign up a TEST student, sign in, reload, open Home.
  expected: Works with the new secret; the session survives reload.

- id: JRN-52
  steps: Run the isolated test that starts the backend without a required name (e.g. JWT_SECRET removed in the test environment).
  expected: The start is refused with one log line naming the missing setting.

- id: JRN-53
  steps: Run the isolated tests for each optional outside setting left empty (app server, site URL, Rapid Fire returns, Supabase, Upstash, CDN, collector, CEO, share base).
  expected: Each feature answers "not available" or is hidden, and the outbound recorder sees 0 requests.

- id: JRN-54
  steps: Run the rg ledger for JeeLive hosts used as configuration defaults in backend/ and frontend/src.
  expected: 0 remaining; each former default listed in CHANGELOG as MACHINE with its test.

- id: JRN-55
  steps: Fetch a freshly signed picture/media link; fetch one signed with the old key (isolated test).
  expected: Fresh link served; old-key link refused.

- id: JRN-56
  steps: Call the maintenance cron with the current secret; read /var/log/webhook-cron.log for the last scheduled runs.
  expected: 2xx; scheduled runs still 200.

- id: JRN-57
  steps: Grep logs, memory, test_reports and the handback for the new secret values (script prints only a count).
  expected: 0.

- id: JRN-58
  steps: Read PENDING_OWNER.md.
  expected: Lists the live-slot names to re-enter for NeetLive (JWT_SECRET, ADMIN_EMAIL, ADMIN_PASSWORD, WEBHOOK_CRON_SECRET and any other copied value) with no value.

- id: JRN-59
  steps: Walk landing → sign-in → Home → /super-admin with the network log; re-measure the speed baseline.
  expected: 0 JeeLive requests; speed within +5 % of SPEED_BASELINE.md.
