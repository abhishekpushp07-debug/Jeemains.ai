# Phase 7 · Outside connections answer "not available" (G1 part 3 of 6)

Phase version: phase-7
Context: `../overview.md`; pockets: `../plan/G00_G01.md` › Phase 7; fixed A / Y / Z: `../plan/README.md`. Phase 6 delivered: `HOST_LEDGER.csv` 379 rows, 0 open; collector, IndexNow site, Rapid Fire arena and Play link are configuration (empty = off); own-host links; live scripts guarded; `/downloads` 404 on preview (live re-check parked); the Rapid Fire card, result button and Play badge are hidden while empty, but **the header / bottom-bar QUIZ (Rapid Fire) button is still shown and inert**.

## Overall goal
Every outside connection NeetLive has (app server for Rank / Dream / Mission, Rapid Fire, App-first, event collector, CEO dashboard, IndexNow, paid AI) behaves correctly and kindly when it is not set up. The server answers "not available" quickly, the student sees a calm try-again or nothing, nobody is signed out, no page waits on it, and no money is spent without the owner's press. Each one's current switch state is recorded.

Decisions:
- **QUIZ / Rapid Fire button: hidden everywhere** (header, bottom bar, result, Home, any card) while Rapid Fire is Off or its address is empty (guide rule: Rapid Fire Off and hidden). Shown again only when the owner switches Rapid Fire On with a NeetLive address. The PENDING entry from Phase 6 is closed by this decision.
- Try-again copy for Rank / Dream / Mission uses the existing JeeLive wording and layout (words change in G3).
- Timeouts: each outside call ≤ 2 s total, never blocking the page's own data. If it's already shorter, leave it.
- No switch is turned On. The switch-state ledger records each switch's current value and where it's read.

## Functional requirements
- REQ-79 [state] While the app-server address is empty, Rank (GET/POST), Dream, Dream mocks, Dream cheered and Mission/me shall answer 503 with the try-again body, with no outbound request.
- REQ-80 [unwanted] If the app server is set but unreachable or slow, then each relay shall answer 503 within 2 s and the student shall stay signed in.
- REQ-81 [event] When the Rank, Dream or Mission screen receives a 503, the system shall show its try-again state with no error crash and no blank screen at 340 / 390 / 1440 px.
- REQ-82 [state] While Rapid Fire is Off or its address is empty, the system shall hide every Rapid Fire / QUIZ entry and its doors (connect, exchange, check) shall answer "not available".
- REQ-83 [state] While App-first is Off, the system shall serve the website to Android visitors and no glimpse.
- REQ-84 [state] While the collector setting or key is empty, the system shall send no event, and event code shall add no delay to any reply.
- REQ-85 [state] While the CEO keys are empty, the CEO API and signups shall answer 503 and return no data.
- REQ-86 [state] While the site is a preview or the IndexNow site setting is empty, the system shall send no IndexNow request.
- REQ-87 [always] No JeeLive search-verification file shall be served from the site.
- REQ-88 [always] Every paid-AI path shall run only on the owner's press; student automatic AI solving shall answer 410 (audit lists each path, its guard and file:line).
- REQ-89 [always] `/app/memory/neetlive/SWITCH_LEDGER.md` shall list every student-exposure and outside-connection switch with its current value, default, where it's stored and who can change it.
- REQ-90 [always] An isolated suite with every outside connection empty shall run a full student journey (sign-up → Home → paper → submit → result → analysis) green.

## Quality requirements
Q-7, Q-9, Q-11, Q-13, Q-17, Q-18, Q-19, Q-20 apply unchanged.
```
Q-21 Tag: Speed.OutsideTimeout
     Scale: ms worst-case reply of a relay with the app server set to a black-hole address
     Meter: isolated test, 10 trials
     Must: 2000
     Plan: 1500
```
```
Q-22 Tag: UX.NoCrash
     Scale: console errors other than the expected 503s on walked screens
     Meter: browser walk at 340 / 390 / 1440
     Must: 0
     Plan: 0
```
