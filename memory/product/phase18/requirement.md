# Phase 18: Knockout Cups, Cup Night, crown and Cheer Squad levels

Version: phase-18. Builds on Phases 14–16 (rewards, live matches, friends, gangs, watching). Brings forward from Phase 21 the crown celebration and Cheer Squad levels, because both come straight from cup wins. Product rules: `../overview.md` (F-17, part of F-20).

Source of truth: JEELIVE reference `backend/cups.py`, `jobs.py`, `squads.py`, `gamify.py` (`crown_of`, cup_champion badge), `duels.py` (winner/tie_break), `frontend/app/rapid/cup/index.tsx`, `cup/[cid].tsx`, `cup/night.tsx`, `src/rapid/CupNight.tsx`, `NightReminder.tsx`, `CrownCelebration.tsx`, `CupShowcase.tsx`, `CheerSquad.tsx`, `app/rapid/squads.tsx`. Copy rules and copy text; visuals in Wit Cards glass + `src/kit/`. Share text says **Wit Cards**.

Placement: Knockout Cup and Cup Night open from the arena (a Cup Night banner on the arena home, and a "Knockout Cup" entry). Trophy tab stays "Jald aa raha hai" except a **Trophy Cabinet** card (crown, cup stats, Cheer Squad) reachable from it; full Trophy Room, leagues and profiles come later.

## Functional requirements

### Knockout Cups
- REQ-370 [event] When the student taps "FIND A CUP" (Open · anyone) with size 4/8/16, the system shall seat them in the oldest open cup of that size and scope with seats, else create one.
- REQ-371 [event] When the student taps "CREATE CUP" (Friends · invite), the system shall invite chosen friends (max 15) or a gang (max 40 members).
- REQ-372 [unwanted] If an invitee is not a friend, then the system shall show "Add this player with their Friend Code first.".
- REQ-373 [unwanted] If no friends or gang are picked, then the system shall show "Pick friends or a gang for your cup.".
- REQ-374 [unwanted] If the student is already in an active cup, then the system shall show "Finish the cup you are in first.".
- REQ-375 [always] The system shall keep cups free with no entry fee.
- REQ-376 [event] When an open cup fills or its 40 s lobby ends, the system shall fill empty seats with practice rivals and draw the bracket.
- REQ-377 [event] When a friends cup fills, its host taps "START" (≥ 2 players), or its 300 s lobby ends, the system shall draw the bracket with byes for empty seats.
- REQ-378 [unwanted] If a friends cup has fewer than 2 players at lobby end, then the system shall show "Not enough players" / "Nobody joined in time. Try an Open Cup: rivals are always ready.".
- REQ-379 [unwanted] If a non-host taps START, then the system shall show "Only the player who opened the cup can start it.".
- REQ-380 [always] The system shall play every cup match as 15 cards, all matches of a round starting together, the next round 10 s after the last match of the previous one is decided.
- REQ-381 [always] The system shall advance the match winner, breaking draws by non-forfeiter, then human over bot, then lower total time.
- REQ-382 [unwanted] If a player leaves after the cup starts, then the system shall count it as a loss ("The cup has started. Leaving a match now counts as a loss.").
- REQ-383 [state] While a cup runs, the system shall show the bracket (Round of 16 / Quarter-finals / Semi-finals / Final), "LIVE" / "Starts in {n}s" badges, and "Your match is ready!" / "You're through. Next round soon…" / "You're out. Keep watching!".
- REQ-384 [event] When a cup finishes, the system shall pay once: champion (human) 30 + 40×(humans−1) coins; runner-up 15×(humans−1) coins when humans > 2; diamonds by size (4: red 3 / red 1; 8: red 3 + blue 2 / red 2; 16: blue 3 + emerald 1 / blue 1 + red 2); a cup with one human pays the champion 1 red only.
- REQ-385 [event] When a cup finishes, the system shall show "YOU WON THE CUP!" with "+{prize} coins for you", or "Knocked out this time. Next cup is yours!".
- REQ-386 [event] When a student enters a cup's 6-letter watch code, the system shall open spectator view for that cup (max 100), else "No cup has this code…" / "100 people are already watching this cup.".

### Cup Night
- REQ-390 [always] The system shall run Cup Night daily at 8:00 pm IST, doors opening at 7:00 pm, scope "PCM Mixed" for JEE and "PCB Mixed" for NEET (interpreted: NEET added), 15 cards a match, free.
- REQ-391 [event] When a student taps "JOIN CUP NIGHT" while doors are open, the system shall reserve a seat and show "You're in! Stay close." / "At {time} your cup is drawn and your first match starts by itself.".
- REQ-392 [unwanted] If doors are not open yet or tonight's has started, then the system shall show "Doors open at {t}. Come back then to take your seat." / "Tonight's Cup Night has started. The next one is tomorrow at {t}.".
- REQ-393 [event] When 8:00 pm IST arrives, the system shall split seat holders evenly into cups of up to 16 per exam, fill with practice rivals and start, even if nobody has the app open.
- REQ-394 [unwanted] If a seat holder is in another active cup at the draw, then the system shall skip them and show "You were still in another cup".
- REQ-395 [state] While within 15 min of the start, the system shall block a seat holder from other cups with "Cup Night starts at {t} and your seat is waiting. Leave Cup Night first to play another cup now.".
- REQ-396 [event] When 7:55 pm IST arrives, the system shall show seat holders an in-app reminder "CUP NIGHT · {time}" / "Your seat is ready!".
- REQ-397 [event] When a Cup Night cup finishes, the system shall add the bonus: champion +1 gold +1 emerald, runner-up +1 blue.
- REQ-398 [state] While Cup Night is approaching or live, the system shall show the arena banner ("DOORS ARE OPEN", "YOU'RE IN ✓", "YOUR CUP IS ON", "CHAMPIONS CROWNED") and the Cup Night page headlines ("DOORS OPEN IN", "STARTS IN", "DRAWING THE CUPS", "LIVE NOW", "NEXT CUP NIGHT IN"), "Who's in (n)", "Tonight's cups (n)", "How Cup Night works".

### Crown, Trophy Cabinet, Cheer Squad levels
- REQ-400 [event] When a student wins their first cup, the system shall show the crown celebration "FIRST CROWN" / "You are a Cup Champion!" with the gold line (beat real players) or silver line, once per cup, then the cheer squad.
- REQ-401 [event] When a student wins a later cup, the system shall show "CROWN #n" / "Champion again!".
- REQ-402 [always] The system shall show the crown (gold if any cup was won against real players, else silver) next to the student's name in matches, results, watch views and friends lists.
- REQ-403 [event] When the student opens the Trophy Cabinet, the system shall show "CUPS WON", "VS REAL PLAYERS", "CUPS PLAYED", "WIN %", "LATEST TITLES", "CHEER SQUAD · LEVEL n", empty state "No crown yet" / "Win a Knockout Cup and the crown sits next to your name everywhere.".
- REQ-404 [always] The system shall unlock Cheer Squads at 1 / 3 / 8 / 15 cup wins: Rookie Squad, Golden Glam, Royal Sapphire, Kohinoor Legends.
- REQ-405 [event] When the student buys a squad early with diamonds (Golden Glam red 8 + blue 2; Royal Sapphire blue 6 + emerald 2; Kohinoor Legends emerald 3 + gold 2), the system shall deduct once and unlock it. No real money is involved.
- REQ-406 [unwanted] If diamonds are short, then the system shall show "Not enough diamonds. You need {short}. Win them in cups and Phoenix streaks.".
- REQ-407 [state] While a squad is equipped (or best unlocked, else Rookie), the system shall use its look (LEVEL n beams, bursts, confetti) in every cheer squad celebration with the pill "LEVEL {n} · {TITLE}".
- REQ-408 [always] The system shall draw every squad level as our own stylised, modest, fully clothed cheerleaders with skirts and pom-poms, each level a richer uniform and stage (interpreted).

## Quality requirements
```
Q-100 Tag: Cup.Correctness (trust)
      Scale: wrong advancers, wrong byes, rounds stuck > 30 s, double or missing payouts
      Meter: 20 scripted cups (4/8/16, open+friends, bots, forfeits, ties, 1 human) + 2 Cup Nights via controlled clock
      Must: 0   Plan: 0
Q-101 Tag: CupNight.Schedule (IST)
      Scale: draws not starting within 10 s of 20:00 IST with no app open; wrong door/start errors
      Meter: backend test with controlled clock
      Must: 0   Plan: 0
Q-102 Tag: Diamonds.Spend (money-like)
      Scale: double deductions or unlocks without enough diamonds under 5 parallel buys
      Meter: API concurrency test
      Must: 0   Plan: 0
Q-103 Tag: Cup.Speed
      Scale: seconds from open cup lobby end to first card
      Meter: 5 tries
      Must: 15   Plan: 8
Q-104 Tag: Celebration.Taste
      Scale: owner-facing judgement: 4 squad levels modest, fully clothed, stylised, increasingly rich; crown elegant
      Meter: human + screenshots both themes
      Must: pass  Plan: pass
Q-105 Tag: Layout
      Scale: cut or overlapping text on cup hub, lobby, bracket (16), Cup Night, crown, cabinet, squads at 390×844 and 340×720, both themes
      Meter: automated + visual
      Must: 0   Plan: 0
```
