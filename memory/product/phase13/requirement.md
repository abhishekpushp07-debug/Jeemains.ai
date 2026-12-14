# Phase 13: Rapid Fire core (arena, picker, Solo Sprint, offline, results, Battles)

**Version:** phase-13
**Goal:** The Phoenix opens the Rapid Fire arena. The student picks chapters (Class 11 then Class 12) and plays a **Solo Sprint** on our own card bank (JEE or NEET), online or offline. They see JEELIVE's result screen, and every sprint appears in **Battles**.
- **Logic, rules, numbers and words:** JEELIVE's own, from `/app/jeelive_reference/` (`frontend/app/(tabs)/rapid.tsx`, `app/rapid/session.tsx`, `src/rapid/*`, `src/offline/*`, `backend/sprints.py`, `rapid_deck.py`, `gamify.py`).
- **Look:** new, following the Theme families rule. It **aligns with Home's theme**, is sophisticated, inspired by Home, and adds tasteful colour, never as loud as JEELIVE.

Context: [overview](../overview.md) (F-11, F-39, F-10).

## Pockets (a–z)
- a. Arena colour language: Home's glass plus a restrained jewel palette (sapphire, emerald, ruby, a touch of gold) for feedback and gems
- b. Arena shell and the arena bar in JEELIVE's placement: Home, Trophy, Arena (raised Phoenix), Gang, Store
- c. The Trophy, Gang and Store panels in their soon state
- d. Scope picker
- e. Quick Play ribbon and Solo Sprint tile
- f. Card counts 30 / 50 / 100
- g. Deal API (random per chapter, no repeated prompt, recently seen cards dealt last)
- h. Complete API (batch results; the server re-derives correctness)
- i. Anti-cheat (unknown or duplicate ids dropped, ms capped, atomic, idempotent)
- j. Card screen (prompt, formula, 4 options)
- k. The CardClock ring (20 s per card)
- l. Answer feedback, auto-advance, skip and swipe
- m. Sounds and haptics
- n. "Finish & see summary"
- o. Result screen
- p. Review missed / repeat missed
- q. Offline bank (parts and hashes, 6 h re-check)
- r. Offline round
- s. Offline keep and send (idempotent)
- t. History API
- u. Battles list
- v. Battle review
- w. Chapter page link "Rapid Fire this chapter"
- x. Sign-in pop-up wired after a guest's sprint
- y. Guest → account merge of sprints (registry plug-in)
- z. Fit 390 / 340, both themes, speed + regression

## Functional requirements
- REQ-209 [event] When the student taps the Phoenix "Quiz" key, the system shall open the Rapid Fire arena with its own bar, in JEELIVE's order: "Home", "Trophy", the raised "Arena", "Gang", "Store". (REQ-49's "Jald aa raha hai" is superseded)
- REQ-210 [event] When the student taps "Home" on the arena bar, the system shall return to the app's Home.
- REQ-211 [state] While Trophy, Gang and Store are not built, their panels shall show their name with "Jald aa raha hai". (Phases 15–21)
- REQ-212 [always] The arena shall use Home's current theme (dark smoked or light pearl glass) with a restrained jewel palette for feedback, never neon or loud.
- REQ-213 [event] When the student taps the "Quick Play" ribbon, the system shall open the scope picker:
  - JEE: the tabs "ALL PCM", "English", "Logical Reasoning"
  - NEET: the tab "ALL PCB"
  - each lists whole subjects and chapters, with Class 11 first and then Class 12, under headings (Biology under Botany and Zoology).
- REQ-214 [always] The "Solo Sprint" tile shall show "{n} cards · 20 s", with n chosen from 30, 50 or 100 (default 30).
- REQ-215 [event] When the student starts a Solo Sprint, the server shall deal n cards from the picked scope, split evenly across the picks, with no repeated prompt. Cards seen in the student's last 40 sprints are dealt only after unseen ones.
- REQ-216 [always] Each card shall show the prompt, a typeset formula where present, 4 options, and a 20-second CardClock ring.
- REQ-217 [event] When the student picks an option, the system shall lock the answer, show it as correct or wrong with the right option marked, play the matching sound and haptic, and move on after 1000 ms (correct) or 2400 ms (wrong).
- REQ-218 [unwanted] If 20 seconds pass with no answer, then the system shall record "timed out", show the right option, and move on after 2400 ms.
- REQ-219 [event] When the student taps "Skip" or swipes left, the system shall record "skipped" and show the next card.
- REQ-220 [event] When the student taps "Finish & see summary", the system shall record every unanswered card as skipped and show the result.
- REQ-221 [event] When a sprint completes, the server shall decide correct and incorrect from its own answer key, drop unknown or duplicate card ids, cap each time at 21000 ms, and complete it only once.
- REQ-222 [always] The result screen shall show JEELIVE's content:
  - the title "What a run!" (accuracy at least 80% with at least 10 answered), "Sprint complete" or "No cards answered"
  - "{exam} · Solo Sprint"
  - "SESSION SCORE" with score / total and "Answered accuracy X% (c/a answered)"
  - Correct, Incorrect, Skipped, Timed out
  - "Worth revising (from this session)" with up to 5 topics
  - the buttons "Review N missed cards", "Repeat missed as a fresh session", "Start another session", "Done"
- REQ-223 [event] When the student taps "Review N missed cards", the system shall show each missed card with the student's choice, the right answer and its explanation.
- REQ-224 [event] When the student taps "Repeat missed as a fresh session", the system shall start a new sprint with exactly the missed cards.
- REQ-225 [unwanted] If the server can't be reached, or doesn't deal within 4000 ms, then the system shall play the sprint offline from the phone's card bank.
- REQ-226 [always] The phone's card bank shall download per-subject parts listed with hashes, fetch only changed parts, and re-check the list at most every 6 hours.
- REQ-227 [event] When an offline sprint ends, the system shall keep it on the phone (up to 200) and show "Internet chala gaya, par aapke answers phone par rakhe hain…".
- REQ-228 [event] When the connection is back, the system shall send kept sprints oldest first, each exactly once (by request id).
- REQ-229 [event] When a sprint is completed, the system shall add it to Battles, newest first. Each row shows score / total, "Solo Sprint · {chapter or Mixed}" and the day.
- REQ-230 [event] When the student taps a Battles row, the system shall open that sprint's review.
- REQ-231 [state] While the student has no sprints, Battles shall show "Tumhari sab Rapid Fire battles yahan dikhengi" with "Quiz kholo". (REQ-62 and REQ-63 stay)
- REQ-232 [event] When the student taps "Rapid Fire this chapter" on a chapter page, the system shall start a Solo Sprint on that chapter.
- REQ-233 [event] When a guest's sprint completes, the system shall show the sign-in pop-up "Save your progress", following REQ-170 and REQ-171.
- REQ-234 [event] When a guest signs up or signs in, the system shall merge their sprints into the account exactly once.
- REQ-235 [unwanted] If the card bank has no cards for the picked scope, then the system shall show "Is chapter mein abhi cards nahi hain" and keep the picker open. (interpreted)

## Quality requirements
```
Q-35 Tag: Performance.Deal
     Scale: ms from tapping Start to the first card drawn (online, warm)
     Meter: browser timing, 10 trials
     Must: 1500
     Plan: 600
```
```
Q-36 Tag: Performance.CardFlow
     Scale: long tasks (>50 ms) during a 30-card sprint
     Meter: browser performance observer, 2 trials
     Must: 5
     Plan: 0
```
```
Q-37 Tag: Integrity.Scoring
     Scale: sprints whose server score differs from a recount against the answer key, out of 20 scripted sprints (incl. tampered submissions)
     Meter: API script
     Must: 0
     Plan: 0
```
```
Q-38 Tag: Integrity.OfflineOnce
     Scale: duplicate sprints in history after sending the same offline round 3 times
     Meter: API script
     Must: 0
     Plan: 0
```
```
Q-39 Tag: Look.Sophisticated
     Scale: tester design verdict on the arena, card and result screens in both themes (elegant, tasteful colour, not loud)
     Meter: screenshots + design judgement
     Must: no loud, clashing or cluttered screens
     Plan: feels as refined as Home
```
```
Q-40 Tag: Layout.Fit
     Scale: cut or overlapping texts and controls on all Phase 13 screens at 390×844 and 340×720, both themes
     Meter: screenshots + DOM overflow check
     Must: 0
     Plan: 0
```
