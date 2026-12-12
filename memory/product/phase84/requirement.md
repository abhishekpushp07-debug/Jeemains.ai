# Phase 84 · G9 II: inbound Rank and Rapid Fire (Witcircle → NeetLive), stand-in proof, handover pack

Phase version: phase-84
Context: `../overview.md` › "Witcircle model" + G9 design rules; `../plan/G08_G09_G10.md` › Phases 83–84 (Rank / Dream / Mission relay pockets, the app team's contract pockets), adapted to Witcircle. Builds on Phase 83: feed v1 out, `WITCIRCLE_FEED_V1.md`, stand-in pattern, owner card. FULL DEPTH on the relay + safety; lean on docs.

## Overall goal
Witcircle hosts Rank (NEET rank and college predictor, Dream, Mission counts) and Rapid Fire. NeetLive's website shows them through relays to Witcircle's server. This phase builds the whole NeetLive side and proves it against a stand-in Witcircle server in TEST. The real address, the shared key and Witcircle's contract arrive later (Phase 86, parked).

1. **Inbound contract v1 (proposal)** in `memory/neetlive/WITCIRCLE_INBOUND_V1.md`. It covers the Rank, Dream, Mission and Rapid Fire doors NeetLive calls, their request and response shapes, and the errors. It reuses the JeeLive app server's existing relay shapes wherever they exist. All of it is exam `neet-ug`: no JEE, BITSAT, COMEDK, JEE Advanced or WBJEE paths.
2. **Relays:**
   - Server-to-server, signed with the same HMAC scheme as feed v1 using `WITCIRCLE_FEED_KEY`, to the address `WITCIRCLE_SERVER_URL`.
   - A student is identified only by their feed pseudonym `p_<32 hex>`, never by phone or name.
   - Short timeouts and a circuit breaker.
3. **Calm when absent:** with no address, no key or the owner's Rank / Rapid Fire switches Off (the default), each screen shows a calm shell and never signs the student out.
4. **Student screens:**
   - "NEET rank & college predictor" shell
   - Dream meter out of 720
   - Mission counts
   - a Rapid Fire entry, hidden while Off

   Each one's states: Off (hidden), not connected ("try again"), loading and connected.
5. **Stand-in Witcircle server (TEST):** answers the inbound doors from TEST data, proving every state end to end. This includes slow, 5xx and garbage replies.
6. **Handover pack for the Witcircle team** in `memory/neetlive/WITCIRCLE_HANDOVER.md`:
   - the feed v1 how-to, with signing examples
   - the inbound v1 proposal
   - the NEET facts (180 = 45 × P / C / B / Z, MCQ A–D, +4 / −1, 720, series times IST)
   - the Hinglish word rules
   - what the website grades (results are server-graded on NeetLive)
   - a checklist of what Witcircle must send back

Same rules as Phase 83 (guards, routes ≥ 505 / 550, speed ≤ +5%, Hinglish unchanged, TEST only, spend 0, JeeLive unchanged, no git reset / commit / deploy).

## Functional requirements
- REQ-429 [always] The system shall document inbound contract v1 for Rank, Dream, Mission and Rapid Fire in `WITCIRCLE_INBOUND_V1.md`.
- REQ-430 [always] Relay requests shall be signed with the feed v1 HMAC scheme and shall name the student only by the `p_` pseudonym.
- REQ-431 [state] While the Witcircle address or key is missing, the Rank screen shall show "NEET rank & college predictor" with "Abhi jud nahi paaya. Thodi der baad try karein." and a Try again button (interpreted copy).
- REQ-432 [state] While the owner's Rank switch is Off (the default), the Rank entry shall be hidden from student navigation.
- REQ-433 [state] While the owner's Rapid Fire switch is Off (the default), the Rapid Fire entry shall be hidden from student navigation.
- REQ-434 [unwanted] If Witcircle times out, returns 5xx, returns malformed data or rejects the signature, then the relay shall return a calm 503 "try again" to the website.
- REQ-435 [unwanted] If a relay call fails for any reason, then the student shall stay signed in.
- REQ-436 [unwanted] If 5 relay calls fail within 60 seconds, then the relay shall stop calling Witcircle for 30 seconds and answer 503 at once (interpreted).
- REQ-437 [always] A relay call shall time out after 3 seconds (interpreted).
- REQ-438 [event] When Witcircle answers a Dream request, the website shall show the Dream meter on a 0–720 scale.
- REQ-439 [event] When Witcircle answers a Rank request, the website shall show the NEET rank and college list returned, never JEE / IIT / JoSAA words.
- REQ-440 [unwanted] If a Witcircle reply contains a phone, a name of another student or a non-NEET exam, then the relay shall drop those fields before showing anything (interpreted).
- REQ-441 [always] Super Admin › Witcircle feed shall show Rank and Rapid Fire switches (Off), "Server: set / not set", the relay error count (24 h) and the breaker state.
- REQ-442 [unwanted] If the address or key is missing, then turning the Rank or Rapid Fire switch On shall be refused with 409.
- REQ-443 [unwanted] If a student calls an owner relay setting, then the system shall answer 403.
- REQ-444 [always] Relay failures shall not change the speed or errors of website test-taking paths.
- REQ-445 [always] `WITCIRCLE_HANDOVER.md` shall contain every item listed in goal 6.

## Quality requirements
```
Q-8  Tag: Reliability.Lockout
     Scale: student sign-outs caused by relay failure
     Meter: stand-in fault matrix (timeout, 5xx, garbage, bad signature, breaker) × 20 each
     Must: 0
     Plan: 0
Q-9  Tag: Security.Exposure
     Scale: relay requests or website responses containing phone, PIN, name or session of a student
     Meter: stand-in captures every inbound request; scan website replies
     Must: 0
     Plan: 0
Q-10 Tag: Performance.RelayFail
     Scale: ms until the website shows the calm shell when Witcircle hangs
     Meter: stand-in hang, 20 trials
     Must: 3500 ms
     Plan: 3100 ms; with breaker open < 50 ms
Q-11 Tag: Performance.StudentIsolation
     Scale: % change in student start/save/submit p95 while relays fail continuously
     Meter: interleaved comparison ≥ 200 samples
     Must: ≤ +5%
     Plan: ≤ +2%
Q-12 Tag: UX.Words
     Scale: JEE/IIT/JoSAA/BITSAT/Maths/shift words on Rank / Dream / Rapid Fire screens in all states at 340/390/1440, light + dark
     Meter: walk
     Must: 0
     Plan: 0
Q-13 Tag: Cost.Spend
     Scale: USD spent
     Meter: counters
     Must: 0
     Plan: 0
```
