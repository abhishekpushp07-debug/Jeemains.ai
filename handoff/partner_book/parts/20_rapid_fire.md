# Part 2 — Rapid Fire: every mode and every rule

Every number in this part is read from JEELIVE's code when the book is built (the build stops if one differs). The code's own notes for each rule are in Appendix B, and every table in full is in Appendix D.5.

## 2.1 Who plays: students and guests

- **Rapid Fire never asks anyone to sign in.** A person with no account is a **guest**, shown everywhere as **"Guest N"**. N comes from one counter that only goes up, so a number is never given twice.
- The device keeps a random secret (never in a link, never in a log); only its SHA-256 is kept on the server. The same secret brings back the same guest and number, also after a sign-out. Signing in or up is a fresh start: the guest's games stay with the Guest number.
- A guest gets the same short grant as a student (**15 minutes**, renewed as they play). At most **60 new guests an hour** from one network; the 61st reads: "Abhi is network se bahut naye guests aaye hain. Thodi der baad phir try karo, ya sign in karke khelo."
- A guest plays everything **except what needs an account**: friends, gangs and a name of their own. Those show the guest door ("Sign in karke", `GuestDoor.tsx`).
- A student's Rapid Fire identity is verified from their sign-in. Phone numbers are never kept in clear text: only an HMAC (for an exact-number search) and the last 4 digits (for masked names).

[[shots: g15_gang_guest | The Gang tab for a guest: what signing in brings ; t01_gang_signed_in | The Gang tab signed in (TEST account): the Friend Code box, gangs and friends]]

## 2.2 What a round is played on

- Subjects, in this order: **Physics, Chemistry, Mathematics, English, Logical Reasoning** (short names: Maths, Reasoning). "PCM Mixed" is the three whole subjects.
- The picker ("Battleground") opens on the PCM tab with **nothing ticked**. A student may tick **any number of chapters** (up to 150 picks); Select all and Clear are there.
- A round has **30, 50 or 100 cards**, **20 seconds a card**. When the chosen chapters are too small for 50 or 100 cards, the largest count that fits is dealt.

[[shots: g06_chapter_picker | The chapter picker: subject tabs, Select all, chapters (nothing ticked) ; g20_revision_cards | Revision cards: the sheet of weak cards and Weak Topic Sprint]]

## 2.3 Solo Sprint and Weak Topic Sprint

- A sprint is dealt as **fresh cards**, a **weak chapter**, the **weak subtopics** the student keeps missing (Weak Topic Sprint), or the **missed cards again**.
- A card shows its prompt, its options (and a diagram when it has one: Part 5.2, the card's `diagram`), the 20-second clock; after an answer the right option, the explanation and the formula show, then **Next**.
- The finish pays **once**: a sprint already closed answers as it did then (a retry never pays twice).
- **Without internet**, a phone deals a Solo Sprint from its own copy of the cards (`rf_bank`) and sends it when the line is back; the same request id is the same sprint.

[[shots: g07_sprint_card | A Solo Sprint card: the prompt, four options, the 20-second clock ; g08_sprint_answered | After an answer: the right option and the explanation ; g09_sprint_result | The sprint's result]]

## 2.4 Matches: Quick Match, Practice Rival, friends

- A match is **30 cards**, the same for every player, live: each player sees the others' scores rise (WebSocket push, with polling as a fallback).
- **Quick Match** pairs a student with a host seen in the **last 6 seconds**. When no student comes, a **practice rival** (a bot with a name from the bot names table) takes the seat; it paces itself and never lowers its score.
- **Practice Rival** ("PHY CHEM MATHS · Revision" tile) is always against a rival.
- A waiting room waits **120 seconds**. A match has **up to 5 players**, and **up to 100 people** may watch it.
- **The entry show:** 0.5 s build-up, 3.5 s per player, 1.3 s VS slam, 0.7 s FIGHT (2 players = 9.5 s, 5 players = 20 s), each player with their entry effect and its sound.
- **Live order:** players who left go last, then the higher score, then the less answer time.
- **Watchers see scores, streaks and progress, never the cards**, so nobody can help a player from outside. Friends, gang mates and everybody in the same cup may watch.

[[shots: g10_match_entry | A Practice Rival match: the entry show ; g11_match_live | The live race ; g12_match_result | The match's result]]

## 2.5 Play Friends and Match Rooms

- Challenge **one friend, several friends (up to 4) or a whole gang**, or send a WhatsApp link. **Up to 5 players** a match.
- A room stays open **3 minutes** (180 s). It starts when the single invited friend accepts, when the host presses START, when all 5 seats are full, when everyone invited has answered, or at the 3-minute mark with whoever joined. Up to 25 invites.
- Friends are made **only with a Friend Code** (yours to share, a box for a friend's; one add makes both friends). Up to 500 friends; "online" means seen in the last 60 seconds.
- Gangs: a name and one of 8 emblems (lion, eagle, thunder, crown, shield, dragon, wolf, rocket); **up to 20 members** (a **coaching-batch gang**, which anyone with its link can join, holds **up to 200**); a player is in up to 10 gangs. Any member can challenge the whole gang; **Gang vs Gang** battles fill the Gang War board (the top 100 scorers of every battle ever played).

## 2.6 Knockout Cup and Cup Night

- **Single elimination, 15-card matches**; every round starts for everyone at the same moment; the cup moves on by itself as soon as a round is decided. Round names: Round of 16, Quarter-finals, Semi-finals, Final.
- **Open Cup:** 4, 8 or 16 seats, anyone can join; practice rivals take the seats nobody filled; it waits 40 seconds. **Friends Cup:** 4, 8 or 16 seats for the host's friends or one of their gangs; it waits up to 5 minutes; the host may start early and empty seats become byes. 10 seconds between rounds.
- Every cup has a **6-letter watch code**; up to 100 people can follow it live.
- **Diamonds for the winner and the runner-up**, by the cup's size: 4 seats: 3 red, and 1 red; 8 seats: 3 red + 2 blue, and 2 red; 16 seats: 3 blue + 1 emerald, and 1 blue + 2 red.
- **Cup Night:** one cup night every day at the time the server names (8 pm IST by default). Doors open an hour before; on the dot everybody is drawn into cups of up to 16; practice rivals fill empty seats; PCM whole subjects; the crown sits next to the winner's name.
- **Cheer Squads:** the dancers who cheer for a champion in their Trophy Cabinet. Every level opens with more cup wins, or can be bought early with streak diamonds.

[[shots: g17_cups | The Knockout Cup screen ; g18_cup_night | Cup Night ; g19_squads | Cheer Squads]]

## 2.7 All India Rapid (once a day)

- **The same 45 PCM cards** (15 Physics, 15 Chemistry, 15 Maths, from 15 different chapters each, **20 s each**) for every student each day (India time), with **one All India board**.
- **The server deals one card at a time and keeps the clock**, so the board is fair: the answer key never reaches the phone before a card is answered, a card can never be read before its turn, and the time on the board is the server's. A 2.5-second grace covers the network; the first card comes 3 seconds after the start.
- After an answer the card shows for 1.0 s when right, 2.4 s when wrong or timed out, 0.3 s when skipped.
- **One try a day.** Opening it again carries on from the card on screen (its clock kept running). Leaving early counts the rest as skipped.
- Cards used on an earlier day never come back. The result's **Misfires** tab shows the student's own wrong cards with the answer they gave, the right answer and the explanation; cards never reached stay sealed (all of India plays them today).
- Opening Rapid Fire shows today's round first (the pop-up). The card has five scenes to choose from (`/rapid/daily-styles`).

[[shots: g05_daily_popup | Opening Rapid Fire: today's All India round first (ENTER / EXIT) ; g13_trophy | Trophy: Ranks, Rewards, My matches]]

## 2.8 XP, levels, coins, streaks, diamonds

Rapid Fire is **practice only**: it never touches exam marks ("Practice, not exam marks. Coins and diamonds are earned only by playing."). Every reward is paid **once per match** (a retry or a crash never pays twice).

- **XP of a match** = 10 × right answers, + 25 when accuracy is at least 80% over at least 10 answers, + 50 for a perfect round (at least 10 cards, all right), + 60 for a win (else + 20 for a match with any answer; a Solo Sprint has no such bonus). **A match against a practice rival pays exactly as a match against people:** the server's code also holds a smaller practice-rival rate (+ 10 XP, 1 coin per right answer) that no match uses today; copy what the live app does.
- **Coins of a match** = 2 × right answers, + 50 for a win, + 30 for a perfect round.
- **A win counts only with at least 5 right answers.** A round with no answer earns nothing and never keeps a streak alive.
- **Level** = ⌊√(XP ÷ 100)⌋ + 1, so level n starts at (n − 1)² × 100 XP (level 2 at 100 XP, level 3 at 400, level 4 at 900).
- **The day streak** goes up once a day when a round is played (India time); a **freeze** keeps it over one missed day.
- **Diamonds (the Phoenix streak):** right answers in a row inside one match win a diamond at **3 (red), 5 (blue), 10 (emerald), 15 (gold) and 20 (kohinoor)**. A wrong, timed-out or skipped card restarts the count. The Diamond Vault keeps them; the Store spends them.
- **Diamond Rush chests**, by diamonds won today: **1 Bronze (25 coins), 3 Silver (50), 6 Gold (80 + a freeze), 10 Royal (120 + a blue diamond), 15 Phoenix (200 + a gold diamond)**.
- **Quests and badges:** the tables `quests` and `badges` (Appendix D.5).
- **Friends League:** you and your friends ranked by the week's XP (Monday to Sunday, India time); last week's top 3 collect **150, 100 and 50 coins**.

[[shots: g16_vault | The Diamond Vault]]

## 2.9 The Store

Avatars, entry effects, frames, arenas and power-ups, bought **with coins earned in play** (no payments). Some items cost diamonds (the gem store). The free entry effect is `entry_spark`. Every item with its price is in the tables `store`, `gem_store` and `avatars` (Appendix D.5); the pictures are in `assets/app/arena`, `assets/app/avatars` and `assets/app/squad` (Appendix E).

[[shots: g14_store | The Store]]

## 2.10 The small phone

[[shots: g02_lobby_340 | The lobby at 340 × 720 ; g07_sprint_card_340 | A sprint card at 340 × 720 ; g09_sprint_result_340 | A sprint's result at 340 × 720 ; g13_trophy_340 | Trophy at 340 × 720 ; g14_store_340 | The Store at 340 × 720]]
