# Phase 14: Rewards, weak sprints, practice rival, celebrations

Version: phase-14. Builds on Phase 13 (Rapid Fire core, `phase13/report.md`). Product rules: `../overview.md` (F-12, F-13, F-50).

**Goal:** every finished round now pays XP, coins and diamonds with JEELIVE's exact rules, keeps a daily streak, offers Weak Topic Sprint, Weak chapter revision and a Practice rival, and celebrates great moments tastefully.

Source of truth for every rule and copy line: JEELIVE reference (`/app/jeelive_reference/backend/gamify.py`, `sprints.py`, `duels.py`, `revision.py`, `frontend/src/components/game.tsx`, `frontend/src/rapid/WeakSprint.tsx`, `WeakSheet.tsx`, `MatchResult.tsx`, `CheerSquad.tsx`, `StreakGem.tsx`). Copy rules, reinterpret visuals in Wit Cards glass + jewel palette and the `src/kit/` interaction kit.

## Functional requirements

### Rewards (F-13)
- REQ-240 [event] When a round is completed, the system shall award XP = 10 × correct, +25 if accuracy ≥ 0.8 with ≥ 10 answered, +50 if perfect (total ≥ 10, all correct), +60 for a win (win needs ≥ 5 correct), else +20 for a duel with ≥ 1 answer.
- REQ-241 [event] When a round is completed, the system shall award coins = 2 × correct, +50 for a win, +30 for perfect.
- REQ-242 [unwanted] If the same round is completed again, then the system shall pay nothing more.
- REQ-243 [unwanted] If a round has 0 answered cards, then the system shall pay nothing and show "Answer at least one card to earn XP, coins and keep your streak alive."
- REQ-244 [always] The system shall compute level as floor(sqrt(xp/100)) + 1.
- REQ-245 [event] When a fresh (not weak, not repeat) round crosses a Phoenix streak of 3 / 5 / 10 / 15 / 20 correct in a row, the system shall award one red / blue / emerald / gold / kohinoor diamond.
- REQ-246 [unwanted] If a wrong, timed-out or skipped card occurs, then the system shall reset the Phoenix streak to 0.
- REQ-247 [unwanted] If the round is a weak or repeat round, then the system shall award no diamonds.
- REQ-248 [event] When a student finishes a round with ≥ 1 answer on an IST calendar day, the system shall set the day streak: unchanged if already played today, +1 if last played yesterday, otherwise 1.
- REQ-249 [state] While the last play day was exactly 2 days ago and the student holds a freeze, the system shall extend the streak by 1 and spend one freeze.
- REQ-250 [always] The system shall show the streak as 0 when the last play day is neither today nor yesterday, keeping best streak.
- REQ-251 [event] When the result opens, the system shall show the reward panel: title ("What a run!" / "Sprint complete" / "No cards answered"), tiles "XP", "COINS CREDITED", "DAY STREAK", the XP bar "Level N" and "X XP to Level N+1", "Current balance {coins} Coins", and the "DIAMONDS WON" panel with "Longest Phoenix streak: N".
- REQ-252 [event] When a round earns no diamond, the system shall show "No diamonds this time. 3 correct in a row lights the Red diamond."
- REQ-253 [event] When the level rises, the system shall show "LEVEL UP!" / "You reached Level N" / "Tap to continue", closing by itself after 2.6 s.
- REQ-254 [event] When a badge is first earned (First Sprint, First Blood, Sharpshooter, Flawless, On Fire, Unstoppable, Legend, Duelist, Champion), the system shall show "New badge · {title}".
- REQ-255 [state] While a round is in play, the system shall show the streak gem chip "n/next" (or "n MAX").
- REQ-256 [unwanted] If an offline round has not synced, then the system shall show "Rewards are not confirmed yet. Reopen this result to check." and pay once on sync.
- REQ-257 [event] When guest progress merges into an account, the system shall carry the guest's XP, coins, diamonds and streak over exactly once.

### Weak sprints and Practice rival (F-12)
- REQ-260 [event] When the student taps the "Weak Topic Sprint" card, the system shall deal the chosen 30/50/100 cards round-robin from up to 8 subtopics with ≥ 2 still-missed cards, most-missed first (JEELIVE `revision.py` rules).
- REQ-261 [unwanted] If no weak subtopic exists, then the system shall show "No weak subtopics yet" with "Play a few sprints or matches first. The subtopics you keep missing will build your Weak Topic Sprint."
- REQ-262 [event] When the student opens "Revision cards", the system shall list chapters with missed cards, "{N} cards to recover · {M} chapters", and start a revision of at most 30 of that chapter's missed cards.
- REQ-263 [unwanted] If nothing is missed, then the system shall show "Nothing to recover right now".
- REQ-264 [event] When the student taps "PLAY PRACTICE RIVAL", the system shall start a 30-card match against a bot with pace 4.0–6.5 s per card and accuracy 0.55–0.80 fixed per match.
- REQ-265 [state] While the student has ≥ 5 correct and the bot would catch up, the system shall hold the bot 1–3 behind (JEELIVE rubber-band rule).
- REQ-266 [event] When the match ends, the system shall show "VICTORY", "IT'S A TIE" or "GOOD FIGHT" by score, with "Your rival" · "Practice rival", and enter it in Battles.
- REQ-267 [unwanted] If the student leaves mid-match, then the system shall record a loss with no diamonds.

### Celebrations (F-50, owner: "all of the above, kept light" + "cheerleaders in skirt")
- REQ-270 [event] When a diamond is won mid-round, the system shall play a short Phoenix flight with sparks over the card without blocking the next card.
- REQ-271 [state] While 3+ correct are in a row, the system shall show a combo meter with a glowing "x{n} streak!" label.
- REQ-272 [event] When a result is "What a run!", a VICTORY, a level-up or a perfect round, the system shall play the cheer squad: our own illustrated cheerleaders in classic, fully clothed cheer uniforms with skirts, doing a short 8-count routine with pom-poms, over "CONGRATULATIONS!" (interpreted).
- REQ-273 [always] The system shall draw cheerleaders as stylised, modest, non-sexual illustrations, never real people or likenesses (interpreted).
- REQ-274 [event] When the cheer squad or a diamond plays, the system shall play a soft crowd-cheer sound at the app's softened sound level.
- REQ-275 [event] When the student taps anywhere during the cheer squad, the system shall close it.
- REQ-276 [state] While Reduce Motion or Smooth Mode is on, the system shall show still versions (no flight, no dancing) of every celebration.
- REQ-277 [state] While sound is muted, the system shall play no celebration sounds.

### Content fix from Phase 13 testing
- REQ-280 [unwanted] If a card's formula line contains its correct option's text, then the system shall hide that formula until the card is answered (interpreted).

## Quality requirements
```
Q-70  Tag: Rewards.Correctness
      Scale: payout mismatches vs JEELIVE formula
      Meter: 40 scripted rounds (solo, perfect, all-skip, weak, repeat, bot win/tie/loss, offline resend ×3, tampered) via API
      Must: 0   Plan: 0
Q-71  Tag: Rewards.Idempotency (money-like: lost or doubled coins breaks trust)
      Scale: duplicate payouts after resending one completion 5× in parallel
      Meter: concurrent API calls, 5 trials
      Must: 0   Plan: 0
Q-72  Tag: Streak.Timezone
      Scale: wrong streak results across IST midnight boundary cases (23:59 / 00:01 IST, gap 1/2/3 days, freeze 0/1)
      Meter: backend tests with frozen clock
      Must: 0   Plan: 0
Q-73  Tag: Celebration.Performance
      Scale: frames > 50 ms while a celebration plays on a mid Android-class profile (CPU 4× throttle)
      Meter: performance trace, 5 runs
      Must: ≤ 3   Plan: 0
Q-74  Tag: Celebration.Taste (trust / brand)
      Scale: owner-facing judgement on screenshots: cheerleaders modest, fully clothed, stylised; whole effect elegant, not loud
      Meter: human + screenshots both themes
      Must: pass   Plan: pass
Q-75  Tag: Result.Speed
      Scale: ms from Finish to reward panel numbers shown
      Meter: 10 tries
      Must: 1500   Plan: 600
Q-76  Tag: Layout
      Scale: cut or overlapping text on result, reward panel, level-up, weak sheet, rival match, cheer squad at 390×844 and 340×720, both themes
      Meter: automated + visual
      Must: 0   Plan: 0
```
