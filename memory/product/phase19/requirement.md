# Phase 19: All India Rapid (the daily run) and its Misfires

Version: phase-19. Builds on Phases 13–18. Product rules: `../overview.md` (F-18).

Source of truth: JEELIVE reference `backend/daily.py`, `gamify.py` (award, streak), `scope.py`, `frontend/src/rapid/daily.ts`, `AllIndiaCard.tsx`, `DailyPopup.tsx`, `DailyParts.tsx`, `DailyMisses.tsx`, `DailyShare.tsx`, `DailyScenes.tsx`, `app/rapid/daily.tsx`, `app/rapid/daily-styles.tsx`. Copy rules and copy text; visuals in Wit Cards glass + `src/kit/`. All share text and share cards say **Wit Cards** (never JEELIVE / jeelive.ai).

## Functional requirements

### Daily deck
- REQ-410 [always] The system shall deal one deck per exam per IST day, the same for every player: JEE 45 cards (15 Physics, 15 Chemistry, 15 Maths, 15 different chapters each, interleaved P, C, M); NEET 45 cards (15 Physics, 15 Chemistry, 15 Biology) (interpreted: JEELIVE was JEE only).
- REQ-411 [always] The system shall build each deck deterministically (seeded by exam and day), never reuse a card from an earlier day, skip diagram cards, retired cards and duplicate prompts.
- REQ-412 [event] When 00:00 IST arrives, the system shall open the new day's deck and show the countdown to the next.
- REQ-413 [unwanted] If today's deck is not ready, then the system shall show "Today's All India Rapid is not ready yet. Please try again in a minute.".

### Playing
- REQ-415 [event] When the student taps "PLAY NOW", the system shall show "SAME 45 PCM CARDS · ALL OF INDIA" (NEET: "PCB") / "20 seconds a card. Pen down. Go!", a 3 s countdown, then cards with 20 s each plus 2.5 s grace, kept by the server.
- REQ-416 [always] The system shall allow one try per day; reopening resumes the card on screen ("Your round is on" / "Card N of 45 · the clock is running" / "CONTINUE").
- REQ-417 [always] The system shall send cards without answer key or explanation, reveal them only after the answer, ignore early answers, and count a card left past 22.5 s (including a closed app) as timed out.
- REQ-418 [event] When the student taps "Leave All India Rapid" / finish, the system shall end the run and mark unreached cards skipped.
- REQ-419 [unwanted] If the network fails mid-run, then the system shall show "{msg} Your answer is safe — tap Retry." and resend the same answer safely.
- REQ-420 [unwanted] If the student is offline, then the system shall explain All India Rapid needs the internet (not offered offline).
- REQ-421 [event] When a run ends with ≥ 1 answered, the system shall pay once by the Phase 14 rules (no win bonus), advance the day streak, award Phoenix-streak diamonds, and add wrong/timed-out cards to Revision cards.

### Board
- REQ-425 [always] The system shall rank by most correct, then lower total time, then earlier finish; exact place, no percentile; test accounts on a separate board.
- REQ-426 [event] When a run finishes, the system shall show the student's rank on the live board immediately.
- REQ-427 [event] When the student opens the board, the system shall show today's top 100 with rank, name (default "JEE Aspirant" / "NEET Aspirant"), avatar, level, crown, correct and time, plus the student's own place beyond 100.
- REQ-428 [state] While on the arena, the system shall show the All India card: kicker "ALL INDIA RAPID FIRE · TODAY", "LIVE · N" and countdown chips, state copy ("Play for #1 in India" / "45 PCM cards · 20 s each · {n} played" or "be the first!" / "PLAY NOW"; "#N in India" or "Done for today" / "c/45 · N played today" / "SEE ALL INDIA BOARD"), and the champion line "Today's #1: {name|You} · c/45" else "Yesterday's champion: …".
- REQ-429 [event] When the student enters the arena before finishing today's run, the system shall offer the popup "TODAY'S BIG MATCH" / "All India Rapid is live!" (or "Finish what you started!") with EXIT and ENTER/CONTINUE, at most once per day per session (interpreted).
- REQ-430 [event] When the student chooses a card look (Space Race, World Cup, Lion Clash, Cavalry Race, Bullseye), the system shall restyle the All India card on this phone.

### Result, Misfires, share
- REQ-435 [event] When a run finishes, the system shall show the result: "ALL INDIA RAPID FIRE · {day}", "#N in India" / "of N player(s) today", "c/45 cards right", "x.x s total time", reward panel titled "Top 10 in India!" / "Top 100 in India!" / "All India round done" (confetti for top 10, victory for top 100, needs ≥ 1 correct), board "All India board · today", footer "45 new PCM cards at midnight. Same cards for everyone, one try.".
- REQ-436 [event] When the student opens "Misfires · {n}", the system shall list their wrong, timed-out and skipped cards with "CARD n · SUBJECT", tag, chapter, prompt, formula, "You chose", "Correct", explanation, summary "x wrong · y timed out · z skipped" and subject filters.
- REQ-437 [always] The system shall seal cards the student never reached: "N cards you did not reach are not shown. All of India plays the same cards today, so their answers stay sealed.".
- REQ-438 [unwanted] If the run is not finished, then the system shall refuse Misfires with "Finish this All India Rapid round first.".
- REQ-439 [state] While a run has no misses, the system shall show "No misfires. Flawless!" / "Every card right today.".
- REQ-440 [event] When the student taps "SHARE MY RANK", the system shall make a 4:5 Wit Cards champion card ("WIT CARDS · ALL INDIA RAPID FIRE", "#N IN INDIA", players, day, c/45, time, avatar, name, "Same 45 PCM cards for every JEE student. Beat me!", Friend Code) and a WhatsApp caption naming Wit Cards.

## Quality requirements
```
Q-110 Tag: Daily.Fairness (trust)
      Scale: players receiving different decks the same day, repeated cards across days, answers leaking before answering or via Misfires of unreached cards
      Meter: 10 simulated days × 2 exams via controlled clock + API probes
      Must: 0   Plan: 0
Q-111 Tag: Daily.OneTry
      Scale: second runs or double payouts per student per day under parallel /start and replays
      Meter: concurrency test
      Must: 0   Plan: 0
Q-112 Tag: Board.Correctness
      Scale: wrong ranks vs a reference sort for 2,000 synthetic runs (test board)
      Meter: backend test
      Must: 0   Plan: 0
Q-113 Tag: Board.Speed under load
      Scale: p95 ms of board/status with 500 players finishing within 60 s
      Meter: load script on test board
      Must: 800   Plan: 200
Q-114 Tag: Midnight (IST)
      Scale: wrong behaviour across 23:59:30 → 00:00:30 IST (run in progress, new deck, countdown)
      Meter: controlled clock
      Must: 0   Plan: 0
Q-115 Tag: Layout
      Scale: cut or overlapping text on All India card (5 looks), popup, play, result, board, Misfires, share card at 390×844 and 340×720, both themes
      Meter: automated + visual
      Must: 0   Plan: 0
```
