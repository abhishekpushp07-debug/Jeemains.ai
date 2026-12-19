# Phase 113 journeys · NEET Rapid Fire sign-in doors

- id: JRN-635
  steps: Anyone opens GET /api/rapid-fire/state on NeetLive.
  expected: 200, wrapper `{"data": {"ok": true, ...}, "error": null, "meta": {...}}`.
- id: JRN-636
  steps: The owner opens Super Admin, creates the Rapid Fire key, copies it, reloads the page.
  expected: The key is shown once (43+ characters) with Copy. After reload, only "key bana hua hai · <date>" shows, never the key. A student gets 403, signed-out gets 401. The key is not in logs, the bundle or any other response.
- id: JRN-637
  steps: A signed-in TEST student's browser visits connect with the exact neetlive-signin return_to, a valid state and challenge, and prompt=none. A stand-in app server then exchanges the code with the right verifier and the key.
  expected: 302 to `…/api/arena/neetlive-signin?code=<43>&state=<same>`. Exchange answers `data.student.id` (8–61 chars, same id as the app account API), `data.student.name` = first name, and `data.link` (43 chars). No phone and no other fields.
- id: JRN-638
  steps: Replay the same code 10 times at once. Try a code after 61 s. Try a wrong verifier. Try a different return_to.
  expected: Exactly one exchange succeeds. All the others answer 400 with the error in the wrapper.
- id: JRN-639
  steps: Visit connect signed out with prompt=none. Then with prompt=login: sign in as the TEST student. Then with prompt=signup.
  expected: prompt=none → 302 `?guest=1&state=…`. login / signup → NeetLive's sign-in / sign-up page, then back to return_to with a code. No loop, no blank page.
- id: JRN-640
  steps: Visit connect while signed in as the owner / staff. Then send 121 connect visits from one network in a minute.
  expected: Both end at `?guest=1&state=…`, never a 429 page.
- id: JRN-641
  steps: Visit connect with a wrong return_to (other host, extra path, http, JeeLive's return address). Also with a bad state or challenge.
  expected: 400 every time. No code minted.
- id: JRN-642
  steps: Call exchange and check with no key, a wrong key, and a Phase 107 app account key.
  expected: 403 in the wrapper every time. Nothing read.
- id: JRN-643
  steps: With a live link, call check with that link plus 499 random links.
  expected: 200 within 3 s. The live link is true and the others are false.
- id: JRN-644
  steps: The TEST student signs out (then repeat with a PIN change, owner block and account delete on disposable students).
  expected: Check says false for their link right away. The stand-in app server receives POST /api/rf/neetlive-signout with X-JL-Relay = key and body `{"links_sha256": [sha256 hex], "reason": "signed_out"}`. A failing stand-in does not stop the sign-out.
- id: JRN-645
  steps: With no Rapid Fire key created, visit connect as a signed-in student, then call exchange / check.
  expected: connect → `guest=1`. exchange / check → 503 "Rapid Fire is not available right now." in the wrapper.
- id: JRN-646
  steps: Run the existing JeeLive Rapid Fire suites (rapid_fire_link_adv, ui_rapid_*) under the JeeLive profile, plus the full regression (guards, e1_tests, smoke104, site_flags_real, app_api_parity_iso107, build).
  expected: All green. JeeLive answers and push address unchanged.
