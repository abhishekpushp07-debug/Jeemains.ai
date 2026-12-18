# Phase 109 journeys · app team's answers applied

- id: JRN-606
  steps: With WITCIRCLE_APP_API set to the testing app server, no APP_SERVER_KEY, and the Rank switch On (preview / test slot), open /rank. View the NTA tables, run marks→AIR with sample marks, then open the college list, a college, a branch and compare.
  expected: Every tool answers with the app server's data, as served. No X-JL-Relay header is sent. AIR / state / UT ranks are labelled as typed and the credits are shown. 0 console errors.
- id: JRN-607
  steps: Use a stand-in that answers the college tools with 422 (as the live host does today) or 404, while the tables and estimate answer 200.
  expected: The college tools show "jaldi aa raha hai" with no raw error text, while the tables and marks→AIR still work.
- id: JRN-608
  steps: Run the crosswalk suite with TEST Experimental Skills questions (vernier, screw gauge, simple pendulum, metre bridge, convex lens, Young's modulus wire).
  expected: They map to Units & Measurements, Units & Measurements, Oscillations, Current Electricity, Ray Optics, and null. Practical Chemistry questions map to Chemistry|Practical Chemistry.
- id: JRN-609
  steps: The owner opens Super Admin › App connection and downloads the 4 app-team files. Then a TEST student tries the same URLs, and then a signed-out visitor.
  expected: The owner gets the files. The merged handover marks the answered items and asks only the 5 open questions, and no file contains a key. The student gets 403 and the signed-out visitor 401.
- id: JRN-610
  steps: Unset WITCIRCLE_APP_API (or turn the Rank switch Off), then open /rank.
  expected: The behaviour is as after Phase 108: 0 requests to the app server and the calm state.
- id: JRN-611
  steps: Full regression (guards, e1_tests, smoke104, app_api_parity_iso107, site_flags_real_iso107, owner_sync_iso106, witcard_iso105, JeeLive suites, yarn build).
  expected: All green, and JeeLive is unchanged.
