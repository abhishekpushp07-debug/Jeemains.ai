# Phase 43 · Accounts and public pages: quick-check pass (covers old Phases 43–45) · G5 part 1 of 3

Phase version: phase-43
Context: `../overview.md` › "Lean re-plan"; checklist: `../plan/G05.md` › Phases 43, 44 and 45 (use their pocket lists as the checklist, without the 26-pocket ceremony).

G4 is closed:
- Builder iteration 400, plus the orchestrator's independent check `/app/e1_test_reports/iteration_5.json`: 12 of 12 passed, 0 bugs.
- Routes are 495 / 538.

These features are JeeLive's own, working unchanged; NEET words and brand were done in G2 and G3. So this is a **quick-check pass**: one combined isolated suite plus one walk (340 px, 390 px, laptop, light and dark). Fix only what the checks find. Each fix is small, isolated and test-backed.

## Overall goal
Prove on NeetLive the whole of sign-up, sign-in, PIN, delete account, the info pages and the signed-out landing.

**Accounts:**
- sign-up with phone, PIN and confirm PIN, refusing a mismatch, a bad phone or an existing phone
- sign-in, the wrong-PIN message and the rate limit
- the sign-in pop-up when a signed-out visitor presses Start
- forgot PIN and change PIN
- sign-out lands on the homepage
- session cookie flags (HttpOnly, Secure, SameSite), the session surviving a reload, and two devices sharing one student id
- the phone number never shown after sign-in (display name only)

**Delete account:**
- asks the PIN again, and is never allowed during a timed test
- signs out everywhere and removes the name from leaderboards at once
- a 30-day removal job, with marks kept without the name in class figures
- the owner's "Wapas lao" within 30 days
- an optional reason, a rate limit, and an audit record with no PIN in logs

**Info pages:** Privacy, Contact (email only; the owner's email is pending) and Accessibility, with NeetLive words and working footer links.

**Landing (signed out):**
- the header with logo, Log in and Start free
- a calm series hero that handles the hidden or "coming soon" state, and the "180 questions · 180 minutes · +4 / −1" line
- "Start today's mock" opens the sign-in pop-up
- no-JavaScript search HTML, og / twitter tags, lazy images and preloaded fonts
- tap targets ≥ 44 px, and a sticky header that never covers content
- no JEE word

Small carried items:
- Update or retire the legacy `e1_tests/test_tscheck_studio_neet.py` expectation (503 → the current post-hold behaviour).

Decisions:
- **Measure:** sign-in p95, plus first load at 390 px with LCP, CLS and TBT recorded as the Phase 91 baseline.
- **Owner-pending, non-blocking:** the final landing words and the contact email. Defaults stay marked.
- **Copy ledger:** add to `memory/neetlive/COPY_LEDGER.csv` for the owner.
- **TEST accounts:** created for this phase and removed at the end.
- Same rules as before: guards green (including `g4_proof_iso42`), routes ≥ 495 / 538 with none removed, speed ≤ +5% (interleaved), Hinglish labels unchanged.

## Functional requirements
- REQ-352 [always] Sign-up, sign-in, the PIN flows, sign-out, sessions and cookie flags shall work as listed, and the phone number shall never be shown after sign-in.
- REQ-353 [always] Delete account shall follow every listed rule, including the 30-day job and the owner's restore.
- REQ-354 [always] The info pages and footer links shall show NeetLive words.
- REQ-355 [always] The landing shall meet the listed items, with no JEE word, and tap targets ≥ 44 px.
- REQ-356 [always] Sign-in p95 and the landing LCP / CLS / TBT shall be recorded. Guards green. Routes ≥ 495 / 538. Speed ≤ +5%.

## Journeys
- id: JRN-326
  steps: At 340 px, sign up a TEST phone (try a mismatched PIN, a bad phone, an existing phone first); sign out; sign in with a wrong PIN until the limit; then sign in correctly; reload; sign in on a second browser.
  expected: Each refusal shows a clear message, and the rate limit triggers. The session survives the reload, with the same id on both devices. Only the display name is shown. The cookie flags are correct.
- id: JRN-327
  steps: Use forgot PIN and change PIN; sign out.
  expected: Both work, and sign-out lands on the homepage.
- id: JRN-328
  steps: Start a timed TEST paper and try delete account; then delete outside a test with the PIN; as owner, use "Wapas lao"; run the 30-day job on a TEST clock.
  expected: Refused during the test. After delete, signed out everywhere and the name gone from leaderboards, with marks kept unnamed. Restore works. The job removes the listed data, and no PIN appears in logs.
- id: JRN-329
  steps: Open Privacy, Contact, Accessibility and the footer links at 340 px and laptop, light and dark.
  expected: NeetLive words, the links work, no sideways scroll, no page errors.
- id: JRN-330
  steps: As a signed-out visitor, open the landing at 340 px, 390 px and laptop, light and dark; press "Start today's mock"; fetch the page without JavaScript.
  expected: The header and hero are correct for the hidden series, and the sign-in pop-up opens. The no-JavaScript HTML has NEET content and og tags. No JEE word, tap targets ≥ 44 px, LCP / CLS / TBT recorded.
- id: JRN-331
  steps: Run the combined suite and every guard; count routes; run the interleaved speed comparison and sign-in p95.
  expected: Green. Routes ≥ 495 / 538. Speed ≤ +5%. p95 recorded.
