# Phase 107 journeys · Witcircle app-server API mirror

- id: JRN-588
  steps: Run app_api_parity_iso107. It sends paired requests for every brief path (auth, profile, catalog, sets/start, attempts and their sub-doors, analysis + PDF + share.png, solution, learnings, leaderboard, my/tests, my/chapters, my/misfire*, series all-india-neet + history + streak + series-leaderboard, ceo signups) on disposable DBs, under the JeeLive profile and the NeetLive profile.
  expected: Each path has the same envelope, field names, types and status on both, with NEET values on NeetLive. Paths that are not on jeelive.ai either are marked as such, not invented.
- id: JRN-589
  steps: Through the relay (valid key, X-JeeLive-Student-IP set), sign up a TEST student with X-JL-Surface=android, sign in with the PIN, start a NEET paper, answer, submit 5 times, then open the analysis, PDF, solution and leaderboard.
  expected: The cookies rotate as on JeeLive and surface=android is recorded. The 5 submits give 1 attempt and 1 grade with the same result each time. The PDF bytes are identical on repeat. The rate limits count the student IP, not the server IP.
- id: JRN-590
  steps: Send the same relay requests with no key and then with a wrong key.
  expected: Each is treated as an ordinary public request, exactly as today, with no relay-only behaviour.
- id: JRN-591
  steps: The owner opens Super Admin › App connection on the preview, presses "Naya app key banao", copies the key, makes a second key, retires the first, then tries to retire the last one.
  expected: Each key is shown once only, then only fingerprint, created and last-used appear. Both keys work until the first is retired, after which only the second works. Retiring the last key is refused. The key value is absent from logs, API responses and files.
- id: JRN-592
  steps: Check the env APP_SERVER_KEY door and the JeeLive profile.
  expected: The env key still works as before. JeeLive has no App connection screen and no stored keys.
- id: JRN-593
  steps: Read test_credentials.md › Staging TEST accounts, and sign in as each on the preview.
  expected: There are 3 accounts: new (0 attempts), partway (1 paper in progress) and finished (results visible). Each signs in with its phone + PIN. /auth/me shows exam NEET UG and class_level.
- id: JRN-594
  steps: Read NEETLIVE_APP_API_V1.md and the go-live checklist.
  expected: Every request and answer has a real example. The doc covers api_version, headers, cookies, error codes, NEET specifics, the data boundary and the delete rule. The checklist gives the staging and live addresses, how to make each key, rotation, rate limits, the CEO token, the uptime contact and the preview-uptime note, with no secret values.
- id: JRN-595
  steps: Full regression (guards, e1_tests, smoke104, Witcircle byte-diff, witcard_iso105, owner_sync_iso106, JeeLive suites, A/B speed, yarn build).
  expected: All green and speed ≤ +5 %. Student pages are unchanged.
