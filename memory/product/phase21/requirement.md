# Phase 21: Trophy Room, Friends League, Gang War legends, Champions Wall, crown share

Version: phase-21. Builds on Phases 13–20. Product rules: `../overview.md` (F-20).

Note from the reference: JEELIVE has **no** tiers, divisions or promotion/demotion. "Leagues" are a weekly Friends League plus an all-time Gang War board; we copy that, nothing more.

Source of truth: JEELIVE reference `backend/leagues.py`, `gamify.py` (`ist_week`, `week_ends_in`, week_stats, `/leaderboard`, badges), `cups.py` (`/cups/champions`), `daily.py` (top/yesterday), `frontend/src/rapid/TrophyTab.tsx`, `Leagues.tsx`, `ChampionsWall.tsx`, `CrownShare.tsx`, `src/shareCard.ts`. Copy rules and copy; visuals in Wit Cards glass + `src/kit/`. All share text says **Wit Cards**.

Placement: the arena's Trophy tab becomes the **Trophy Room** (replacing "Jald aa raha hai"; the Phase 18 Trophy Cabinet card moves inside it). Diamond Rush and daily quests move from the arena home into Trophy Room → Rewards. The Champions Wall sits on the arena home.

## Functional requirements

### Trophy Room
- REQ-480 [event] When the student opens the Trophy tab, the system shall show "Trophy Room" with segments "Ranks / Rewards / My matches".
- REQ-481 [state] While on Ranks, the system shall show sub-segments "All India / Friends / Gang War" (guests: All India only).
- REQ-482 [event] When All India is chosen, the system shall show the practice-XP board of the student's exam: "Your rank #N" with "{xp} XP · Level {n}", top 100 rows (medal, name, crown, "Level · wins", XP), empty "Nobody on the board yet. Play a sprint and take the first spot!", footer "Ranked by Rapid Fire practice XP. Not exam ranks.".
- REQ-483 [state] While on Rewards, the system shall show in order: streak card ("{n} day streak", "Best {n} · {n} streak freezes", "Done for today. See you tomorrow!" / "Play one match today to keep it burning."), Diamond Rush, "Daily quests" (progress, "{progress}/{goal} · {coins} coins", "Claim" / "Claimed ✓" / "Going"), Diamond Vault, Trophy Cabinet, and "Trophies" (10 badges, 3 per row, earned gold, locked dimmed with a lock, title and body).
- REQ-484 [state] While on My matches, the system shall show "Matches / Solo sprints" with "WON / TIE / LOST" or place chips, empty "No matches yet. Hit PLAY in the Arena!" / "No sprints yet. Try a Solo Sprint.", each row opening its review (same data as Battles).

### Friends League
- REQ-490 [always] The system shall run a weekly Friends League per student over their circle (self + up to 500 friends, minus blocked), Monday 00:00 to Sunday 23:59 IST, ranked by weekly XP, then wins.
- REQ-491 [state] While on Friends, the system shall show "FRIENDS LEAGUE · {week}", "Race your friends", "Resets in {d}h · top 3 win 150 / 100 / 50 coins", "This week" / "All time", top 100, footer "Weekly XP from every sprint and match. Practice only, not exam ranks.".
- REQ-492 [state] While the circle is just the student, the system shall show "Your league is just you for now. Add friends with their Friend Code and race them every week." with "Add friends".
- REQ-493 [event] When a new week starts and the student was top 3 of last week's table with ≥ 3 players scoring XP, the system shall show "LAST WEEK'S PODIUM" with "COLLECT {n} COINS" / "You finished 1st/2nd/3rd!", pay once, then "Prize collected ✓" / "+{n} coins added!" with confetti.
- REQ-494 [unwanted] If not eligible or already claimed, then the system shall show "No prize this time. Finish in the top 3 of a league with at least 3 active players." / "You already collected this prize.".

### Gang War legends
- REQ-497 [state] While on Gang War, the system shall show "GANG WAR · TOP 100" / "Gang War legends": all-time players by correct answers scored in finished Gang Wars (bots excluded), then wins; "You: #{rank} · {score} points in {n} wars" or "Fight a Gang War to get on this board"; rows "{score} pts" / "{matches} wars · {wins} won"; empty "No Gang War yet. Open your gang and press GANG WAR to battle another gang!"; footer "Points = correct answers scored for your gang in Gang vs Gang battles.".

### Champions Wall
- REQ-500 [state] While real players have won tonight's (from start) or last night's (until doors open) Cup Night cups, the system shall show on the arena home "CHAMPIONS WALL · CUP NIGHT", "Tonight's champions" / "Last night's champions" with a count, a spotlight on the champion with most crowns, then up to 12 cards; hidden when empty and during the doors-open window; blocked players hidden.
- REQ-501 [event] When the student taps "Cheer" on a champion card, the system shall play that champion's cheer squad (interpreted: on this phone).

### Crown share
- REQ-505 [event] When the student taps "Share on WhatsApp" on the crown celebration or in the Trophy Cabinet, the system shall make the 4:5 card "WIT CARDS · RAPID FIRE", "CUP CHAMPION", "FIRST CROWN" / "CROWN #n" / "{n} CUPS WON" · GOLD/SILVER, "Cup Night|Knockout Cup · {size} players · {label}", "Think you're faster? Beat me!", Friend Code, and the WhatsApp caption naming Wit Cards.
- REQ-506 [unwanted] If sharing cannot open, then the system shall show "Sharing could not open. Try again, or send the message only.".

### Fixes carried from Phase 20 testing
- REQ-510 [always] The system shall show the profile line as "{title} · Level N".
- REQ-511 [event] When an arena theme is equipped in the Store, the system shall apply the arena tint immediately.

## Quality requirements
```
Q-130 Tag: League.Correctness
      Scale: wrong ranks, wrong week boundaries (Sun 23:59 → Mon 00:00 IST), podium prizes paid twice or to ineligible players
      Meter: backend tests with daily QA clock (+7d), 3-, 2- and 10-player circles, parallel claims
      Must: 0   Plan: 0
Q-131 Tag: Board.Correctness
      Scale: wrong ranks on All India XP board and Gang War legends vs reference sort (bots excluded)
      Meter: backend test on test data
      Must: 0   Plan: 0
Q-132 Tag: Privacy
      Scale: blocked players visible on league, wall or boards; phone numbers or others' Friend Codes leaked
      Meter: API probes
      Must: 0   Plan: 0
Q-133 Tag: Speed
      Scale: Trophy Room first open to content (ms, median of 10)
      Meter: browser timing
      Must: 1500   Plan: 600
Q-134 Tag: Layout
      Scale: cut or overlapping text on all Trophy Room segments, Champions Wall, podium, crown share card at 390×844 and 340×720, both themes
      Meter: automated + visual
      Must: 0   Plan: 0
```
