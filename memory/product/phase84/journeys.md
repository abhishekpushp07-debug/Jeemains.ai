# Phase 84 journeys · Witcircle inbound Rank / Rapid Fire + handover

- id: JRN-399
  steps: Read WITCIRCLE_INBOUND_V1.md and WITCIRCLE_HANDOVER.md.
  expected: The inbound doc names the Rank, Dream, Mission and Rapid Fire doors, with shapes, errors and signing, all neet-ug only. The handover covers the feed how-to with signing examples, the inbound proposal, the NEET facts, the word rules, server grading, and a checklist of what Witcircle must send.
- id: JRN-400
  steps: On preview (no server address or key, switches Off), a TEST student opens Home and navigation.
  expected: No Rank entry and no Rapid Fire entry. Opening the rank address directly shows a calm shell, not an error page. The student stays signed in.
- id: JRN-401
  steps: On an isolated DB, with the switch On but the stand-in unreachable, the student opens Rank, then Dream, then presses Try again.
  expected: "NEET rank & college predictor" with "Abhi jud nahi paaya. Thodi der baad try karein." and Try again appears within 3.5 s. The student is still signed in.
- id: JRN-402
  steps: On an isolated DB the stand-in answers normally; the student opens Rank, Dream and Mission.
  expected: The NEET rank and college list shows, the Dream meter is on a 0–720 scale, and Mission counts show. There are no JEE / IIT / JoSAA words.
- id: JRN-403
  steps: The stand-in returns a timeout, a 5xx, garbage JSON and a bad signature, 20 times each.
  expected: Every time the result is a calm 503 "try again" and 0 sign-outs. After 5 failures in 60 s the breaker opens and answers in < 50 ms for 30 s, then it retries.
- id: JRN-404
  steps: The stand-in captures every relay request NeetLive sends; it also replies with a phone, another student's name and a JEE exam row.
  expected: The requests are signed and carry only the p_ pseudonym. The phone, the name and the JEE row never reach the website.
- id: JRN-405
  steps: As owner, open Super Admin › Witcircle feed; try to turn Rank On with no server or key; as student, call the relay settings.
  expected: The owner sees the Rank and Rapid Fire switches Off, "Server: not set", relay errors (24 h) and the breaker state. Turning Rank On gives 409. The student gets 403.
- id: JRN-406
  steps: On an isolated DB, switch Rapid Fire On with the stand-in up, then Off.
  expected: When On, the Rapid Fire entry appears and opens through the relay. When Off, it is hidden again.
- id: JRN-407
  steps: Walk Rank / Dream / Rapid Fire in every state at 340, 390 and 1440, light and dark.
  expected: 0 forbidden words, no sideways scroll, and calm copy.
- id: JRN-408
  steps: Run student timing while the relays fail nonstop; run the guards, the G3–G9 suites, the Phase 83 stand-in (42/42), the route count and the spend check.
  expected: Speed ≤ +5%. Green, except the inherited test_iter105 / test_iter135. Routes ≥ 505 / 550. Spend 0. JeeLive unchanged.
