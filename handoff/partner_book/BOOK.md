# JEELIVE.AI — Rank, Rapid Fire and Stories: the build guide for the new app

For the new app's team and JEELIVE's owner. Written by JEELIVE's app side on 10 Dec 2026. Version 1.

How to rebuild JEELIVE's Rank and Rapid Fire in the new app, exactly: every screen, every rule and number, every text word for word, every table, picture, sound and font. Then the live data feed that keeps the new app up to date, shared students (one phone and PIN in both apps), the NEET Rank brief, the look, the finish list, and Stories: JEELIVE's mechanism with the new app's own fixed formulae and concepts. A large part of it is copied out of JEELIVE's code and live data by programs, not retyped.

# Part 0 — Read this first

### Owner ke liye (short)

- Yeh **naye app ki team ke liye poori kitaab** hai: naya app jisme **Rank**, **Rapid Fire** aur **Stories** honge, JEELIVE jaise hi screen, wahi shabd, wahi number. Sirf naam, logo aur brand alag.
- **Stories** ka mechanism bilkul JEELIVE jaisa (ring, full screen, tap, hold, swipe), par content naya aur fixed: Class 11 aur 12 ke top 200 formulae aur top 200 concepts. Roz nahi badalta (Part 9).
- Kitaab ke saath **data package** hai (saare sawaal, Rank ki files, pictures, sounds, fonts) aur ek **live feed**, jisse naye app ka data JEELIVE ke saath apne aap update hota rahega.
- **Students ka sharing** (ek hi phone + PIN dono apps mein) bana hua hai par **dono taraf se band** hai, jab tak dono teams shared tests pass nahi kar letin. Feed bhi band hai. Dono aap "Partner app" page (`/api/owner/partner`) se on karenge.
- Kisi student ka data kabhi bulk mein nahi jaata. Student sirf apne pehle sign-in par doosre app mein aata hai. PIN kabhi save, log ya dikhaya nahi jaata.
- Database se kuch delete nahi hota: koi card hata to woh "retired" ban kar rehta hai.
- **GitHub poora mat dena.** Usme aur uski history mein JEELIVE ke tests aur notes hain, jinme asli jeelive.ai accounts ke phone + PIN hain (aapka apna QA account bhi). Naye team ko **code pack** do: usme sirf teen features ka saaf code hai, har file ke saath TAKE / CHANGE, aur woh check kiya hua hai ki koi key, PIN ya phone number na ho.
- Aapka kaam: (1) mission, kitaab, code pack aur package ke 7 din wale link naye team ko dena (Part 8.5), (2) unka staging address aur keys "Partner app" page par daalna, (3) shared tests pass hone ke baad switches on karna, (4) Publish karna.

### Who this book is for

The team that builds **the new app**: an app with JEELIVE's **Rank**, **Rapid Fire** and **Stories**, with the same screens, words, numbers, pictures, sounds and motion, and its own name, logo and brand. Stories keep JEELIVE's mechanism exactly, with the new app's own fixed content (Part 9). Also JEELIVE's owner, who switches the shared parts on.

It was written on 10 Dec 2026 by JEELIVE's app side. A large part of it is **copied out of JEELIVE's code and live data by programs**, not retyped. That covers every text on screen, every rule's own note, every fixed number, every table and every file. If this book and JEELIVE's app ever disagree, the app is right and the book has a mistake: tell JEELIVE.

## 0.1 What you get

| What | Where | What is in it |
| --- | --- | --- |
| The mission | `JEELIVE_Partner_App_Mission.pdf`, and `MISSION.md` | The work in short: what to build, what "done" means, where everything is, what to take from JEELIVE's code. Read it first |
| This book | `JEELIVE_Rank_RapidFire_Stories_Build_Guide.pdf`, and the same text in one plain file `BOOK.md` | How every screen works, every rule and number, the contracts, the NEET brief, the finish list. Appendices A–E: everything on screen and in the data, copied from the code |
| Pictures | `shots/` in the book's ZIP | JEELIVE's screens at 390 × 844 (a normal phone) and 340 × 720 (a small phone), taken from JEELIVE's web preview with a guest and a TEST account |
| Examples | `examples/` in the book's ZIP | JSON of real cards, a day of All India Rapid, every Rapid Fire table, the Rank files' index, the feed's and the sharing door's requests and answers, the Stories content file with 13 checked items |
| Data package | `JEELIVE_Partner_Package.zip` | Every dataset as JSON and CSV, every Rank file, every picture, sound and font, with `manifest.json` and `SHA256SUMS` (Part 5.9). Built from the live data when the owner asks |
| Code pack | `JEELIVE_Partner_Code.zip` | JEELIVE's own code for the three features, and nothing else: every file marked TAKE or CHANGE (`FILES.md`), and the seams to write yourself (`SEAMS.md`: sign-in, API client, analytics, the owner's sign-in) |
| Live data feed | `/api/partner/v1/feed/…` on JEELIVE's server | The same data, kept up to date: versions, changes, signed messages (Part 5) |
| Shared students | `/api/partner/v1/students/verify`, and the same door on the new app's server | One phone and PIN in both apps, at a student's first sign-in (Part 6) |

The book and the package reach the new team by a **link that works for 7 days**, made by the owner on the "Partner app" page (Part 8.5). Nothing here is a password, a key or a student's data.

**JEELIVE's code comes as the code pack**: only the three features' code, at JEELIVE's paths. Take a file as it is where its `FILES.md` says TAKE; change it where it says CHANGE; write the seams of `SEAMS.md` yourself. The book stays the measure: whatever the new app is built from, it must match the book. Paths, file names and route names of JEELIVE are given so that anything can be checked; the new app may name its own files freely. If you also have JEELIVE's GitHub, take from it only the files in the code pack's `FILES.md` (the mission says why).

## 0.2 The rules for the new app

1. **The same words.** Every text a student reads is in Appendix A, word for word, Hinglish as it is (2406 texts on 135 screen files). Only the 41 texts that name JEELIVE change to the new app's name (listed at the start of Appendix A).
2. **The same numbers.** Card counts, timers, rewards, levels, limits and seats are those of Part 2 and Appendix B. Tables (store, avatars, quests, badges, cups…) come from the feed, never retyped.
3. **The same look.** Colours, fonts, pictures, sounds and motion of Part 7. When a phone asks for reduced motion, the motion rests as in JEELIVE.
4. **Both phone sizes.** Every screen fits at 390 × 844 and at 340 × 720, with nothing cut and nothing overlapping. The pictures show both.
5. **Its own world.** The new app keeps its own Rapid Fire progress, coins, diamonds, friends, gangs and boards. They are never mixed with JEELIVE's. A shared world is Phase 3, only if the owner decides.
6. **Students only one at a time.** A student comes from one app to the other only through Part 6, only at their own first sign-in. There is never a list of students, never an export. The PIN is never stored in plain form, never logged and never shown. It goes only from the student's phone to the app they are signing in to, and from that app's server to the server of the app that holds the account, for one check.
7. **Keys only on servers.** The feed key, the message secret and the sharing keys live on the new app's server. Never in the app, a browser or a log.
8. **Nothing is deleted.** A card, a table row or a file that goes away is **retired**. It stays, marked, because old results point to it (Part 5.4).
9. **NEET Rank is built only from official data** (Part 4). JEELIVE has no NEET Rank tool to copy.
10. **Rapid Fire never asks anyone to sign in to play** (guests, Part 2.1).
11. **Stories are fixed.** The same slides in the same order for every student, every day. Only the teachers' corrections and additions change them (Part 9).

## 0.3 How the book is laid out

- **Part 1:** the new app at a glance, every route and screen.
- **Part 2:** Rapid Fire: every mode and every rule with its numbers.
- **Part 3:** Rank: every tool, every exam and where its data comes from.
- **Part 4:** NEET Rank: what to build, and where every field must come from.
- **Part 5:** the live data feed and the data package.
- **Part 6:** shared students: the two doors, the limits, the tests both sides pass.
- **Part 7:** the look: colours, fonts, pictures, sounds, motion.
- **Part 8:** the finish list, Phase 2, the messages for the new team and the website team, and the privacy paragraph.
- **Part 9:** Stories: JEELIVE's mechanism number by number, the new content, its file, reading and resuming, and the owner's page.
- **Appendix A:** every screen file's notes and texts, word for word. **B:** every server module's notes, fixed values and messages. **C:** every route of JEELIVE's server for the three features. **D:** the datasets in full. **E:** every picture, sound and font.

## 0.4 The three phases

| Phase | Who | What | State on 10 Dec 2026 |
| --- | --- | --- | --- |
| 1 | JEELIVE's app side | This book, the package, the live feed, JEELIVE's half of shared students, the privacy paragraph | **Done.** The feed and both sharing directions are **off** until switched on |
| 2 | The new team, then the owner | Build the new app; run against JEELIVE's preview; pass the shared tests (Part 6.7); the owner switches the feed and sharing on; the owner publishes JEELIVE so its production server has them | Waits for the new team |
| 3 | Only if the owner decides | One shared Rapid Fire world; the jeelive.ai website's own sign-in joining the sharing; a NEET Rank tool in JEELIVE too | Not started |

# Part 1 — The new app at a glance

## 1.1 Three features, each its own world

JEELIVE's app has many tabs. **The new app has the three that this book covers:**

- **Rapid Fire**, "the Crimson Arena": a game world with its own bottom bar (Home, Trophy, Arena, Gang, Store). JEELIVE hides the app's own tab bar while it is open. Short timed cards (20 seconds each), alone, against practice rivals, against friends and gangs, in knockout cups, and in one All India round a day.
- **Rank**: one black screen of tool tiles (Rank World, Cut off, Target marks, College World, College compare, Dream college) for JEE Main, JEE Advanced, WBJEE, BITSAT and COMEDK, from official 2026 data.
- **Stories**: a row of round rings at the top of the new app's first screen, under its greeting, as on JEELIVE's Home. Each opens a full-screen story of Class 11 or Class 12 formulae or concepts (Part 9).

How the new app opens, its sign-in screen and its own home are the new team's to design, in the same style (Part 7). JEELIVE's sign-in screen is shown in picture 1 because it holds the guest's way into Rapid Fire ("entry-quiz"), which the new app keeps.

- Picture `shots/g01_entry.jpg`: JEELIVE's sign-in screen: phone, PIN, and the guest's way straight into Rapid Fire without signing in
- Picture `shots/g02_lobby.jpg`: The arena (Rapid Fire's lobby) for a guest: top strip, the PCM stage, Quick Play, three mode tiles, All India Rapid, the arena bar

## 1.2 Every Rapid Fire screen

JEELIVE's routes (file-based, expo-router). The new app may name them its own way; it needs every screen.

| JEELIVE's route | File | What it is |
| --- | --- | --- |
| `/rapid` | `app/(tabs)/rapid.tsx` | The Crimson Arena with its bar: the tabs **Arena** (the lobby, `src/rapid/LobbyTab.tsx`), **Trophy** (Ranks, Rewards, My matches, `TrophyTab.tsx`), **Gang** (gangs and friends, `GangTab.tsx`), **Store** (avatars, entry effects, frames, arenas, power-ups, `StoreTab.tsx`). **Home** leaves the arena (JEELIVE: to the app's home; a guest sees **Sign in** there) |
| `/rapid/session` | `app/rapid/session.tsx` | Solo Sprint, Weak Topic Sprint and the missed-cards round: the cards one by one, the result |
| `/rapid/duel` | `app/rapid/duel.tsx` | Every live match: Quick Match, Practice Rival, a friend's challenge, a room's or a cup's round. Entry show, live race, result |
| `/rapid/challenge` | `app/rapid/challenge.tsx` | Play Friends: a WhatsApp link, one gang, or up to 4 friends |
| `/rapid/room/[cid]` | `app/rapid/room/[cid].tsx` | A Match Room waiting for its players (Part 2.5) |
| `/rapid/watch/[did]` | `app/rapid/watch/[did].tsx` | Watching a friend's or a cup's match: scores, streaks, progress, never the cards |
| `/rapid/cup` | `app/rapid/cup/index.tsx` | Knockout Cup: open a cup (4, 8 or 16 players), join by code, your cups |
| `/rapid/cup/[cid]` | `app/rapid/cup/[cid].tsx` | One cup: the bracket, the rounds, the crown |
| `/rapid/cup/night` | `app/rapid/cup/night.tsx` | Cup Night: one cup night every day for everybody |
| `/rapid/daily` | `app/rapid/daily.tsx` | All India Rapid: the server deals one card at a time and keeps the clock |
| `/rapid/daily-styles` | `app/rapid/daily-styles.tsx` | The five scenes of the All India Rapid card, to pick one |
| `/rapid/gang/new` | `app/rapid/gang/new.tsx` | Start a gang (name, emblem, friends), or edit one you lead |
| `/rapid/gang/[gid]` | `app/rapid/gang/[gid].tsx` | One gang: members, online, Gang War, challenge the gang |
| `/rapid/player/[pid]` | `app/rapid/player/[pid].tsx` | A player's profile (yours or another's): level, title, crown, head-to-head |
| `/rapid/squads` | `app/rapid/squads.tsx` | Cheer Squads: the dancers who cheer for a champion |
| `/rapid/vault` | `app/rapid/vault.tsx` | Diamond Vault: every diamond won with a Phoenix streak |

Sheets over the lobby (no route of their own): the chapter picker ("Battleground", `ScopeSheet.tsx`), Revision cards / Weak cards (`WeakSheet.tsx`), the All India pop-up on opening (`DailyPopup.tsx`: ENTER goes to the cards, EXIT stays on the lobby), settings (the gear: card sounds and game sounds, `SoundSettings.tsx`), a guest's door to what needs an account (`GuestDoor.tsx`).

- Picture `shots/g03_lobby_middle.jpg`: The lobby, lower: the All India Rapid card and the Knockout Cup tile
- Picture `shots/g04_lobby_bottom.jpg`: The lobby, bottom: gang and friends strip, the Diamond Vault strip, "Practice, not exam marks."

## 1.3 Every Rank screen

One route, `/rank` (`app/(tabs)/rank.tsx`), "one text-only screen on pure black". JEELIVE opens a tool directly with `/rank?tool=<key>&exam=<exam>` (from a story or a link). The tiles (`src/rank/ToolGrid.tsx`), two by three:

| Tile (as written) | Under it | `tool` key | What it does | Exams |
| --- | --- | --- | --- | --- |
| RANK WORLD | marks se rank | `rank` | Marks (or percentile) → expected rank and percentile | JEE Main (all three paper types side by side), COMEDK, JEE Advanced, WBJEE |
| CUT OFF | college / branch | `cutoff` | One college → all its branches; or one branch → its 100 most wanted college-branches; every round's 2026 cut-off | JEE Main, BITSAT, COMEDK, JEE Advanced, WBJEE |
| TARGET MARKS | college ke liye | `target` | A college → how many marks each branch's 2026 closing rank needed | JEE Main (per paper type and round), COMEDK (range of the 3 analyses), BITSAT, JEE Advanced |
| COLLEGE WORLD | colleges + cutoffs | `college` | Details + score → college-branches in reach, Safe / Likely / Borderline, and "bas thoda sa door" | JEE Main, BITSAT, COMEDK, JEE Advanced, WBJEE |
| COLLEGE COMPARE | side by side | `compare` | 2–3 colleges side by side, and "Meri shortlist" | JEE Main, COMEDK, BITS |
| DREAM COLLEGE | kitne marks door | `dream` | Up to 5 dream colleges per exam, and how far the student's mock scores are | the student's exam |

Inside them: the percentile chart (99.9 to 80, `PercentileChart.tsx`), the round ladder (`Rounds.tsx`), the college sheet (`CollegeSheet.tsx`), the seat list with 25 a page (`SeatList.tsx`), the shortlist (`ShortlistSheet.tsx`), the PDF and WhatsApp buttons (`PdfButton.tsx`), the Rank Card picture to share (`share.ts`). Part 3 has the rules.

Above the tiles, "Add details" keeps the student's marks, percentile, rank and category on the phone so that every tool starts filled in. In the pictures the bar at the bottom (HOME, RANK, QUIZ, MY TESTS, MISSION) is **JEELIVE's own app bar**; the new app has its own bar with its three features.

## 1.4 Rapid Fire in a browser

JEELIVE also serves Rapid Fire alone as a web build of the same code, at `/api/arena` on its server (`backend/arena_web.py`, `src/arenaMode.ts`, `src/arenaGate.tsx`). A friend who opens a match link without the app plays there. The new app may do the same with its own web build. The rules are the same; `GetTheApp.tsx` holds the browser's "get the app" texts.

# Part 2 — Rapid Fire: every mode and every rule

Every number in this part is read from JEELIVE's code when the book is built (the build stops if one differs). The code's own notes for each rule are in Appendix B, and every table in full is in Appendix D.5.

## 2.1 Who plays: students and guests

- **Rapid Fire never asks anyone to sign in.** A person with no account is a **guest**, shown everywhere as **"Guest N"**. N comes from one counter that only goes up, so a number is never given twice.
- The device keeps a random secret (never in a link, never in a log); only its SHA-256 is kept on the server. The same secret brings back the same guest and number, also after a sign-out. Signing in or up is a fresh start: the guest's games stay with the Guest number.
- A guest gets the same short grant as a student (**15 minutes**, renewed as they play). At most **60 new guests an hour** from one network; the 61st reads: "Abhi is network se bahut naye guests aaye hain. Thodi der baad phir try karo, ya sign in karke khelo."
- A guest plays everything **except what needs an account**: friends, gangs and a name of their own. Those show the guest door ("Sign in karke", `GuestDoor.tsx`).
- A student's Rapid Fire identity is verified from their sign-in. Phone numbers are never kept in clear text: only an HMAC (for an exact-number search) and the last 4 digits (for masked names).

- Picture `shots/g15_gang_guest.jpg`: The Gang tab for a guest: what signing in brings
- Picture `shots/t01_gang_signed_in.jpg`: The Gang tab signed in (TEST account): the Friend Code box, gangs and friends

## 2.2 What a round is played on

- Subjects, in this order: **Physics, Chemistry, Mathematics, English, Logical Reasoning** (short names: Maths, Reasoning). "PCM Mixed" is the three whole subjects.
- The picker ("Battleground") opens on the PCM tab with **nothing ticked**. A student may tick **any number of chapters** (up to 150 picks); Select all and Clear are there.
- A round has **30, 50 or 100 cards**, **20 seconds a card**. When the chosen chapters are too small for 50 or 100 cards, the largest count that fits is dealt.

- Picture `shots/g06_chapter_picker.jpg`: The chapter picker: subject tabs, Select all, chapters (nothing ticked)
- Picture `shots/g20_revision_cards.jpg`: Revision cards: the sheet of weak cards and Weak Topic Sprint

## 2.3 Solo Sprint and Weak Topic Sprint

- A sprint is dealt as **fresh cards**, a **weak chapter**, the **weak subtopics** the student keeps missing (Weak Topic Sprint), or the **missed cards again**.
- A card shows its prompt, its options (and a diagram when it has one: Part 5.2, the card's `diagram`), the 20-second clock; after an answer the right option, the explanation and the formula show, then **Next**.
- The finish pays **once**: a sprint already closed answers as it did then (a retry never pays twice).
- **Without internet**, a phone deals a Solo Sprint from its own copy of the cards (`rf_bank`) and sends it when the line is back; the same request id is the same sprint.

- Picture `shots/g07_sprint_card.jpg`: A Solo Sprint card: the prompt, four options, the 20-second clock
- Picture `shots/g08_sprint_answered.jpg`: After an answer: the right option and the explanation
- Picture `shots/g09_sprint_result.jpg`: The sprint's result

## 2.4 Matches: Quick Match, Practice Rival, friends

- A match is **30 cards**, the same for every player, live: each player sees the others' scores rise (WebSocket push, with polling as a fallback).
- **Quick Match** pairs a student with a host seen in the **last 6 seconds**. When no student comes, a **practice rival** (a bot with a name from the bot names table) takes the seat; it paces itself and never lowers its score.
- **Practice Rival** ("PHY CHEM MATHS · Revision" tile) is always against a rival.
- A waiting room waits **120 seconds**. A match has **up to 5 players**, and **up to 100 people** may watch it.
- **The entry show:** 0.5 s build-up, 3.5 s per player, 1.3 s VS slam, 0.7 s FIGHT (2 players = 9.5 s, 5 players = 20 s), each player with their entry effect and its sound.
- **Live order:** players who left go last, then the higher score, then the less answer time.
- **Watchers see scores, streaks and progress, never the cards**, so nobody can help a player from outside. Friends, gang mates and everybody in the same cup may watch.

- Picture `shots/g10_match_entry.jpg`: A Practice Rival match: the entry show
- Picture `shots/g11_match_live.jpg`: The live race
- Picture `shots/g12_match_result.jpg`: The match's result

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

- Picture `shots/g17_cups.jpg`: The Knockout Cup screen
- Picture `shots/g18_cup_night.jpg`: Cup Night
- Picture `shots/g19_squads.jpg`: Cheer Squads

## 2.7 All India Rapid (once a day)

- **The same 45 PCM cards** (15 Physics, 15 Chemistry, 15 Maths, from 15 different chapters each, **20 s each**) for every student each day (India time), with **one All India board**.
- **The server deals one card at a time and keeps the clock**, so the board is fair: the answer key never reaches the phone before a card is answered, a card can never be read before its turn, and the time on the board is the server's. A 2.5-second grace covers the network; the first card comes 3 seconds after the start.
- After an answer the card shows for 1.0 s when right, 2.4 s when wrong or timed out, 0.3 s when skipped.
- **One try a day.** Opening it again carries on from the card on screen (its clock kept running). Leaving early counts the rest as skipped.
- Cards used on an earlier day never come back. The result's **Misfires** tab shows the student's own wrong cards with the answer they gave, the right answer and the explanation; cards never reached stay sealed (all of India plays them today).
- Opening Rapid Fire shows today's round first (the pop-up). The card has five scenes to choose from (`/rapid/daily-styles`).

- Picture `shots/g05_daily_popup.jpg`: Opening Rapid Fire: today's All India round first (ENTER / EXIT)
- Picture `shots/g13_trophy.jpg`: Trophy: Ranks, Rewards, My matches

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

- Picture `shots/g16_vault.jpg`: The Diamond Vault

## 2.9 The Store

Avatars, entry effects, frames, arenas and power-ups, bought **with coins earned in play** (no payments). Some items cost diamonds (the gem store). The free entry effect is `entry_spark`. Every item with its price is in the tables `store`, `gem_store` and `avatars` (Appendix D.5); the pictures are in `assets/app/arena`, `assets/app/avatars` and `assets/app/squad` (Appendix E).

- Picture `shots/g14_store.jpg`: The Store

## 2.10 The small phone

- Picture `shots/g02_lobby_340.jpg`: The lobby at 340 × 720
- Picture `shots/g07_sprint_card_340.jpg`: A sprint card at 340 × 720
- Picture `shots/g09_sprint_result_340.jpg`: A sprint's result at 340 × 720
- Picture `shots/g13_trophy_340.jpg`: Trophy at 340 × 720
- Picture `shots/g14_store_340.jpg`: The Store at 340 × 720

# Part 3 — Rank: every tool, every exam

## 3.1 Where the data comes from

Every Rank answer is a lookup over files that JEELIVE built from official data (Appendix D.6 lists each file's tables and columns; the package carries them as they are and as CSV). No request ever reaches a government site while a student waits, so an answer comes back in a few milliseconds.

| Exam | File | Built from |
| --- | --- | --- |
| JEE Main | `rank_data/jee_main_2026.json.gz`, `jee_main_2025_close.json.gz`, `jee_main_2026_seat_matrix.json` | NTA's JEE Main 2026 marks / percentile / rank data; JoSAA 2026 (and CSAB, JAC) opening and closing ranks of every round; the JoSAA 2026 seat matrix; 2025's final closing ranks for the trend |
| JEE Advanced | `rank_data/jee_adv_2026.json.gz` | The official JEE (Advanced) 2026 report tables (marks → rank); JoSAA 2026 IIT and IISc seats, every round |
| WBJEE | `rank_data/wbjee_2026.json.gz` | WBJEEB 2026 counselling, every round. WBJEE publishes no marks → rank table, so three public analyses are kept side by side, each named |
| BITSAT | `rank_data/bitsat_cutoffs.json` | The official 2022–2026 final cut-offs of BITS Pilani, Goa and Hyderabad. BITSAT has no category quota, so one cut-off per program decides |
| COMEDK | `rank_data/comedk_2026.json` | The official COMEDK UGET Round 1–4 cut-off PDFs, the 2025 final, the 2026 seat and fee matrix. General Merit (All India) seats only; three analyses for marks → rank |

## 3.2 The chance of a seat: Safe, Likely, Borderline

- **JEE Main, JEE Advanced, WBJEE, COMEDK:** the student's score gives a rank range (best, middle, worst). For a seat with closing rank C: **Safe** when C is at least the worst rank and at least 1.15 × the middle rank; **Likely** when C is at least the worst rank; **Borderline** when C is at least the best rank; otherwise the seat is out of reach (it may show as "bas thoda sa door", a near miss).
- **BITSAT:** score − cut-off ≥ 10: **Safe**; ≥ 0: **Likely**; ≥ −5: **Borderline**; below that, out of reach.
- Per program the list shows the **easiest seat path** the student can get (quota, category, PwD, female-only), or the nearest miss.

## 3.3 The tools

- **Rank World:** marks in (JEE Main: category, PwD, paper type), the expected rank and percentile out; JEE shows all three paper types side by side; COMEDK and WBJEE show what each analysis says. Under the card: "Is score se colleges dekho" (the same score goes into College World) and WhatsApp.
- **College World:** details and a score in, then every college-branch in reach as its own card with "Cutoff dekho ›", 25 a page, a filter panel (college type, branch, PDF), and the near misses as cards too. A tap opens the **college sheet**: that branch's closing rank in every round (R1 to the last CSAB / JAC round) as a ladder, then top branches × every round, seat-path switches and the official link.
- **Cut off:** one college → all its branches, or one branch → its 100 most wanted college-branches, every round's 2026 cut-off. A score is optional: with it only reachable rows stay, tagged Safe, Likely or Borderline.
- **Target marks:** a college → branch by branch, the marks 2026's closing rank needed (JEE Main per paper type and round, COMEDK as the range of the three analyses, BITSAT straight from the cut-off).
- **College compare:** search any college (JEE Main, COMEDK, a BITS campus), add 2–3, read them side by side (marks for the easiest branch, Computer Science and the toughest branch, branches, seats, fee). "Meri shortlist": everything added, with remove, PDF and a WhatsApp Shortlist card.
- **Dream college:** up to 5 dream colleges per exam and the student's recent full-mock scores. **In the new app this list is the new app's own** (JEELIVE keeps it with a JEELIVE account and merges edits from several phones without losing one).
- **Percentile chart:** 99.9 to 80 percentile, one line open at a time with its 20 most wanted seats.
- **PDFs:** every Rank list as a white A4 PDF, drawn on the server from the same functions that answer the screen, so the paper and the screen always agree; the two fonts are subset into each file (a 50-row list is about 40–70 KB). "WhatsApp" sends the file straight to a friend; "PDF" saves or prints it.
- **Sharing:** the Rank Card picture (drawn off screen in the black metal style) with a short caption.

- Picture `shots/k01_rank_world_form.jpg`: Rank World: the marks card (JEE Main)
- Picture `shots/k02_rank_world_result.jpg`: Rank World's answer for 187 marks
- Picture `shots/k03_rank_world_more.jpg`: Under the answer
- Picture `shots/k05_college_world.jpg`: College World
- Picture `shots/k04_cut_off.jpg`: Cut off
- Picture `shots/k06_target_marks.jpg`: Target marks
- Picture `shots/k07_compare.jpg`: College compare
- Picture `shots/k08_dream_college.jpg`: Dream college

- Picture `shots/k01_rank_world_form_340.jpg`: Rank World at 340 × 720
- Picture `shots/k02_rank_world_result_340.jpg`: Its answer at 340 × 720
- Picture `shots/k05_college_world_340.jpg`: College World at 340 × 720

## 3.4 Rank on JEELIVE's server

Appendix C lists every Rank route of JEELIVE's server (`/api/rank/…`) and Appendix B every Rank module's notes and fixed values. The new app builds its own server over the same files. When the files change (a new round's cut-offs), the feed's `rank_tables` dataset changes version, and the new app applies it (Part 5).

# Part 4 — NEET Rank: the brief

**JEELIVE has no NEET Rank tool.** JEELIVE's app is JEE only today. Its NEET Rapid Fire cards are kept as a preserved archive (7,585 cards: Physics, Chemistry and Biology, in the feed and the package, marked `"exam": "NEET"`), but its server answers "This exam is archived in this app" to NEET play. So the new app builds NEET Rank itself, **from official data only**, with the same screens as JEE's tools. This part says what to build and where each field must come from. It gives **no NEET numbers**, because JEELIVE has none to give, and nothing may be invented.

## 4.1 The rule for every number

1. Every number on a NEET Rank screen has **one named source**: the body that published it, the document's title, the year and the round, and the date it was read. The data file keeps them (`source` on every table, as JEELIVE's Rank files do).
2. **Official sources only for seats, cut-offs, fees and the exam's pattern**: NTA for the exam and its result; the Medical Counselling Committee (MCC) for All India Quota and the deemed, central and other institutes it counsels; each state's own counselling authority for that state's quota.
3. Where no official table exists (as with WBJEE's marks → rank), public analyses may be shown **side by side, each named**, never blended into one number and never called official.
4. A year whose official data is not out yet is not shown as that year. Last year's data is labelled as last year's.
5. The NEET pattern (number of questions, marks, marking) is checked on NTA's information bulletin **of the year built**, not copied from an older year.

## 4.2 The tools, mapped to NEET

| JEE tool | NEET tool | Fields and the source each needs |
| --- | --- | --- |
| Rank World (marks → rank, percentile) | NEET marks → All India Rank and percentile; category rank where published | Marks, AIR, percentile, category: **NTA's NEET (UG) result for the year**. If NTA does not publish a full marks → rank table, the tool shows named analyses side by side (4.1.3) |
| Percentile chart | Percentile → AIR, with the seats in reach | Qualifying percentiles and cut-off marks by category: **NTA's result notice** |
| College World (score → seats in reach) | AIR / state rank → MBBS and BDS seats in reach, Safe / Likely / Borderline by the same rule as JEE (Part 3.2) | Per seat: institute, course, quota, category, PwD, round, opening and closing rank. **MCC's round-wise allotment results** (All India Quota, deemed, central and other MCC quotas); **each state authority's results** for its own quota (one source per state) |
| Cut off (college or course, every round) | The same, every round including the later rounds each counselling body holds | Same as above, every round of the year |
| Target marks | The marks the closing rank needed, per round | Closing rank (as above) and the marks → rank mapping (Rank World's source) |
| College compare | 2–3 institutes side by side: course, seats, fee, closing rank | Seats: **the seat matrix the counselling body publishes for the round**. Fee: **the fee the counselling body or the institute publishes for the year** |
| Dream college | Up to 5 dream institutes and how far the student's mock scores are | The student's own list, in the new app only |
| PDFs and the Rank Card | The same, for NEET lists | The same data as the screen |

## 4.3 The data file the new app keeps

One file per year, like JEELIVE's `jee_main_2026.json.gz`. Suggested tables (names are the new team's to choose):

- `sources`: one row per document: `id`, `publisher` (NTA, MCC, a state authority), `title`, `year`, `round`, `url`, `read_on`.
- `marks_rank`: `marks`, `air_low`, `air_high`, `percentile`, `category`, `source_id` (or one set per analysis, each with its own `source_id`).
- `institutes`: `id`, `name`, `state`, `type` (government, deemed, central, private…), `source_id`.
- `seats`: `institute_id`, `course`, `quota`, `category`, `pwd`, `round`, `seats`, `opening_rank`, `closing_rank`, `rank_kind` (AIR or state rank), `source_id`.
- `fees`: `institute_id`, `course`, `year`, `fee`, `per` (year or course), `source_id`.

A field with no source is left empty and the screen says so. It is never guessed.

## 4.4 Done when

- Every number on every NEET Rank screen traces to a row of `sources`.
- Two people check one table each against its official document, row by row, and sign it off.
- The same screens and words as the JEE tools, at 390 × 844 and 340 × 720, with "NEET" where JEE's say "JEE Main".
- The year and round of the data show on every list, as JEELIVE's do.
- JEELIVE's owner sees the tool on the new app's staging before it reaches students.

# Part 5 — The live data feed and the data package

The new app's server reads JEELIVE's Rapid Fire and Rank data from JEELIVE's server, **server to server and read only**, with the new app's own **feed key**. Contract: `jeelive.partner.feed.v1`. Every JSON answer of a door that worked carries `contract_version` and `generated_at_utc`; an error answer is `{"detail": "…"}` with its status, and the file door sends the bytes themselves (with `X-Content-SHA256` and `X-Item-Version`). Every answer has `Cache-Control: no-store`.

## 5.1 The doors

| Door | What it gives |
| --- | --- |
| `GET /api/partner/v1/feed/versions` | Every dataset's version, item count, retired count, set hash and the time it changed |
| `GET /api/partner/v1/feed/{dataset}/changes?since=N[&version=V][&after=…][&limit=…]` | What was added, changed or retired after version N, in pages (default 500, at most 1000) |
| `GET /api/partner/v1/feed/{dataset}/file?id=…` | The bytes of a file item (a Rank file, a picture, a sound, a font) or of a large JSON item |
| `GET /api/partner/v1/feed/log?limit=…` | The change log people can read: dataset, version, time, added / changed / retired |
| `POST /api/partner/v1/feed/applied` `{"dataset", "version"}` | "We applied version N." The owner's page shows it. A lower number than before is taken as said (the new app restored an older copy) |
| `POST /api/partner/v1/feed/failed` `{"dataset", "version", "message"}` | "We could not apply version N" (up to 500 characters, no student data). The owner's page shows it |

Every door needs `Authorization: Bearer <feed key>`. Without the right key: **401**. While the owner has the feed switched off: **503** on every door, no scan runs by itself and **no message is sent**; only the owner's "Send now" and a package build bring the snapshot up to date meanwhile. An unknown dataset: **404**. `POST /applied` with a version JEELIVE has not made yet: **409**. A body that does not fit (an unknown field, a message over 500 characters): **422**.

## 5.2 The six datasets

| Dataset | What it holds | Live items | Retired | MB |
| --- | --- | --- | --- | --- |
| `rf_cards` | Rapid Fire question cards (JEE and NEET): subject, chapter, prompt, options, answer, explanation, diagram | 23,743 | 498 | 15.5 |
| `rf_chapters` | Rapid Fire chapter lists per exam | 2 | 0 | 0.0 |
| `rf_daily` | All India Rapid daily sets (the cards of each exam and day) | 16 | 0 | 0.0 |
| `rf_rules` | Rapid Fire tables: store, gem store, avatars, quests, badges, diamond milestones, rush tiers, cups, leagues, duels, rooms, gangs, squads, bot names | 17 | 0 | 0.0 |
| `rank_tables` | Rank data files: JEE Main marks/percentile/rank, colleges, programs, seats and closing ranks; BITSAT; COMEDK; WBJEE; JEE Advanced | 9 | 0 | 1.7 |
| `assets` | Every icon, avatar, frame, gem, crown, badge, picture, sound and font of Rank and Rapid Fire | 173 | 0 | 5.1 |

- An item has an `id`, a `state` (`live` or `retired`), a `kind` (`json` or `file`), a `hash` (SHA-256 of its bytes; for JSON, of its canonical form: keys sorted, no spaces, UTF-8), a `size` and the `version` it last changed in.
- A JSON item up to 256 KB comes inline as `data`; a bigger one, and every file, comes as a `file` link to the file door.
- **A card** (`rf_cards`): `id`, `exam`, `subject`, `chapter`, `topic`, `prompt`, `options` (a list), `answer` (the 0-based position in `options`), `explain`, `formula`, `diagram` (numbers the app draws from, or nothing), and the other fields of Appendix D.2. Its id is stable for ever.
- **A day** (`rf_daily`): id `<exam>:<YYYY-MM-DD>`; the cards of that day in order (`card_ids`).
- **A table** (`rf_rules`): one item per table, id = the table's name (`store`, `gem_store`, `avatars`, `quests`, `badges`, `diamond_milestones`, `rush_tiers`, `cups`, `leagues`, `duels`, `daily`, `rooms`, `gangs`, `squads`, `social`, `bot_names`, `free_entry`).
- **A file** (`rank_tables`, `assets`): id = its path (`rank_data/…`, `app/…` = JEELIVE's `frontend/assets/…`, `rf_art/…`).

## 5.3 How a change reaches the new app

1. While the feed is on, JEELIVE's server compares every dataset with its last snapshot **every 4 minutes** (one server copy at a time, and one scan of a dataset at a time: the loop, "Send now" and a package build never write the same dataset together). So **an edit by the owner, a new question, a new cut-off or a new picture is seen within about 5 minutes.**
2. Any difference raises that dataset's **version by one** and keeps each changed item as it is now, so a version is one consistent snapshot. A log line is written.
3. A signed **"data changed" message** goes to the new app's address (5.6), repeated until their server answers 2xx, **for up to 24 hours**.
4. **The new app also asks `/versions` every 15 minutes**, so a lost message costs at most 15 minutes.

## 5.4 Nothing is ever deleted

An item that went away at the source, or a card marked retired, **stays in the feed with `state: "retired"`** in a new version. The new app keeps it too, marked: a retired card is never dealt again, but an old result that points to it still shows it.

## 5.5 Applying a version: all of it or nothing

The new app's server applies a version like this, for each dataset whose `/versions` number is higher than the one it applied:

1. Read `/changes?since=<applied>&version=<the new version>` page after page (follow `next_after` with `&after=`). If JEELIVE answers **409** ("Version V has moved on…"), a newer version was written meanwhile: start again from the same `since`. If it answers **503** with `Retry-After`, a version is being written: wait that long.
2. Fetch every `file` link. Check each item's bytes against its `hash` (the file door also sends `X-Content-SHA256` and `X-Item-Version`; a 409 there means the file changed since: read `/changes` again).
3. Write everything into a **new copy** of the dataset, beside the one students use. Only when every item is in and every hash matched, switch students to the new copy in one step.
4. Then `POST /applied` with the dataset and version. If anything failed, keep the old copy, `POST /failed` with a short message, and try again later.

## 5.6 The "data changed" message

JEELIVE's server sends `POST <the new app's address>` (https only):

- Headers: `Content-Type: application/json`, `User-Agent: JEELIVE-Partner-Feed/1`, `X-JEELIVE-Delivery: <delivery id>`, `X-JEELIVE-Signature: t=<unix seconds>,v1=<hex>`.
- **The same message can arrive twice** (for example when your 200 reached JEELIVE too late and it tried again). Keep the `X-JEELIVE-Delivery` ids you have answered and answer 200 again, without applying anything twice. Applying a version you already have changes nothing anyway (5.5).
- Body: `{"contract_version", "event": "data.changed", "delivery_id", "dataset", "version", "changed_at"}`.
- **Check it:** `v1` must equal HMAC-SHA256 of `"<t>." + the body's exact bytes`, keyed with the **message secret**; refuse a `t` more than 5 minutes from your clock; treat a `delivery_id` seen before as done. The example in `examples/feed_examples.json` is signed with a made-up secret so that a check can be tested.
- **Answer 2xx at once** and apply in the background (5.5). Any other answer, or none in 10 seconds, is tried again after 1, 2, 5, 10 and 30 minutes, then every hour, until 24 hours have passed. A newer version of the same dataset replaces a message still waiting.

## 5.7 Changes to the contract

- Today's contract is `jeelive.partner.feed.v1`. Fields may be **added** to it at any time; a reader ignores fields it does not know.
- A change that would break a reader (a field renamed or removed, a meaning changed) comes as a **new contract version** beside the old one, and **both run for 30 days**, announced in the change log and to the new team before the start.

## 5.8 What the owner sees and does

The "Partner app" page (`/api/owner/partner`, JEELIVE's owner sign-in):

- For every dataset: JEELIVE's version and the version the new app applied, when each changed, the messages sent, confirmed, waiting and given up, and the last errors from either side. **A warning shows when the new app is behind by more than 1 hour**, counted from the oldest version it has not applied.
- "Send now" (a scan and the messages at once); the feed switch; the new app's message address; **"Make a new partner key"** (the feed key) and **"Make a new signing secret"** (the message secret), each shown once. The old feed key keeps working for 24 hours, so the new app's server can switch without a break; a new signing secret signs every message from that moment. None of it needs a new build of either app.

## 5.9 The data package

`JEELIVE_Partner_Package.zip`, built by the owner from the live data on the "Partner app" page and handed over by a 7-day link. The build first brings the feed's snapshot up to date, then writes it, so **the package is exactly version N of every dataset** and the new app's server continues the feed from there (`manifest.json` → `datasets.<name>.feed_version`).

| In the ZIP | What it is |
| --- | --- |
| `README.md` | What is where, and how to check the copy |
| `manifest.json` | Every dataset (feed version, items, retired, set hash) and every file (path, bytes, sha256) |
| `SHA256SUMS` | The same checksums: `sha256sum -c SHA256SUMS` must say OK on every line |
| `data/rf_cards.json`, `.csv` | Every card, JEE and NEET, retired ones too, marked |
| `data/rf_daily.json`, `.csv` | All India Rapid's days |
| `data/rf_chapters/*.json` | The chapter lists |
| `data/rf_rules/*.json` (lists also `.csv`) | Every Rapid Fire table |
| `data/rank/*` | Every Rank file as it is, and `<file>__<table>.csv` for each table inside |
| `assets/app/…`, `assets/rf_art/…` | Every picture, sound and font |

The CSV files start with a byte-order mark, so a spreadsheet reads Hindi and symbols right. **Never in the package or the feed:** any student's data (names, phones, scores, contacts), keys or passwords.

# Part 6 — Shared students: one phone and PIN in both apps

Contract: `jeelive.partner.students.v1`. **Both directions are switched off** on JEELIVE's side until both sides pass the shared tests (6.7). The owner switches each direction on separately on the "Partner app" page.

## 6.1 What the student sees

- A **JEELIVE student** installs the new app and signs in with their JEELIVE phone and PIN. The new app has no account for that phone yet, so its server asks JEELIVE (6.2). On JEELIVE's yes, the new app makes the account at once with the same phone and PIN, and JEELIVE's name, exam and class (whichever of them jeelive.ai has). **The student is in, with no sign-up form.** The new app's sign-in screen says: **"Aapka JEELIVE.AI account yahan bhi chalega"**.
- A **new app student** opens JEELIVE and signs in with their phone and PIN. jeelive.ai has no account for that phone, so JEELIVE's server asks the new app (6.3). On its yes, JEELIVE makes a normal jeelive.ai account with the same phone and PIN (its sign-up channel marked **"partner app"**) and the new app's name, and the student is in.
- **After that first sign-in the two accounts are independent:** a PIN change, a forgotten PIN or a deletion in one app does not touch the other. Rapid Fire progress, coins, friends and gangs are each app's own.
- **Nobody is ever copied in bulk.** A student reaches the other app only by signing in there themselves.

## 6.2 The new app asks JEELIVE (JEELIVE's door)

`POST https://<JEELIVE's server>/api/partner/v1/students/verify`, from the new app's **server** only:

- Headers: `Authorization: Bearer <the key of this direction>`, `X-Request-Id: <new for every request: 8–128 of A–Z a–z 0–9 ->`, `Content-Type: application/json`.
- Body: `{"phone": "<10 digits, or with 91 in front>", "pin": "<the 4 digits the student typed>", "timestamp": <unix seconds now>}`.
- **Answers:**
  - `200 {"contract_version", "valid": true, "student": {"name", "exam", "class"}}`: right phone and PIN. `class` is text ("11", "12", …) or null; `exam` as the student chose it on jeelive.ai.
  - `200 {"contract_version", "valid": false}`: no such account, or a wrong PIN (the two are never told apart), or an account that asked to be deleted.
  - `429 {"valid": false, "error": "too_many_tries", "retry_after_seconds": N}` with `Retry-After`: too many wrong PINs for this number (6.4).
  - `401`: wrong or missing key. `400`: no `X-Request-Id`, or `timestamp` more than 2 minutes from JEELIVE's clock. `409`: this `X-Request-Id` was used already. `422`: a body or header that does not fit (an unknown or missing field, a PIN over 8 characters, an `X-Request-Id` over 128). `503`: sharing switched off, or JEELIVE could not check right now (try again after `Retry-After`).
- **How JEELIVE checks:** the jeelive.ai website checks the PIN itself. JEELIVE's server signs in with a throwaway session and ends it at once. The answer is only yes or no, plus name, exam and class on a yes.

## 6.3 JEELIVE asks the new app (the new app's door)

The new app builds **the same door with the same answers**, for example `POST https://<the new app's server>/…/students/verify`, and gives its address to JEELIVE's owner.

- JEELIVE's server sends the same headers and body as 6.2 (its own key of this direction, a new `X-Request-Id`, `User-Agent: JEELIVE-Partner-Students/1`) and waits **6 seconds** at most.
- It reads only `200` with `"valid": true` as a yes, and takes `student.name` (2–20 letters, digits and spaces; another name is left out and the student sets one later). **The jeelive.ai website keeps only the name today:** it has no door for exam or class, so the student picks those in JEELIVE as every new student does (the website team may add one later; the new app still sends `exam` and `class`). Anything else is no.
- **When JEELIVE asks:** only after jeelive.ai has refused a sign-in, and only when the website says it has **no account for that number** (6.6). A JEELIVE student who mistyped their PIN is never sent to the new app: **their PIN never leaves JEELIVE.**

## 6.4 Wrong PINs count on both sides

- A verify that fails counts toward the number's limit on the side that holds the account, **and** toward JEELIVE's own sign-in limit for that number.
- **After 5 wrong tries in 15 minutes for one number, verifying it waits** (429, until the oldest of the five is 15 minutes old). The new app's own door keeps the same limit. Checks of the same number sent at the same moment are counted in the order they arrive, each still out as if wrong, so that no burst can get past 5: a check that would make it more than 5 answers 429 with `retry_after_seconds` 10, and can be sent again once the earlier ones have their answers. Send one check per number at a time.
- A right PIN starts the count again.

## 6.5 What is kept, and what never is

- **The PIN is never stored in plain form, never logged and never shown** on either side. Each app keeps only its own hashed PIN, as it does for its own students.
- JEELIVE keeps, for the limits: the number under a **keyed hash** (HMAC-SHA256 with a secret only JEELIVE's server holds) and the time of a wrong try; JEELIVE's own sign-in guard keeps its count the way it always has. A verify takes its place in the count before the website is asked, so requests sent at the same moment can never pass 5 together. For replays: each `X-Request-Id`. For the owner's page: **counts only** a day and a direction (yes, no, wrong, waits, errors, accounts made), never a number.
- The new app keeps the same, and nothing more.

## 6.6 The keys and the switches

- **Two keys, one per direction,** separate from the feed key and from every other key of JEELIVE. JEELIVE makes its own one on the owner's page (shown once, so it is copied into the new app's server then; the old one keeps working 24 hours after a new one is made). The new app makes its own and the owner pastes it onto the same page with the new app's door address.
- Every call is https, server to server. A key is never in an app, a browser, a link or a log.
- The jeelive.ai website's part (the website team, Part 8.3): a relay check "does this number have an account" (`GET app-relay/phone-status`, JEELIVE's server only), and the sign-up channel **"partner app"** for an account JEELIVE's server makes with `X-JL-Channel: partner`. Until the website has both, JEELIVE's server asks nobody: the direction stays effectively off.
- The jeelive.ai website's own sign-in page does not ask the new app yet. That joins in Phase 3, after the website team builds the same check.

## 6.7 The shared tests (both sides pass all before switching on)

Run on JEELIVE's preview and the new app's staging, with TEST accounts only (numbers the two teams agree, never a real student).

| # | Test | Must happen |
| --- | --- | --- |
| S1 | JEELIVE TEST student signs in to the new app | New account made with the same phone and PIN, JEELIVE's name, exam and class; no form |
| S2 | Same, wrong PIN | No account; "wrong PIN" as for any wrong PIN; counted on JEELIVE |
| S3 | 5 wrong PINs for one number in 15 minutes | The 6th waits (429 and Retry-After) on both sides |
| S4 | A request sent twice with the same `X-Request-Id` | The second gets 409 |
| S5 | `timestamp` 3 minutes off | 400 |
| S6 | Wrong key, no key, the old key 25 hours after a new one | 401 |
| S7 | Sharing switched off on the answering side | 503; the asking side shows its usual wrong-PIN message |
| S8 | A JEELIVE TEST student mistypes their PIN in JEELIVE | The new app is **not** asked (its log shows no call) |
| S9 | A new app TEST student signs in to JEELIVE | jeelive.ai account made, sign-up channel "partner app", the name set (exam and class picked in JEELIVE); signed in |
| S10 | S9's student changes their PIN in one app | The other app still takes the old PIN |
| S11 | S1's student deletes their account in the new app | Their JEELIVE account stays as it was |
| S12 | The other side is down or slow (over 6 s) | The sign-in answers as for an unknown number, at once after the wait; nothing is made |
| S13 | Any log, any page, any database of either side | No PIN, in any form other than each app's own hashed PIN |

# Part 7 — The look: colours, fonts, pictures, sounds, motion

## 7.1 Rapid Fire's colours: the Blood Red Arena

Rapid Fire is its own world; the academic colours of the app never recolour it. **Shining blood red is the stage, teal is only for things you press, gold is only for wins, rewards and special frames.** Copied from JEELIVE's `frontend/src/theme.ts`:

| Name | Colour |
| --- | --- |
| `arena.bgTop` | `#B0101E` |
| `arena.bg` | `#7C0913` |
| `arena.bgDeep` | `#45050C` |
| `arena.mark` | `#C2283A` |
| `arena.vignette` | `#140103` |
| `arena.glow` | `#FF3B4E` |
| `arena.panel` | `#16070A` |
| `arena.panelHi` | `#2B0C12` |
| `arena.panelEdge` | `#0A0304` |
| `arena.rim` | `#8E2231` |
| `arena.rimHi` | `#FF6B7A` |
| `arena.bar` | `#0D0406` |
| `arena.teal` | `#14B8A6` |
| `arena.tealHi` | `#3EE6D0` |
| `arena.tealDeep` | `#0B6F65` |
| `arena.tealOutline` | `#064E47` |
| `arena.gold` | `#FFD75E` |
| `arena.goldDeep` | `#C98A12` |
| `arena.goldSoft` | `rgba(255,215,94,0.16)` |
| `arena.aqua` | `#9EF3E6` |
| `arena.text` | `#FFFFFF` |
| `arena.muted` | `#EBBFC6` |
| `arena.faint` | `#C9929C` |
| `arena.badge` | `#FFE14D` |
| `arena.badgeInk` | `#3A0610` |
| `arena.online` | `#3DDC84` |
| `arena.danger` | `#FFB4B4` |
| `arena.black` | `#000000` |
| `arena.clear` | `rgba(255,255,255,0)` |
| `arena.sheen` | `rgba(255,255,255,0.5)` |
| `arena.gloss` | `rgba(255,255,255,0.26)` |
| `arena.shade` | `rgba(0,0,0,0.45)` |
| `arena.scrim` | `rgba(20,2,6,0.86)` |
| `arena.shine` | `rgba(255,255,255,0.12)` |
| `arena.panelGloss` | `rgba(255,255,255,0.08)` |
| `arena.glint` | `rgba(255,255,255,0.78)` |
| `gemColors.red` | `#FF4D5E` |
| `gemColors.blue` | `#4D7CFF` |
| `gemColors.emerald` | `#2FD27A` |
| `gemColors.gold` | `#FFD75E` |
| `gemColors.kohinoor` | `#F4F8FF` |
| `fx.fire` | `#FF7A2F` |
| `fx.ember` | `#FFC24D` |
| `fx.bolt` | `#7DF9FF` |
| `fx.white` | `#FFFFFF` |
| `fx.smoke` | `#C9CED6` |
| `fx.gold` | `#FFD75E` |
| `fx.crimson` | `#FF4D5E` |
| `fx.sky` | `#4D7CFF` |
| `fx.ice` | `#9EF3E6` |
| `fx.night` | `#0B1026` |

## 7.2 Rank's look

"One text-only screen on pure black. The tool tiles are coloured metal cards; everything below stays quiet black." The tile colours and the metal faces are in `src/rank/tones.ts`, `accent.tsx`, `MetalCard.tsx`, `JewelFace.tsx` and `Medal.tsx` (Appendix A has their notes). The PDFs are white A4 with the two fonts of `rank_data`.

## 7.3 Fonts and icons

- **Figtree** 400, 500, 600, 700, 800 and **Roboto Mono** 400, 700, the files in `assets/app/website-2026-10-26/` with their licences (`figtree-LICENSE.txt`, `icons-LICENSE.txt`). `design-tokens.json` beside them is the design system both JEELIVE's website and app use.
- **Icons:** Material Design Icons, from the open package `@react-native-vector-icons/material-design-icons` (the names in Appendix A, such as `podium`, `school-outline`), and Rapid Fire's own painted icons (`assets/app/arena/…`).

## 7.4 Pictures

173 files (1 .json, 26 .m4a, 6 .png, 7 .ttf, 2 .txt, 131 .webp). Appendix E lists every file with its bytes, checksum and the code that names it.

- `assets/app/arena/`: the arena's stage, tiles, chests, trophies, crowns, gems, icons and the bar's pictures.
- `assets/app/avatars/`: the avatars of the `avatars` table (the picture's name is the avatar's id).
- `assets/app/squad/`: the Cheer Squad dancers.
- `assets/app/images/`: JEELIVE's app pictures, such as its icon and splash. **The new app replaces these with its own brand.**
- `rf_art/`: pictures JEELIVE's server sends (the card art and the Dream cheer sound).

## 7.5 Sounds

Short `.m4a` sounds in `assets/app/sfx/`: a right and a wrong answer, the tick, combo, coin, level up, win, lose, go and VS, every entry effect's own sound (`entry_*.m4a`) and the All India card's scenes (`scene_*.m4a`). Appendix E says which code plays each.

- The gear on the arena's top strip turns **card sounds** and **game sounds** on or off, kept on the phone.
- Some sounds play once a day only (JEELIVE remembers it on the phone).

## 7.6 Motion

- Presses squash and spring back (`Jelly` in `src/rapid/juice.tsx`); wins bring confetti, twinkles and counting numbers; gems breathe; the lobby's PCM picture has a gold light that breathes about every 2.2 seconds.
- **When the phone asks for reduced motion**, or while another screen is in front, every loop rests (the light rests half bright).
- On a slow phone JEELIVE calms its celebrations by itself (levels CALM and STILL); the new app does the same.
- The entry show's timing is in Part 2.4.

## 7.7 The brand

The new app's name, logo, icon and splash replace JEELIVE's: the 41 texts at the start of Appendix A, the server's texts in Appendix B that name JEELIVE (such as the Rank PDFs' header and share lines), the pictures in `assets/app/images/`, and the app's store listing. Nothing else changes.

## 7.8 Stories' look

The ring's five colours, each story's world, lights and jewel, and every motion of the viewer are in Part 9.6, with their numbers.

# Part 8 — The finish list, the messages and the privacy paragraph

## 8.1 Done when (the new app)

- [ ] Every screen of Part 1, with every text of Appendix A word for word (brand texts changed only).
- [ ] Every number of Part 2 and Part 3; every table read from the feed.
- [ ] Guests play without signing in; the guest door on what needs an account.
- [ ] Every screen at 390 × 844 and at 340 × 720 with nothing cut, in JEELIVE's colours, fonts, pictures, sounds and motion; reduced motion rests.
- [ ] The package checked with `sha256sum -c SHA256SUMS`, loaded, and the feed continued from its `feed_version`.
- [ ] The feed client of Part 5: messages checked and answered 2xx, `/versions` every 15 minutes, versions applied all or nothing, `/applied` and `/failed` sent; retired items kept.
- [ ] The sharing door of Part 6.3 and the call of Part 6.2; the 5-try limit; no PIN in any log or store.
- [ ] Every shared test of Part 6.7 passes against JEELIVE's preview, with TEST accounts.
- [ ] NEET Rank of Part 4, if built, with every number sourced.
- [ ] Keys only on the new app's server.
- [ ] Stories of Part 9, with its own list (9.8).

## 8.2 Phase 2, step by step

1. The new team builds the new app and its server against JEELIVE's **preview**, and loads the package: Rank and Rapid Fire first, then Stories (Part 9), whose top button opens Rapid Fire.
2. They give JEELIVE's owner: their staging feed-message address, their sharing door's address and their sharing key.
3. The owner, on the "Partner app" page of JEELIVE's preview: under "Live data feed" puts in the message address, presses "Make a new partner key" and "Make a new signing secret" (each shown once: they go to the new team's server) and switches the feed on; under "Shared students" puts in their check address and key and presses "Make a new sharing key (for their server)".
4. Both teams run the shared tests of Part 6.7. The owner switches each sharing direction on only when they pass.
5. The owner compares the two apps side by side on a real Android phone and a real iPhone.
6. The owner publishes JEELIVE (so its production server has the feed and the doors) and does step 3 again on production. The new app goes to the stores.

## 8.3 The message for the website team (jeelive.ai)

> JEELIVE's app is getting a partner app with Rank, Rapid Fire and Stories. A student of either app will sign in to the other with the same phone and PIN, only at their own first sign-in. Never in bulk. For JEELIVE's half we need two small things from the website, both called only by JEELIVE's app server with its relay key:
>
> 1. **`GET /api/app-relay/phone-status?phone=<10 digits>`** → `{"data": {"known": true | false}, "meta": {"api_version": "1"}}`: does this number have a jeelive.ai account. Relay key only, never answered to a browser. JEELIVE calls it only after your `/auth/phone` has answered 401, so that a JEELIVE student's wrong PIN is never sent to the partner app.
> 2. **`X-JL-Channel: partner`** on `POST /api/auth/phone/signup` from JEELIVE's server (with the relay key): make the account as usual and record its sign-up channel as **"partner app"**. JEELIVE's server then sets the name with your usual `PUT /api/profile/display-name`.
>
> Nothing else changes: your sign-in, wrong-PIN counting and messages stay as they are. Until both exist, JEELIVE asks nobody. Your own sign-in page joining the sharing is for later (Phase 3), after your team builds the same check.

## 8.4 The message for the new app's team

> Welcome. Start with the mission (`JEELIVE_Partner_App_Mission.pdf`, short). Everything you need to rebuild Rank, Rapid Fire and Stories exactly is in the book (PDF, or `BOOK.md` with the same text), the data package and the code pack (JEELIVE's own code for the three features, and nothing else); each comes by a link that works for 7 days. Then the book's Part 0. The rules that matter most: the same words (Appendix A) and numbers (Part 2), your own Rapid Fire world, keys only on your server, nothing deleted (retired instead), NEET Rank only from official data (Part 4).
>
> Stories keep our mechanism exactly, with your own fixed content: the top 200 formulae and concepts of Class 11 and Class 12, checked by two teachers each (Part 9; the content file's shape and 13 checked items are in `examples/stories_examples.json`).
>
> To stay up to date, build the feed client of Part 5 and give JEELIVE's owner your message address. For shared students, build the door of Part 6.3 and give the owner its address and your key. Both stay off until we pass the shared tests of Part 6.7 together, on JEELIVE's preview and your staging, with TEST accounts only.
>
> Questions about anything in the book go to JEELIVE's owner, who passes them to JEELIVE's app side.

## 8.5 For JEELIVE's owner: the 7-day links

On the "Partner app" page (`/api/owner/partner`): under "Build guide", the buttons "Mission (PDF) link", "Book (PDF) link", "Book text (.md) link", "Pictures + example data (ZIP) link" and "Code pack (ZIP) link"; under "Data package", "Build the package now" (a minute or two, from the live data at that moment), then "Make a 7-day download link". Each link works for **7 days** and is shown once; a new one can be made at any time. Send the links to the new team; they are not passwords, but anybody with a link can download until it ends. Give them the code pack, **not JEELIVE's GitHub**: the repo and its history hold JEELIVE's tests and notes with the sign-in details of real accounts.

## 8.6 The privacy paragraph (both apps)

JEELIVE's privacy policy (version 2026-12-10, section "Account and sign-in") says, and the new app's policy says the same with the names swapped:

> Shared sign-in with JEELIVE's partner app (an app with Rank, Rapid Fire and Stories): when this is switched on, a student of either app can sign in to the other with the same phone number and PIN. Only at your first sign-in to the other app, the other app's server asks this one (or this server asks it) whether that phone number and PIN are right; the answer is only yes or no, plus your name, exam and class on a yes, and the account is then made for you. Your PIN is never sent on to be kept, never stored in plain form and never shown, and whole student lists are never copied between the apps. A PIN typed for an existing JEELIVE account is never sent to the partner app. After that first sign-in the two accounts are separate: changing your PIN, resetting it or deleting your account in one app does not change the other, and each app keeps its own Rapid Fire coins, levels, friends and gangs.

# Part 9 — Stories: the third feature

The new app has a third feature: **Stories**. It uses **JEELIVE's Stories mechanism exactly**: the row of round rings, the moving ring, the full-screen viewer with its cube turn, every tap, hold and swipe, the jewel cards, the lights and the motion. **Its content is new and is the new app's own**: the most important formulae and concepts of Class 11 and Class 12.

**Build it after Rank and Rapid Fire** (Parts 1–8): its top button opens Rapid Fire's Solo Sprint.

**The content is fixed.** The slides are the same, in the same order, for every student, every day. On JEELIVE a story is built from live data and changes with each 12-hour edition. **None of that applies here**: there are no editions, no daily spotlight and no rotation. The content changes only when the new app's teachers correct a slide or add one (9.4).

- Picture `shots/s01_home_stories.jpg`: JEELIVE's Stories row on Home (TEST account), under the greeting; it scrolls sideways through all nine. The moving 5-colour ring is on every story not yet opened
- Picture `shots/s02_story_slide.jpg`: A story full screen: the bars, the story's name, the jewel card, the two buttons
- Picture `shots/s01_home_stories_340.jpg`: The same row on a small phone (340 × 720)
- Picture `shots/s02_story_slide_340.jpg`: The same slide on a small phone

## 9.1 What stays the same, and what is new

| | JEELIVE (copy it exactly) | The new app |
| --- | --- | --- |
| The row | Round rings in the owner's order; the name under each (two lines kept, so the row never changes height); the built-in row is drawn until the server answers | **The same** |
| The moving ring | Five colours blended into one band, turning, with a light ray crossing now and then; still under Reduce Motion; paused off screen and in the background | **The same** |
| When a ring moves | The story was not opened in this 12-hour edition | The story still has a slide the student **has not read** (9.5) |
| The viewer | Tap right / left, hold, swipe sideways (cube turn), swipe down (close), swipe up (the top button), laptop keys | **The same** |
| The bars | One bar per slide (a story has up to four), filled by position | One bar per slide **of the chapter in front**, at most 20 at a time, filled by position the same way, and a counter `37/200` (9.3) |
| A slide's time | 5 seconds | **7 seconds for a formula, 9 for a concept.** A formula is read, not glanced at. This is the only timing that changes |
| Where a story opens | Its first slide | **The first slide not yet read** (9.5) |
| The two buttons | The slide's feature; the edition's Rank tool | **"Is chapter ka Rapid Fire"** and **"Agla chapter"** (9.3) |
| The content | Live data, editions, the owner's cards | **A fixed content file** (9.4); the row (order, names, states) comes separately, as on JEELIVE (9.7) |
| The owner | Order, names, live / soon / hidden, exam dates, pictures, cards, tap counts | Order, names, live / soon / hidden, **the 4-story or 12-story row**, tap counts (9.7) |

## 9.2 The stories

**At launch, four stories** (the owner's own example):

| id | Name in the row | What is in it | Slides |
| --- | --- | --- | --- |
| `f11` | Class 11 Formulae | The 200 most important formulae of Class 11: Physics, Chemistry, Maths | 200 |
| `f12` | Class 12 Formulae | The 200 most important formulae of Class 12 | 200 |
| `c11` | Class 11 Concepts | The 200 most important concepts of Class 11 | 200 |
| `c12` | Class 12 Concepts | The 200 most important concepts of Class 12 | 200 |

**The subject-wise row** is the owner's switch (9.7), with no new content. It has twelve stories: "Physics 11 Formulae", "Chemistry 11 Formulae", "Maths 11 Formulae", and so on for Class 12 and for Concepts. Each takes the same items, only those of its subject, in the same order. So the 200 of each class and kind are split across the three subjects, roughly 60 to 70 each. A student's reading (9.5) is kept by item, so it carries over from one row to the other.

- **Which 200:** the new app's teachers choose them: first what JEE Main asks most (the papers of 2019–2026), then NCERT's weight. **Every item is checked by two teachers before it goes live.**
- **The order in a story:** Physics, then Chemistry, then Maths; chapters in NCERT order; inside a chapter, the most important first.
- **Words:** what a student reads is in Hinglish, as on JEELIVE ("Acceleration constant ho tab"). Symbols and formulae are in standard notation.
- **The same for everyone:** guests and signed-in students see the same stories. Nothing in them is personal.

## 9.3 One slide

The body of a slide is JEELIVE's **jewel card** (`src/stories/JewelCard.tsx`): the story's two colours corner to corner, gloss on the upper half, a glint crossing, a thin running edge, the card rising as it comes. Each line is placed where JEELIVE's card has it:

**A formula slide**

- **Eyebrow** (JEELIVE's eyebrow: heavy 11, letter-spaced): subject and chapter, `PHYSICS · KINEMATICS`.
- **The formula, big**, where JEELIVE's card puts its counting number: drawn from the item's SVG (9.4), 60 points tall, or 48 on a short phone (under 760 tall, JEELIVE's own `compact` rule): the sizes of JEELIVE's counting number. A wide formula shrinks to the card's width; it is never cut. It does not count up.
- **Title:** the formula's name.
- **Subtitle:** when it applies (3 lines at most; 2 on a short phone).
- **Rows** (JEELIVE's glass rows; 3 at most, 2 on a short phone): what each symbol is.

**A concept slide**

- **Eyebrow:** the same.
- **Title:** the concept's name (two lines at most).
- **Subtitle:** the idea, in 3 lines at most.
- **Rows:** up to 3 key points.

**Around the card**

- **The head** (JEELIVE's): the story's small round icon and its name. Under the name: the chapter and the slide's place, `Kinematics · 37/200`, in white at 68% (`custom_s2Muted`), 12 points.
- **The bars:** one per slide of the chapter in front, filled by position as on JEELIVE: the ones before the slide in front are full, the one in front fills over the slide's time, the ones after it are empty. A chapter of more than 20 slides shows them 20 at a time (slides 1–20, then 21–40). What is read is shown by the ring, not by the bars.
- **The top button** (big, in the story's colour, as JEELIVE's): **"Is chapter ka Rapid Fire"**. It opens a Solo Sprint on that one chapter (one pick, subject and chapter, with the student's own card count; Part 2). When the chapter has fewer cards than the count, Rapid Fire's own note shows. A chapter that Rapid Fire's chapter list does not have plays the whole subject. **Swipe up does the same.**
- **The second button** (small): **"Agla chapter"**. It jumps to the first slide of the story's next chapter. It is not shown in the last chapter.
- Both labels fit one line on a 340-wide phone.

- Picture `shots/s03_story_held.jpg`: Holding a finger down: the bars and buttons fade away and the slide waits
- Picture `shots/s04_story_rank_slide.jpg`: JEELIVE's last slide of a story, in its Rank tool's jewel with the diamond: the same card family the formula slide uses
- Picture `shots/s05_story_cube.jpg`: Swiping sideways: the next story turns in like the side of a cube

## 9.4 The content file

The new app's server answers two things, both public, the same for every student and with nothing personal in them. Their shapes, with 13 correct, checked items and their drawings, are in `examples/stories_examples.json` (made by `stories_example.py` from `stories_source.json`, with `tex2svg.js` drawing each formula; all three are in the book's ZIP, next to `examples/`).

- **The row**, `GET <the new app's server>/stories`, contract `newapp.stories.row.v1`: `version`, `layout` (`four` or `subject`), `content_version`, and `items[]`, each with `id`, `name` and `state`, in the owner's order. This is JEELIVE's `GET /api/app/stories`, without editions, dates or cards.
- **The content**, `GET <the new app's server>/stories/content?have=<version>`, contract `newapp.stories.content.v1`: `{"same": true}` when the phone already has that version, otherwise the whole content (gzip on the way).

| Field of the content | What it is |
| --- | --- |
| `contract_version`, `version`, `generated_at_utc`, `content_sha256` | The contract; a number that only goes up with each new content version; when it was made; the SHA-256 of the content's canonical JSON without `content_sha256` |
| `stories[]` | Every story of both rows: `id`, `layout` (`four` or `subject`), its default `name` (24 characters at most, as JEELIVE's), `class` (11 or 12), `kind` (`formula` or `concept`), `subject` (null in the 4-story row). A story holds the live items of its class and kind (and subject) |
| `items[].id` | Stable for ever, and never carrying a number of place, for example `f11-phy-kinematics-third-equation` |
| `items[].class`, `kind`, `subject`, `chapter` | Where it belongs. `chapter` is the exact name in Rapid Fire's chapter list (`rf_chapters`, Appendix D.4) wherever one exists, so the top button finds it |
| `items[].order` | Its place among the live items of its class and kind. It sorts and is never shared by two live items. An item added later takes a number between two others (12.5, for example), so nothing else moves |
| `items[].state` | `live` or `retired`. **Nothing is deleted:** a slide taken out is retired, as in the feed (Part 5.4) |
| `items[].name` | The formula's or the concept's name |
| `items[].latex`, `svg`, `spoken` | A formula as LaTeX, as written and checked by the teachers; its drawing, a self-contained SVG made once from the LaTeX on the server when the content is built (MathJax, every glyph inside), kept inside the item; what a screen reader says |
| `items[].when` | A formula: when it applies. A concept: the idea |
| `items[].rows` | `[{title, sub}]`: a formula's symbols, or a concept's key points |
| `items[].sha256` | The SHA-256 of the item's canonical JSON without its own `sha256` (keys sorted, no spaces, UTF-8, as in the feed). It covers the drawing, which is inside the item |

- **The phone draws the SVG** with `react-native-svg`. So a formula looks the same on Android, on an iPhone and in a browser, and needs no network.
- **The app ships with a copy of the content**, so Stories work offline from the first open. When the row's `content_version` is newer than the phone's, the phone asks for the content, checks every checksum, and only then uses it. A copy that does not check out is never shown.
- **A new version only corrects or adds.** It never reorders anything without a reason and never changes by the day.

## 9.5 Read, and where a story opens

- **A slide counts as read once it has been in front for 2 seconds**, the time a finger holds it included (holding is reading). Tapping quickly past it does not count.
- What is read is **kept on the phone only**, by item id, as JEELIVE keeps its marks (`stories.seen.v2`, phone only). Nothing goes to any server.
- **The ring moves while the story has a live slide not yet read.** It turns grey once every slide is read. An item added later makes it move again.
- **A story opens on its first slide not yet read**, in order. When everything is read, it opens on slide 1.
- Tap left on a story's first slide goes to the story before it; tap right on the last slide goes to the next story, or closes after the last one. This is JEELIVE's rule.
- The viewer draws only the story in front and its two neighbours (JEELIVE's rule), and inside a story only the slide in front and its neighbours, so 200 slides cost nothing.

## 9.6 The mechanism, number by number (copy exactly)

From JEELIVE's code (`src/stories/`, every file in Appendix A; `backend/stories.py` in Appendix B):

- **The row** (`StoriesRail.tsx`): the ring 68 across with a face of 62 (`RING = 64`: the ring `RING + 4`, the face `RING - 2`), each item 78 wide, the name under it in 11.5 points, two lines tall always. Unread: semibold in the page's ink. Read: regular, muted, with a grey 2-point ring. The coming-soon badge "JALDI" is gold, heavy 9 points. A ring's spoken name: "`<name>` story", then ", jaldi aa raha" and ", nayi" when they apply.
- **The moving ring** (`Ring.tsx`): the five colours `custom_storyRing1`–`5` (`#FEDA75`, `#FA7E1E`, `#D62976`, `#962FBF`, `#4F5BD5`) in one gradient disc, the face covering its middle, leaving a band 3 points wide. One turn in 4 seconds. The light ray: every 3.6 seconds, crossing for 0.32 of that, each ring 0.09 later than the one before it, like a wave along the row. A gloss lies on the face. One clock serves all the rings. It stops when the screen is not in front or the app is in the background, and never starts under Reduce Motion (the ring then stands still, same colours).
- **Opening and closing** (`Viewer.tsx`): the viewer fades and grows in over 250 ms, from 0.92. Swiping down moves the whole sheet: it rounds its corners and shrinks towards 0.85, and the dark behind it fades. It closes past 120 points or a fast flick (900 points a second), and springs back otherwise. The close button "Story band karo" sits top right, 44 × 44. On a laptop: arrows move, Escape closes.
- **Moving** (`Viewer.tsx`): a tap (300 ms at most) on the left 30% of the screen goes back, anywhere else forward. A hold of 220 ms pauses; the bars and buttons fade out in 150 ms and come back when the finger lifts. Any finger down pauses the bar. A sideways swipe turns the cube, which feels heavy past the first and last story (0.3). It moves on past 0.3 of the width or a flick of 500 points a second. The spring is damping 20, stiffness 180, mass 0.8. A swipe up of 80 points presses the top button. Screen readers get "Agli slide" and "Pichhli slide".
- **The cube:** perspective three widths. Each side turns about its shared edge, up to 90°. Under Reduce Motion it is a plain slide sideways.
- **The page** (`StoryPage.tsx`): bars 3 points tall with 4 between them, white filling over a faint white track. The fill is linear and keeps its full time even under Reduce Motion (otherwise the viewer would race through). It stops while a finger is down and starts the slide again when its story comes back in front. Behind everything is the story's deep two-colour world (never black) with two soft lights drifting (`Glow.tsx`): 340 points each, 14 seconds one way and 1.3 times that for the other, at most 42% strong, still under Reduce Motion and on any story not in front.
- **The card** (`JewelCard.tsx`, `SlideCard.tsx`): it rises 12 points while fading in over 220 ms, only on the story in front. Its room runs from 72 below the top inset to 144 above the bottom inset, so it always ends above the buttons. A short phone (under 760 tall) gets the smaller sizes.
- **The buttons:** the top one 56 tall, the second 48, both pill-shaped. A finger on them holds the slide, and a tap on them never counts as "next".

**Each story's look:** JEELIVE's own families (Part 7; exact colours in `theme.ts`):

| Story | Its world, ring lights and jewel | Icon |
| --- | --- | --- |
| Class 11 Formulae | Friends' teal and gold (`arena.tealHi`, `arena.gold`, jewel `teal`) | `function-variant` |
| Class 12 Formulae | BITSAT's navy and cyan (`custom_btDeep`, `custom_btAccent`, `custom_btMid`) | `function-variant` |
| Class 11 Concepts | Wing Fire's orange and gold (`custom_wfDeep`, `custom_wfGold`, `custom_wfMid`) | `lightbulb-on-outline` |
| Class 12 Concepts | JEE Advanced's violet and gold (`storyFx.advViolet`, `storyFx.advGold`) | `lightbulb-on-outline` |

In the 12-story row, every story takes the look of its class and kind; its subject is in its name and in the eyebrow. The icons are Material Community Icons, the set JEELIVE uses.

## 9.7 The owner's page

The new app gets its own page, like JEELIVE's `/api/owner/stories`:

- Order, name (24 characters at most) and state of every story. **live** opens it. **soon** shows the ring with the gold "JALDI" badge and one slide: the story's name with JEELIVE's gold "IT'S COMING SOON" pill, no date, no picture, no button. **hidden** keeps it out of the row.
- **The row:** 4 stories or 12 subject-wise (`layout` of the row, 9.4). A phone sees a change within a minute, the next time the row is read. A viewer already open keeps the row it opened with, as on JEELIVE.
- **Counts by day:** stories opened, top buttons and second buttons pressed. Never a student: JEELIVE counts only the story and the button (`POST /api/app/stories/tap`), and nothing when the student has turned analytics off.

- Picture `shots/s06_story_soon.jpg`: A coming-soon story on JEELIVE: the gold pill (the new app's soon story keeps the pill, without a date or picture)
- Picture `shots/s07_home_seen.jpg`: Back on Home: the opened stories' rings are grey, the rest still move
- Picture `shots/s06_story_soon_340.jpg`: The coming-soon story on a small phone

## 9.8 Done when (Stories)

- [ ] The row, the ring and the viewer as in 9.6, at 390 × 844 and at 340 × 720, with Reduce Motion resting.
- [ ] The four stories of 9.2, 200 checked items each. The 12-story row from the same items.
- [ ] Formulae drawn from SVG, the same on Android, an iPhone and the web; screen readers read `spoken`.
- [ ] Opens on the first slide not read; 2 seconds count as read; the ring grey only when all are read.
- [ ] "Is chapter ka Rapid Fire" opens that chapter's Solo Sprint; "Agla chapter" jumps; swipe up = the top button.
- [ ] Works offline from the first open; a new content version loads whole or not at all; nothing deleted (retired).
- [ ] The owner's page of 9.7; counts without any student.


# Appendix A — Every screen file: its notes and every text on it

Every file of the three features' screens: 135 files, 2406 texts. Each text is copied by the TypeScript compiler from the code itself (`ts_strings.js`), so it is word for word, with its line. `${…}` is a value filled in on screen (a name, a number); ⏎ is a line break. A label after the line number says where the text goes (for example `accessibilityLabel`: read aloud by a screen reader, not printed). The quoted notes under each file name are the file's own notes, as JEELIVE's developers wrote them.

## The texts that name JEELIVE (the new app puts its own name here)

41 texts. Everything else on these screens stays word for word.

- `app/(tabs)/rank.tsx` L210: `JEELIVE.AI · Rank`
- `app/rapid/cup/[cid].tsx` L140: `🏆 Watch my Rapid Fire Knockout Cup live on JEELIVE.AI!\n${cup.size} players · ${cup.label}\nWatch code: ${cup.code}\nApp → Rapid Fire → Knockout Cup → Watch with a code.`
- `app/rapid/cup/[cid].tsx` L141: `🏆 Join my Rapid Fire Knockout Cup on JEELIVE.AI!\n${cup.size} players · ${cup.label} · ${cup.cards} cards a match\nOpen the app → Rapid Fire → Knockout Cup and press Join before the timer runs out.`
- `app/rapid/gang/[gid].tsx` L100: `Join ${g.name} on JEELIVE.AI Rapid Fire and battle other gangs with us!\n${RF_BASE}/g/${g.id}/${g.invite_code}`
- `src/arenaMode.ts` L29: `Rapid Fire · JEELIVE.AI`
- `src/rank/MetalCard.tsx` L30: `JEELIVE.AI`
- `src/rank/PdfButton.tsx` L13: `📄 Meri college list, JEELIVE.AI (2026 ke official data par). Apni list free mein banao: ${link}`
- `src/rank/pdf.ts` L12: `JEELIVE-Rank-Card.png`
- `src/rank/pdf.ts` L31: `JEELIVE-Rank.pdf`
- `src/rank/share.ts` L28: `JEELIVE-Rank-Card.png`
- `src/rank/share.ts` L28: `🎯 Mera JEELIVE.AI Rank Card · JEE Main 2026`
- `src/rank/share.ts` L36: `JEELIVE-BITSAT-Card.png`
- `src/rank/share.ts` L36: `🎯 Mera JEELIVE.AI Rank Card · BITSAT 2026`
- `src/rank/share.ts` L48: `JEELIVE-COMEDK-Card.png`
- `src/rank/share.ts` L48: `🎯 Mera JEELIVE.AI Rank Card · COMEDK 2026`
- `src/rank/share.ts` L53: `JEELIVE-Rank-World.png`
- `src/rank/share.ts` L53: `🎯 Mera JEELIVE.AI Rank World · COMEDK 2026`
- `src/rank/share.ts` L56: `JEELIVE-Rank-World.png`
- `src/rank/share.ts` L56: `🎯 Mera JEELIVE.AI Rank World · JEE Main 2026`
- `src/rank/share.ts` L69: `JEELIVE-Shortlist.png`
- `src/rank/share.ts` L69: `⭐ Meri college shortlist (JEELIVE.AI)`
- `src/rank/share.ts` L74: `JEELIVE-Rank-World.png`
- `src/rank/share.ts` L74: `🎯 Mera JEELIVE.AI Rank World · ${name} 2026`
- `src/rapid/CrownShare.tsx` L26: `JEELIVE.AI · RAPID FIRE`
- `src/rapid/CrownShare.tsx` L51: `👑 I'm a ${s.crown.won}× Knockout Cup champion on JEELIVE.AI Rapid Fire!\nLatest title: ${s.label}. Think you’re faster? Beat me!`
- `src/rapid/CrownShare.tsx` L52: `👑 I just won my ${s.no === 1 ? "first" : ordinal(s.no)} ${s.night ? "Cup Night" : "Knockout Cup"} on JEELIVE.AI Rapid Fire!\n${s.size} players · ${s.label}. Think you’re faster? Beat me!`
- `src/rapid/CrownShare.tsx` L53: ``${code ? `\nMy Friend Code: ${prettyCode(code)}` : ""}\nhttps://jeelive.ai``
- `src/rapid/CrownShare.tsx` L56: `JEELIVE-Crown.png`
- `src/rapid/DailyShare.tsx` L27: `JEELIVE.AI · ALL INDIA RAPID FIRE`
- `src/rapid/DailyShare.tsx` L53: ``🔥 ${result.rank ? `I'm #${grouped(result.rank)} in India` : "I finished"} in today's JEELIVE.AI All India Rapid Fire!\n``
- `src/rapid/DailyShare.tsx` L55: ``Same ${result.total} PCM cards for every JEE student. Can you beat me?${code ? `\nMy Friend Code: ${prettyCode(code)}` : ""}\nhttps://jeelive.ai``
- `src/rapid/DailyShare.tsx` L58: `JEELIVE-All-India.png`
- `src/rapid/GetTheApp.tsx` L23: `JEELIVE.AI app abhi sirf Android par hai.`
- `src/rapid/GetTheApp.tsx` L46: `The full Rapid Fire lives in the JEELIVE.AI app. Free.`
- `src/rapid/GetTheApp.tsx` L66: `YOU PLAYED ON JEELIVE.AI`
- `src/rapid/GetTheApp.tsx` L71: `BACK TO JEELIVE.AI`
- `src/rapid/social.ts` L31: `⚔️ Rapid Fire match on JEELIVE.AI! ${label} · ${room.cards || 30} cards · 20 s each.\nTap to take a seat (app or browser). Join and we become friends:\n${roomLink(room.id)}`
- `src/rapid/social.ts` L32: `${room.revenge ? "🔥 Badla time! Rematch me" : "⚔️ Join my Rapid Fire match"} on JEELIVE.AI! ${label} · ${room.cards || 30} cards · 20 s each.\nTake your seat before the timer runs out: ${roomLink(room.id)}`
- `src/rapid/social.ts` L40: `Add me on JEELIVE.AI Rapid Fire and let’s see who is faster!\nMy Friend Code: ${prettyCode(code)}\nIn the app: Rapid Fire → Gang → Enter a friend’s code.`
- `src/stories/slides.ts` L50: `JEELIVE`
- `src/stories/slides.ts` L71: `JEELIVE SE`

## The Rapid Fire tab and its routes

### `app/(tabs)/rank.tsx`

288 lines · 21 texts on screen

> JEELIVE.AI Rank: one text-only screen on pure black. The tool tiles are coloured metal cards; everything below stays quiet black. All cut-off data stays on our server.

- L48: `Rank ${fmt(b.rank)}`
- L48: `${b.marks} marks`
- L48: `${b.percentile} percentile`
- L49: `Female`
- L49: `PwD`
- L125: `tabPress`
- L210: `JEELIVE.AI · Rank`
- L211: `Rank & college world`
- L212: `JoSAA · CSAB · JAC Delhi · BITSAT · COMEDK · JEE Advanced · WBJEE, 2026 cutoffs`
- L227 · label: `JEE Main`
- L227 · label: `BITSAT`
- L227 · label: `COMEDK`
- L237 · label: `My marks`
- L237 · label: `Percentile chart`
- L249 · label: `Top 50 ki PDF`
- L255: `2026 ke data par estimate. Asli cutoff har saal badalta hai.`
- L256: `Data: NTA JEE Main 2026, JoSAA 2026 Round 1–5, CSAB Special 2026 Round 1–2, JAC Delhi 2026 Round 1–4. Trend: JoSAA 2025 final round.`
- L263 · accessibilityLabel: `All India series`
- L266 · accessibilityLabel: `My results`
- L271 · title: `Branch`
- L271 · allLabel: `All branches`

### `app/(tabs)/rapid.tsx`

76 lines · 1 texts on screen

> The Crimson Arena: Rapid Fire's own world with its own bottom bar. The app's bar hides while this tab is open.

> Every time a student comes into Rapid Fire (from Home or any other part of the app, not back from a match), today's
> All India round is offered first until it is played. ENTER opens the cards; EXIT stays on the Rapid Fire home.

- L50 · prefetch(): `u.${uid}.rfboard.JEE`

### `app/rapid/challenge.tsx`

98 lines · 23 texts on screen

- L25 · useCached(): `rf.catalog.JEE.portrait`
- L42: `your gang`
- L42: `${picked.length} friend${picked.length > 1 ? "s" : ""}`
- L44 · title: `Play Friends`
- L44 · sub: `A WhatsApp link, one gang, or up to 4 friends`
- L47: `CHALLENGE GANG`
- L47: `CHALLENGE ${picked.length} FRIENDS`
- L47: `SEND CHALLENGE`
- L48: `${scopeSubjects(picks)} · ${count} cards · tap to change`
- L48: `Tap to pick subjects`
- L54: `Share a match link`
- L55: `Anyone with the link takes a seat, in the app or a browser. Whoever joins becomes your friend.`
- L58 · label: `SHARE MATCH LINK`
- L59: `Up to 4 players · ${invites} invited too`
- L59: `Up to 4 players join you`
- L62 · title: `Your gangs`
- L65 · accessibilityLabel: `${g.name}, ${g.members} members`
- L70: `Add members first`
- L70: `${g.members} members · ${g.online} online`
- L76 · title: ``Friends${picked.length ? ` (${picked.length}/${MAX_FRIENDS})` : ""}``
- L78 · sub: `Level ${f.level} · ${seenText(f)}`
- L80: `No friends yet? Share a match link above. Everyone who joins from it becomes your friend.`
- L81 · label: `Find friends`

### `app/rapid/cup/[cid].tsx`

275 lines · 71 texts on screen

- L23: `Final`
- L23: `Semi-finals`
- L23: `Quarter-finals`
- L23: `Round of 16`
- L23: `Round of ${n * 2}`
- L32: `You`
- L32: `BYE`
- L32: `TBD`
- L40: `LIVE`
- L40: `Starts in ${m.starts_in}s`
- L40: `Starting…`
- L41 · accessibilityLabel: `Watch this match live`
- L41: `Watch`
- L42: `YOUR MATCH`
- L73: `CHAMPION`
- L77: `Who will it be?`
- L140 · sendWhatsApp(): `🏆 Watch my Rapid Fire Knockout Cup live on JEELIVE.AI!\n${cup.size} players · ${cup.label}\nWatch code: ${cup.code}\nApp → Rapid Fire → Knockout Cup → Watch with a code.`
- L141 · sendWhatsApp(): `🏆 Join my Rapid Fire Knockout Cup on JEELIVE.AI!\n${cup.size} players · ${cup.label} · ${cup.cards} cards a match\nOpen the app → Rapid Fire → Knockout Cup and press Join before the timer runs out.`
- L147 · label: `Back`
- L150: `Not enough players`
- L150: `Cup closed`
- L151: `Nobody joined in time. Try an Open Cup: rivals are always ready.`
- L151: `The host closed this cup.`
- L152 · label: `New cup`
- L159: `YOU WON THE CUP!`
- L160: `+${cup.prize} coins for you`
- L160: `Knocked out this time. Next cup is yours!`
- L160: `What a cup! Thanks for watching.`
- L162: `+ DIAMONDS`
- L167: `SEATS`
- L168 · width: `${(cup.players.length / cup.size) * 100}%`
- L170: `Starts when all seats fill or the timer ends. Practice rivals take the empty seats.`
- L170: `Starts when the host presses START, all seats fill, or the timer ends. Empty seats become byes.`
- L174: `Round`
- L174: `· LIVE`
- L175: `Your match is ready!`
- L175: `You’re through. Next round soon…`
- L175: `You’re out. Keep watching!`
- L175: `Follow every match live`
- L180 · label: `PLAY YOUR MATCH`
- L180 · sub: `${cup.cards} cards · winner goes through`
- L186: `Open`
- L189 · title: `Bracket`
- L189 · action: `Swipe ›`
- L195: `WATCH CODE`
- L197: `watching with the code`
- L197: ` · you’re watching`
- L199 · accessibilityLabel: `Copy watch code`
- L200 · accessibilityLabel: `Share the watch code on WhatsApp`
- L203 · title: `Invited (${cup.invited_players.length})`
- L204 · sub: `Level ${p.level}`
- L205: `IN ✓`
- L205: `Invited`
- L206 · label: `Remind on WhatsApp`
- L215 · label: `Close`
- L217: `Cup Night #${cup.night_no}`
- L217: `${cup.size}-Player Cup`
- L217: `Knockout Cup`
- L218: `Friends`
- L224 · label: `JOIN THE CUP`
- L224 · sub: `${cup.players.length}/${cup.size} in`
- L225 · label: `START`
- L225: `${cup.players.length} players · empty seats become byes`
- L225: `Waiting for 1 friend to join`
- L226: `Cancel cup`
- L226: `Leave`
- L229 · label: `NEW CUP`
- L229 · sub: `Win every round. Lift the cup.`
- L232: `Cancel this cup?`
- L233: `Everyone you invited loses their seat. You can open a new cup any time.`
- L234 · label: `Keep the cup`

### `app/rapid/cup/index.tsx`

180 lines · 56 texts on screen

- L23 · 4: `Semis → Final`
- L23 · 8: `Quarters → Semis → Final`
- L23 · 16: `Round of 16 → Final`
- L40 · useCached(): `rf.catalog.JEE.portrait`
- L63 · title: `Knockout Cup`
- L63 · sub: `Win every round. Lift the cup.`
- L66: `FIND A CUP`
- L66: `CREATE CUP`
- L66 · sub: `${size} players · ${label}`
- L70: `KNOCKOUT CUP`
- L71: `cards a match · every round starts together · lose once and you’re out`
- L73: `Win 30 coins`
- L73: `+40 per real rival`
- L74: `Diamonds for`
- L74: `the top two`
- L75: `Cup Champion`
- L75: `trophy`
- L79 · accessibilityLabel: `Your cup is on. Open it`
- L80: `Your cup is on!`
- L80: `Tap to open the bracket`
- L88: `invited you`
- L89: `in ·`
- L91 · label: `Join`
- L95 · title: `1 · Who plays?`
- L96: `Open · anyone`
- L96: `Friends · invite`
- L97: `Players from all over join in 40 s. Practice rivals take the empty seats.`
- L97: `Only friends or one gang you pick. You start it when ready; empty seats become byes.`
- L99 · title: `2 · How many players?`
- L103 · accessibilityLabel: `${n} players`
- L105: `PLAYERS`
- L112 · title: `3 · Battleground`
- L113: `${scopeSubjects(picks)} · ${cards} cards · tap to change`
- L113: `Tap to pick subjects`
- L114: `Pick more chapters: a cup match needs ${CUP_CARDS} cards.`
- L114: `Pick your subjects first: tap the ribbon above.`
- L117: `Gang`
- L117: ``Invite friends${picked.length ? ` (${picked.length}/${size - 1})` : ""}``
- L120 · accessibilityLabel: `${g.name}, ${g.members} members`
- L123: `members · whole gang invited`
- L127 · sub: `Level ${f.level} · ${seenText(f)}`
- L128: `Add friends with their Friend Code first, or play an Open Cup.`
- L131 · title: `Watch with a code`
- L133: `Got a cup’s 6-letter watch code? Follow its bracket and every live match. Up to 100 people can watch.`
- L135 · accessibilityLabel: `Cup watch code`
- L135 · placeholder: `CODE`
- L137 · label: `Watch`
- L144 · title: `Your cups`
- L145 · accessibilityLabel: `${c.label} cup`
- L146: `WON`
- L146: `OUT`
- L146: `LIVE`
- L148: `-player cup ·`
- L149: ``Champion: ${c.won ? "You" : c.champion || "—"}${c.prize ? ` · +${c.prize} coins` : ""}``
- L149: `Filling seats…`
- L149: `Rounds in play`

### `app/rapid/cup/night.tsx`

154 lines · 53 texts on screen

- L20: `Doors open`
- L20: `Take your seat any time in the hour before the start.`
- L21: `The draw`
- L21: `On the dot, everybody is drawn into cups of up to 16. Practice rivals fill empty seats.`
- L22: `Lift the crown`
- L22: `Win every round, 15 cards each, and the crown sits next to your name.`
- L30: `Your cup`
- L30: `Cup ${c.no}`
- L30: `players`
- L31: `You won it!`
- L31: `${c.champion.name} won it`
- L32: `${c.round || "Live"} now`
- L32: `Starting`
- L32: `real`
- L34: `Open`
- L34: `Watch`
- L78 · soon: `DOORS OPEN IN`
- L78 · doors: `STARTS IN`
- L78 · drawing: `DRAWING THE CUPS`
- L78 · mine: `LIVE NOW`
- L78 · over: `NEXT CUP NIGHT IN`
- L80 · label: `JOIN CUP NIGHT`
- L80 · sub: `${n.label} · ${n.cards} cards a match · free`
- L81 · label: `Leave Cup Night`
- L82 · label: `GO TO MY CUP`
- L82 · sub: `Your match is waiting`
- L84: `DOORS OPEN AT ${n.doors_label.toUpperCase()}`
- L84: `DRAWING THE CUPS…`
- L84: `NEXT ONE AT ${n.time_label.toUpperCase()}`
- L86 · title: `Cup Night`
- L86: `Every day · ${n.time_label} IST`
- L86: `Every day · 8 pm`
- L96: `Get ready…`
- L96: `The Colosseum is roaring`
- L97: `· up to`
- L97: `per cup · starts`
- L97: `sharp`
- L101: `You’re in! Stay close.`
- L102: `At`
- L102: `your cup is drawn and your first match starts by itself.`
- L105: `You were still in another cup`
- L106: `your other cup was still on, so tonight’s draw went ahead without you. Watch tonight’s cups below, and take a seat again tomorrow.`
- L110 · title: `Who’s in (${n.count})`
- L116: ``${n.count} student${n.count === 1 ? "" : "s"} tonight${n.friends.length ? ` · ${n.friends.length} of your friends` : ""}``
- L116: `Nobody yet. Take the first seat and bring your friends!`
- L116: `Nobody took a seat tonight.`
- L121 · title: `Tonight’s cups (${Math.max(n.cups_total || 0, n.cups.length)})`
- L125 · title: `How Cup Night works`
- L129: `${title} · ${n.doors_label}`
- L129: `${title} · ${n.time_label}`
- L133: `Free to play. Every match is`
- L133: `Rapid Fire cards on`
- L133: `. Leaving a match counts as a loss.`

### `app/rapid/daily-styles.tsx`

43 lines · 5 texts on screen

> The five scenes of the All India Rapid card one below the other, with today's real numbers on each. Only the card in the
> middle of the screen moves and plays its sound (light on older phones). A tap picks the style; it never starts today's one-try round.

- L29 · title: `All India card`
- L29 · sub: `5 styles · tap one to use it`
- L32: `Style`
- L36: `IN USE ✓`
- L36: `USE THIS STYLE`

### `app/rapid/daily.tsx`

201 lines · 24 texts on screen

> All India Rapid: the server deals one card at a time and keeps the clock (the phone never holds the answer key).

- L74 · exam: `JEE`
- L84: ` Your answer is safe — tap Retry.`
- L114 · accessibilityLabel: `Leave All India Rapid`
- L118: `ALL INDIA RAPID`
- L118: ` · ${card.subject} · ${card.chapter}`
- L119: `Round complete`
- L119: `Card ${card.i + 1} of ${total} · ${correct} right`
- L119: `Getting today’s cards…`
- L131: `SAME`
- L131: `PCM CARDS · ALL OF INDIA`
- L133: `20 seconds a card. Pen down. Go!`
- L149 · accessibilityLabel: `${o}${isAns ? ", correct answer" : reveal && picked ? ", your choice, incorrect" : ""}`
- L158: `✓ Correct`
- L158: `⏱ Timed out`
- L158: `↷ Skipped`
- L158: `✗ Incorrect`
- L160: `Checking…`
- L164 · label: `Skip`
- L166: `One try a day · the clock is the server’s · next card comes by itself`
- L171: `Leave the All India round?`
- L172: `The clock keeps running on this card. Finish now to put your score on the board — the cards left count as skipped.`
- L173 · label: `Finish & see my rank`
- L174 · label: `Leave for now`
- L175 · label: `Keep playing`

### `app/rapid/duel.tsx`

351 lines · 41 texts on screen

- L80 · exam: `JEE`
- L103: `${RF_BASE.replace(/^http/, "ws")}/duels/${d.id}/ws`
- L176: ` Tap again to retry.`
- L210: `Physics`
- L220 · label: `Back to the Arena`
- L221: `Setting up your match…`
- L225: `Finding a rival…`
- L227: `A practice rival steps in if nobody is free.`
- L228 · label: `Cancel`
- L234: `Calling your rival…`
- L235 · label: `Start now`
- L242: `Nobody joined this time`
- L243: `A rival is always ready in Quick Match.`
- L244 · label: `Quick Match`
- L250: `Get ready…`
- L252: `Same`
- L252: `cards for everyone ·`
- L252: `s each · +1 per correct`
- L261: `left. Finish your cards to take the win!`
- L269: `RIGHT +1`
- L269: `WRONG`
- L269: `TIME UP`
- L269: `SKIPPED`
- L292 · label: `Skip this card`
- L299: `You’re done!`
- L300: `Waiting for the others to finish…`
- L300: `Waiting for ${shownName(opp)} to finish…`
- L309: `Leave match`
- L309: `Close`
- L311: `KNOCKOUT CUP · `
- L311: `GANG WAR · `
- L311: `BITSAT · `
- L312: `Card ${idx + 1} / ${total}`
- L312: `Match review`
- L312: `Match result`
- L312: `Gang vs Gang`
- L312: `${players.length}-player match`
- L312: `1 v 1 match`
- L322: `Leave the match?`
- L323: `Unanswered cards score 0, you finish last, and this match’s diamonds are lost. The others keep playing.`
- L324 · label: `Keep playing`

### `app/rapid/gang/[gid].tsx`

154 lines · 55 texts on screen

- L39: `Gang War`
- L40: `Your gang against another gang, up to 5 a side, on`
- L40: `. Rivals don’t need to be your friends.`
- L41 · placeholder: `Rival gang name or code (G…)`
- L46: `members ·`
- L46: `W`
- L46: `L`
- L46: `T`
- L48 · label: `Battle`
- L50: `Pick your subjects first: tap Subjects on the Rapid Fire lobby.`
- L51: `No gang found. Ask the rival leader for their gang code.`
- L82: `${name} joined the gang.`
- L82: `Already a member.`
- L85: `Gang`
- L85: `${g.members.length}/${g.max} members · ${g.online} online`
- L86 · label: `CHALLENGE GANG`
- L86: `Add a member first`
- L86: `Up to 5 players per match`
- L91: `Coaching batch · `
- L91: `online now`
- L93: `WINS`
- L93: `LOSSES`
- L93: `TIES`
- L95: `Gang code`
- L95: `· rivals use it to find you`
- L98 · label: `GANG WAR`
- L98 · sub: `vs another gang`
- L99 · label: `Invite link`
- L99: `anyone can join`
- L99: `for friends of members`
- L100 · sendWhatsApp(): `Join ${g.name} on JEELIVE.AI Rapid Fire and battle other gangs with us!\n${RF_BASE}/g/${g.id}/${g.invite_code}`
- L103 · label: `Add friends`
- L104: `Manage`
- L104: `Leave / Report`
- L108 · title: `Members (${g.members.length})`
- L109 · sub: `${m.leader ? "Leader · " : ""}Level ${m.level} · ${m.you ? "You" : seenText(m)}`
- L110 · label: `Remove`
- L113 · title: `Last gang matches`
- L116: `${m.battle.won ? "WON" : m.battle.us === m.battle.them ? "TIE" : "LOST"} ${m.battle.us}–${m.battle.them} vs ${m.battle.rival}`
- L116: ``${m.winner === "Tie" ? "Tie" : `${m.winner} won`} · ${m.players} players``
- L117: `Mixed`
- L119 · label: `View`
- L121: `No gang match yet. Challenge the gang and start the rivalry!`
- L126: `Add your friends`
- L128 · sub: `Level ${f.level} · ${seenText(f)}`
- L129 · label: `Add`
- L130: `All your friends are already here. Add more friends from the Gang tab.`
- L135 · label: `Change name or emblem`
- L136 · label: `Leave gang`
- L137: `Reported ✓`
- L137: `Report this gang`
- L138 · reason: `Reported from the gang screen`
- L139 · label: `Close gang for everyone`
- L140: `If you leave, the longest-standing member becomes the leader.`
- L140: `You can be added again by a friend in this gang.`

### `app/rapid/gang/new.tsx`

76 lines · 18 texts on screen

> Start a gang (name, emblem, friends), or change the name and emblem of one you lead (`gid` given).

- L36: `Edit gang`
- L36: `New gang`
- L36: `Name and emblem`
- L36: `Name it, pick an emblem, bring your friends`
- L38: `SAVE`
- L38: `CREATE GANG`
- L41: `Your gang`
- L43 · accessibilityLabel: `Gang name`
- L43 · placeholder: `Gang name (up to 20 letters)`
- L45: `Gang · friends`
- L45: `Batch · class`
- L46: `Up to 200 classmates. Anyone with the batch link can join.`
- L46: `A circle of friends. The link works for friends of a member.`
- L49 · title: `Emblem`
- L51 · accessibilityLabel: `${id} emblem`
- L57 · title: ``Add friends${picked.length ? ` (${picked.length})` : ""}``
- L60 · sub: `Level ${f.level} · ${seenText(f)}`
- L63: `No friends yet. You can create the gang now and add friends later.`

### `app/rapid/player/[pid].tsx`

175 lines · 44 texts on screen

- L55: `${p.name} is now in ${name}.`
- L55: `${p.name} is already in ${name}.`
- L59: `Your profile`
- L59: `Player`
- L67: `· Level`
- L73 · label: `Avatar & frame`
- L74 · label: `Entry effect`
- L76 · label: `Send my Friend Code`
- L76 · sub: `${prettyCode(p.friend_code)} · ${p.friend_count} friend${p.friend_count === 1 ? "" : "s"} so far`
- L77 · label: `Unblock`
- L79: `Friends ✓`
- L80 · label: `Enter code`
- L81 · label: `Challenge`
- L83 · label: `Add to gang`
- L83: `Friends are made with a Friend Code. Ask`
- L83: `for theirs, enter it, and you can challenge each other.`
- L91 · label: `MATCHES`
- L92 · label: `WINS`
- L93 · label: `WIN %`
- L94 · label: `BEST WIN RUN`
- L95 · label: `ACCURACY`
- L99 · title: `Diamond Vault`
- L102: `Longest Phoenix streak:`
- L105 · label: `Watch entry · ${effectOf(p.entry).label}`
- L107 · title: `Trophies (${p.trophies.length})`
- L111: `No trophies yet.`
- L113 · title: `Last matches`
- L115: `WON`
- L115: `TIE`
- L115: `LOST`
- L117: `${m.players} players`
- L117: `vs ${m.opp_name}`
- L117: ` – ${m.opp_score}`
- L118: `Mixed`
- L121: `No matches yet.`
- L123 · label: `Remove or block`
- L125 · label: `Account & sign out`
- L129: `Add to which gang?`
- L133: `You have no gang yet.`
- L134 · label: `Start a new gang`
- L139 · label: `Remove friend`
- L140 · label: `Block`
- L141: `A blocked player cannot add you, find you, put you in a gang or challenge you.`
- L151: `Knockout Cup`

### `app/rapid/room/[cid].tsx`

216 lines · 70 texts on screen

- L19: `Sent`
- L19: `Seen`
- L19: `Joined ✓`
- L19: `Declined`
- L19: `Left`
- L22: `Challenge declined`
- L22: `Nobody took a seat this time.`
- L23: `Time’s up`
- L23: `Nobody joined within 3 minutes.`
- L24: `Challenge closed`
- L24: `This Match Room is no longer open.`
- L25: `Match already started`
- L25: `This match began before you took a seat. Ask for a new link, or play a Quick Match.`
- L79: `Badla lo! 🔥`
- L79: `1 v 1 Challenge`
- L79: `Link Match`
- L79: `Match Room`
- L80: `${shortSubject(room.subject)} · ${room.chapter || "Mixed chapters"}`
- L89: `Cancel challenge`
- L89: `Leave room`
- L92: ` · ${room.cards} cards`
- L97 · label: `Back to the Arena`
- L98: `Starting the match…`
- L103 · label: `Quick Match`
- L103 · sub: `A rival is always ready`
- L104 · label: `Send again`
- L112: `BADLA LO!`
- L112: `${room.host.name} wants revenge!`
- L113: `You lost the last one. Win this and take it back.`
- L113: `They lost the last match to you. Defend your win!`
- L119: `invited you`
- L120: `Take a seat and you two become friends.`
- L124: `WAITING FOR YOUR FRIEND`
- L124: `${room.joined} / ${seats} JOINED`
- L126: `The match starts the moment they accept.`
- L126: `Starts on START, when all 5 seats fill, or when the timer ends.`
- L132: `Anyone with the link can join`
- L133: `They take an open seat and become your friend.`
- L137: `Copied`
- L137: `Copy link`
- L138 · label: `Share on WhatsApp`
- L145: `You`
- L146: `HOST`
- L146: `READY`
- L150: `Open`
- L153: `Players (${invited.filter((p: any) => p.status === "joined").length + 1})`
- L153: `Invited (${invited.length})`
- L154: `Seats fill up as friends tap your link.`
- L154: `Be the first to take a seat!`
- L155: `Level ${p.level}`
- L161 · label: `Not now`
- L162 · label: `Decline`
- L163: `JOIN MATCH`
- L163: `ACCEPT`
- L165 · label: `START`
- L165: `${room.joined} players ready`
- L165: `Waiting for 1 friend to join`
- L166: `You’re in! Waiting for`
- L166: `to start…`
- L167: `You and`
- L167: `are now friends ✓`
- L169: `Cancel`
- L169: `Leave`
- L170: `Invite`
- L170: `Remind`
- L183: `opened the link`
- L183: `took a seat`
- L184 · accessibilityLabel: `${n} ${label}`
- L191: `All your match links: ${s.all_opened} opened · ${s.all_joined} played`
- L191: `Opens count once per phone. Link-preview robots are never counted.`

### `app/rapid/session.tsx`

366 lines · 59 texts on screen

- L42: `No cards answered`
- L42: `What a run!`
- L42: `Sprint complete`
- L44: `Internet chala gaya, par aapke answers phone par rakhe hain. Line aate hi apne aap bhej diye jayenge; coins aur XP tab judenge.`
- L46: `BITSAT`
- L46: `Weak chapter revision`
- L46: `Weak Topic Sprint`
- L46: `Solo Sprint`
- L48: `SESSION SCORE`
- L50: `Answered accuracy`
- L50: `answered)`
- L53 · label: `Correct`
- L54 · label: `Incorrect`
- L57 · label: `Skipped`
- L58 · label: `Timed out`
- L62: `Worth revising (from this session)`
- L64: `Based on just these cards — not a diagnosis of your ability.`
- L67: `Hide review`
- L67: `Review ${missed.length} missed card${missed.length > 1 ? "s" : ""}`
- L77: `⏱ Timed out`
- L77: `↷ Skipped`
- L77: `✗ You chose: ${c.options[m.choice]}`
- L78 · text: `✓ Correct: ${c.options[c.answer]}`
- L83 · label: `Repeat missed as a fresh session`
- L84 · label: `Start another session`
- L85 · label: `Done`
- L106: `This practice is archived. Return to JEE Main Rapid Fire.`
- L150 · exam: `JEE`
- L150: `Physics`
- L187: ` Your answers are kept — tap Retry.`
- L264 · rotate: `${x.value / 25}deg`
- L273 · accessibilityLabel: `Exit session`
- L277: `Weak Topic · ${done ? (done.label?.split(" · ")[1] || "your weak subtopics") : card.topic || card.chapter}`
- L277: `${examLabel} · ${card.subject} · ${done ? (done.chapter || "Mixed chapters") : card.chapter}`
- L277: `Rapid Fire`
- L280: `${i + 1} / ${cards.length}`
- L280: `Card ${i + 1} of ${cards.length}`
- L283: `Session complete`
- L283: `Loading cards…`
- L289 · width: `${(100 * i) / cards.length}%`
- L298: `No weak subtopics yet`
- L298: `No missed cards waiting`
- L298: `No reviewed cards here yet`
- L298: `Play a few sprints or matches first. The subtopics you keep missing will build your Weak Topic Sprint.`
- L298: `These cards may already be cleared or retired. Return to the arena for your latest revision list.`
- L298: `Only short formula and concept cards appear in Rapid Fire. Try mixed mode or another chapter.`
- L298 · label: `Back to arena`
- L318 · accessibilityLabel: `${o}${show && isAns ? ", correct answer" : show && picked ? ", your choice, incorrect" : ""}`
- L329: `✓ Correct`
- L329: `✗ Incorrect`
- L337 · label: `Skip`
- L338: `Finish`
- L338: `Next`
- L340: `Tap an option to lock it · swipe right for next · swipe left to skip`
- L345: `Leave this session?`
- L346: `Finish now to save your answers. Unanswered cards are recorded as skipped, not incorrect.`
- L347 · label: `Finish & see summary`
- L348 · label: `Leave without saving`
- L349 · label: `Keep going`

### `app/rapid/squads.tsx`

109 lines · 26 texts on screen

- L20 · 2: `${gemColors.gold}33`
- L20 · 3: `${gemColors.blue}33`
- L20 · 4: `${gemColors.kohinoor}26`
- L24: `Dancing for you ✓`
- L24: `Bought with diamonds`
- L24: `Opened by ${s.wins} cup win${s.wins === 1 ? "" : "s"}`
- L25: `Win ${s.need} more cup${s.need === 1 ? "" : "s"} to open${s.gems ? ", or buy it now" : ""}`
- L35: `LEVEL`
- L42 · label: `Preview`
- L44: `IN USE ✓`
- L45 · label: `USE`
- L69 · title: `Cheer Squads`
- L69 · sub: `More cup wins, a more glamorous squad`
- L72: `YOU HAVE WON`
- L72: `CUP`
- L72: `S`
- L74: `Cup champions and runners-up win diamonds. Cup Night pays the most.`
- L80: `Champion`
- L83: `· UNLOCK EARLY`
- L85: `Skip the`
- L85: `cup win`
- L85: `still needed. They dance for every crown you win from today.`
- L86: `· You have`
- L88: `Uses diamonds won in Knockout Cups and Phoenix streaks. No real money is charged. Cup wins still open every squad for free.`
- L90 · label: `UNLOCK WITH DIAMONDS`
- L91 · label: `Not now`

### `app/rapid/vault.tsx`

52 lines · 7 texts on screen

> Diamond Vault: every diamond won with a Phoenix streak, and the longest streak so far.

- L17 · title: `Diamond Vault`
- L17 · sub: `Won with Phoenix streaks`
- L24: `DIAMONDS`
- L25: `Longest Phoenix streak:`
- L34: `Diamond`
- L35: `correct in a row`
- L41: `Answer in a row inside one match to light the Phoenix. A wrong card, a skip or a time-out restarts the streak, and the same diamond can be won again. Leaving a match loses its diamonds.`

### `app/rapid/watch/[did].tsx`

154 lines · 25 texts on screen

- L27 · width: `${Math.min(1, p.answered / total) * 100}%`
- L36: `Practice rival`
- L36: `Level ${p.level}`
- L40: `Left the match`
- L40: `Finished`
- L40: `${p.answered}/${total} cards`
- L76 · label: `Back`
- L81: `${d.teams[d.winner_team].name} win the war!`
- L81: `The gangs are level`
- L81: `It’s a tie!`
- L81: `${winner?.name || "Winner"} wins!`
- L81: `Starts in ${startsIn}s`
- L81: `LIVE NOW`
- L82: `cards`
- L92: `best`
- L92: `of`
- L92: `count`
- L97: `VS`
- L113: `You are watching. Questions stay hidden so nobody can help from outside.`
- L119 · label: `Stop watching`
- L121: `Cup match`
- L121: `Gang War`
- L121: `Live match`
- L122: `Spectator mode`
- L127 · label: `Back to the bracket`

## Rapid Fire's parts (src/rapid)

### `src/rapid/AllIndiaCard.tsx`

83 lines · 18 texts on screen

> The All India Rapid trophy (original artwork: a golden globe with India lit up, held by two flames).

> The All India Rapid card: one big square on the lobby. The whole card is the button (straight to the questions).
> Five living scenes in one fire world; the story on it (players today, your rank, today's #1, the countdown) is the same in each.

- L25 · title: `All India Rapid`
- L25 · line: `Today’s ${DAILY_CARDS} PCM cards are ready`
- L25 · cta: `PLAY NOW`
- L26: `Done for today`
- L26 · line: `${you.correct}/${total} · ${grouped(d.players)} played today`
- L26 · cta: `SEE ALL INDIA BOARD`
- L27 · title: `Your round is on`
- L27 · line: `Card ${(you.i || 0) + 1} of ${total} · the clock is running`
- L27 · cta: `CONTINUE`
- L28 · title: `Play for #1 in India`
- L28 · line: ``${total} PCM cards · ${d.seconds} s each · ${d.players ? `${grouped(d.players)} played` : "be the first!"}``
- L44: `Today’s #1: ${d.top[0].you ? "You" : d.top[0].name} · ${d.top[0].correct}/${d.total}`
- L45: `Yesterday’s champion: ${d.yesterday[0].you ? "You" : d.yesterday[0].name} · ${d.yesterday[0].correct}/${d.total}`
- L45: `Physics · Chemistry · Maths · same ${d?.total || DAILY_CARDS} for all India`
- L47 · accessibilityLabel: `All India Rapid. ${c.title}. ${c.line}. ${c.cta}`
- L53: `LIVE · ${grouped(d.players)}`
- L53: `LIVE`
- L58: `ALL INDIA RAPID FIRE · TODAY`

### `src/rapid/ArenaBar.tsx`

72 lines · 7 texts on screen

> The arena's own bottom bar: Home, Trophy, Arena (raised Phoenix Diamond), Gang, Store.

- L21 · label: `Home`
- L21 · label: `Trophy`
- L21 · label: `Arena`
- L22 · label: `Gang`
- L22 · label: `Store`
- L32 · rotate: `${Math.max(0, lift.value - 1) * -18}deg`
- L58 · label: `Sign in`

### `src/rapid/ArenaWait.tsx`

55 lines · 5 texts on screen

> The server answers "arena_busy" when it is packed: matches already being played go first, new ones wait a few seconds.

> Waits out a packed arena and tries again by itself (same request id, so a retry can never open two matches).
> `hold(e)` returns true when the error was a packed arena and the wait has started.

- L43: `The arena is packed!`
- L44: `Getting you a seat in`
- L44: `s…`
- L45: `Thousands of students are playing right now. Your match starts by itself, no need to tap.`
- L46 · label: `Back to the Arena`

### `src/rapid/Art.tsx`

120 lines · 10 texts on screen

> Original arena artwork, bundled with the app (made once with tools/make_arena_art.py). Each picture carries its own glow.

> Gentle life for artwork: a slow float, or a breathing pulse. Still when Reduce Motion is on.

- L24 · red: `Red`
- L24 · blue: `Blue`
- L24 · emerald: `Emerald`
- L24 · gold: `Gold`
- L24 · kohinoor: `Kohinoor`
- L62 · rotate: `${-2 + 4 * t.value}deg`
- L64 · rotate: `${t.value * 10}deg`
- L106 · rotate: `${58 * (1 - open.value) + (beat.value - 0.5) * 7}deg`
- L107 · rotate: `${-58 * (1 - open.value) - (beat.value - 0.5) * 7}deg`
- L116: `${testID}-gem`

### `src/rapid/BadlaStrip.tsx`

56 lines · 7 texts on screen

> "Badla pending": friends who beat you in your latest 1 v 1s. One tap picks the battleground and sends the revenge
> challenge. A friend leaves the strip when you win one back, or after 5 losses in a row. Hidden when you owe nobody.

- L26 · title: `Badla pending (${items.length})`
- L29 · accessibilityLabel: `Badla pending against ${f.name}. You lost ${f.streak} in a row. Take your revenge`
- L31: `BADLA PENDING`
- L34: `Lost`
- L34: `in a row`
- L37: `SENDING…`
- L37: `BADLA LO`

### `src/rapid/BattleVictory.tsx`

85 lines · 4 texts on screen

> Battleground Victory (top 100 in India): the riders charge in across the burning ridge, the lead rider holding the

> golden cup high, the student's own battleground raging behind. Drawn on a 360 × 240 stage, scaled to the width.

- L36 · d: `M${c} ${c} L${c + Math.cos(a - 0.1) * c} ${c + Math.sin(a - 0.1) * c} L${c + Math.cos(a + 0.1) * c} ${c + Math.sin(a + 0.1) * c} Z`
- L52 · accessibilityLabel: `Battleground victory. Top 100 in India, rank ${rank}`
- L62 · fill: `url(#bvGlow)`
- L71: `TOP 100 · ALL INDIA`

### `src/rapid/CardClock.tsx`

33 lines · 0 texts on screen

> The countdown ring of one card. It keeps its own seconds, so a tick redraws only the ring and never the whole card
> (a full redraw every second made taps and swipes stutter on slower phones). Mount it with `key` = the card, so a new
> card starts a fresh ring. `startedAt` is the screen's own clock for the card (read at every tick, never copied).
> `onExpire` is called when the time is up; return `false` to be asked again 100 ms later (a retry that must wait).

### `src/rapid/CardCount.tsx`

43 lines · 6 texts on screen

> Rule R2: 30, 50 or 100 cards a round, one shared choice (lobby + battleground sheet).
> With `available`, a pill the picks cannot fill is dimmed and a note says what will really be dealt.

- L15 · accessibilityLabel: `Cards in a round`
- L16: `CARDS`
- L21 · accessibilityLabel: `${n} cards, about ${roundLength(n)}${short ? ", this pick needs more cards" : ""}`
- L24: `need more`
- L29: `${available} cards in this pick · this round will be ${fit}`
- L29: `${available} cards in this pick · add a chapter to play`

### `src/rapid/ChallengeBanner.tsx`

65 lines · 7 texts on screen

> Incoming challenge with Accept / Decline and the time left. `floating` pins it under the status bar (Home and inner arena screens).

- L49: `${c.gang.name} · ${c.from.name}’s gang challenge`
- L49: `${c.from.name} challenged you`
- L50: ` · ${c.chapter}`
- L50: ` · ${c.joined}/${c.seats} joined`
- L50: `left`
- L54 · label: `Decline`
- L55 · label: `ACCEPT`

### `src/rapid/ChampionsWall.tsx`

118 lines · 13 texts on screen

> One champion on the wall: their crown over their face, the cup they won, and the Cheer button.

> Champions Wall in the lobby: the last Cup Night's champions, from the moment they are crowned until the next night's
> doors open. The one with the most crowns gets the golden spotlight. Cheer one and their cheer squad dances in their trophy cabinet.

- L24: `You!`
- L25: `Cup`
- L26 · label: `CHEER`
- L41 · rotate: `${t.value * 360}deg`
- L45 · d: `M${c} ${c} L${c + Math.cos(a - 0.11) * c} ${c + Math.sin(a - 0.11) * c} L${c + Math.cos(a + 0.11) * c} ${c + Math.sin(a + 0.11) * c} Z`
- L63: `★ TOP CHAMPION ★`
- L65: `crown`
- L65: `· Cup`
- L68 · label: `CHEER THE TOP CHAMPION`
- L89: `CHAMPIONS WALL · CUP NIGHT`
- L90: `Tonight’s champions`
- L90: `Last night’s champions`
- L98: `Tap Cheer and their cheer squad dances in the trophy cabinet. Next Cup Night at`

### `src/rapid/CheerBanner.tsx`

148 lines · 17 texts on screen

> The stadium banner the cheer squad carries: satin cloth with a glossy top, metallic trim, sporty corner stripes,

> CONGRATULATIONS! in leaning metallic foil, a light glint that crosses it, glitter that keeps catching the light,

> a gold fringe that sways and a halo that pulses on every count. Colours per squad level live in theme `cheer`.

> A gold pole with a spear tip; the holder grips it at the bottom.

- L14: `CONGRATULATIONS!`
- L17: `M12 0 C12.8 7 17 11.2 24 12 C17 12.8 12.8 17 12 24 C11.2 17 7 12.8 0 12 C7 11.2 11.2 7 12 0 Z`
- L28: `M${CUT + i} ${i} H${w - CUT - i} L${w - i} ${CUT + i} V${h - CUT - i} L${w - CUT - i} ${h - i} H${CUT + i} L${i} ${h - CUT - i} V${CUT + i} Z`
- L44 · rotate: `${s * 120}deg`
- L54 · skewX: `${Math.sin(wave.value * Math.PI * 2) * 9}deg`
- L55 · transformOrigin: `top center`
- L68 · d: `M8 0 L14 13 L8 22 L2 13 Z`
- L68 · d: `M8 3 L11 13 L8 18 Z`
- L89 · fill: `url(#halo${L})`
- L102 · clipPath: `url(#clip${L})`
- L103 · fill: `url(#cloth${L})`
- L104 · fill: `url(#satin${L})`
- L106 · fill: `url(#gloss${L})`
- L110 · stroke: `url(#trim${L})`
- L119 · gradientUnits: `userSpaceOnUse`
- L120 · transform: `skewX(-12)`
- L123 · fill: `url(#foil${L})`

### `src/rapid/CheerSquad.tsx`

188 lines · 15 texts on screen

> A dancer running the routine: the pose of each count, a hop, a squash on landing, a sway, and (lead only) full turns.

- L51 · rotate: `${Math.sin(k * Math.PI) * 3 * dir * (n % 2 ? 1 : -1)}deg`
- L86 · rotate: `${Math.sin((clock.value + phase) * Math.PI * 2) * 26}deg`
- L87: `cone${Math.round(phase * 100)}`
- L88 · transformOrigin: `top center`
- L91 · d: `M${BEAM_W / 2 - 10} 0 L${BEAM_W / 2 + 10} 0 L${BEAM_W} ${height} L0 ${height} Z`
- L136 · rotate: `${tilt + Math.sin(wave.value * Math.PI * 2) * 0.8}deg`
- L146: `LEVEL`
- L146: `Rookie Squad`
- L165: `The`
- L165: `is dancing for`
- L165: `${crown.won} cups won and counting.`
- L165: `A Knockout Cup champion.`
- L167 · label: `CHEER AGAIN`
- L167 · sub: `Louder this time!`
- L168 · label: `Continue`

### `src/rapid/CrownArt.tsx`

38 lines · 3 texts on screen

> A jewelled royal crown, gold or silver, drawn so it stays sharp at any size.

- L18 · d: `M30 132 L14 50 L66 96 L82 40 L110 88 L138 40 L154 96 L206 50 L190 132 Z`
- L19 · d: `M40 124 L30 70 L68 104 L84 60 L110 100 L136 60 L152 104 L190 70 L182 124 Z`
- L22 · d: `M110 34 L110 86`

### `src/rapid/CrownCelebration.tsx`

122 lines · 22 texts on screen

> Golden rays that slowly turn behind the crown.

> Every Knockout Cup a player wins: the crown drops from the sky onto a turning sunburst, confetti rains, and the
> player sees their crown count grow. Gold rays when real players were beaten, silver when the cup was against
> practice rivals. Scrolls on short phones so the buttons are always reachable.

- L20 · viewBox: `${-r} ${-r} ${size} ${size}`
- L21 · gradientUnits: `userSpaceOnUse`
- L22 · transform: `rotate(${i * 22.5})`
- L31 · kicker: `FIRST CROWN`
- L31 · title: `You are a Cup Champion!`
- L32: `You beat real players. Your gold crown now shines next to your name everywhere.`
- L32: `Your silver crown now sits next to your name. Win a cup against real players to turn it gold.`
- L33 · kicker: `CROWN #${no}`
- L33 · title: `Champion again!`
- L34: `Cup number ${no} is yours, won against real players. Your crown count just went up.`
- L34: `Cup number ${no} is yours. Your gold crown shows every title you win.`
- L34: `Cup number ${no} is yours. Win one against real players to turn your crown gold.`
- L70 · rotate: `${interpolate(drop.value, [0, 1], [-28, 0])}deg`
- L72 · rotate: `${reduced ? 0 : spin.value}deg`
- L90: `GOLD CROWN`
- L90: `SILVER CROWN`
- L90: `CUP`
- L90: `S`
- L94 · label: `SEE MY CROWN`
- L94 · sub: `On your profile`
- L95 · label: `Share on WhatsApp`
- L96 · label: `Continue`

### `src/rapid/CrownShare.tsx`

83 lines · 21 texts on screen

> Share the crown: a preview of the card, then its photo with the message (Android build: straight into WhatsApp;
> iPhone: the share sheet; see src/shareCard.ts). The web preview sends the message.

- L26: `JEELIVE.AI · RAPID FIRE`
- L28: `CUP CHAMPION`
- L32: `${s.crown.won} CUP${s.crown.won === 1 ? "" : "S"} WON`
- L32: `FIRST CROWN`
- L32: `CROWN #${s.no}`
- L32: `GOLD`
- L32: `SILVER`
- L34: `Latest title · ${s.label}`
- L34: `${s.night ? "Cup Night" : "Knockout Cup"} · ${s.size} players · ${s.label}`
- L36: `Think you’re faster? Beat me!`
- L37: `FRIEND CODE`
- L51: `👑 I'm a ${s.crown.won}× Knockout Cup champion on JEELIVE.AI Rapid Fire!\nLatest title: ${s.label}. Think you’re faster? Beat me!`
- L52: `👑 I just won my ${s.no === 1 ? "first" : ordinal(s.no)} ${s.night ? "Cup Night" : "Knockout Cup"} on JEELIVE.AI Rapid Fire!\n${s.size} players · ${s.label}. Think you’re faster? Beat me!`
- L53: ``${code ? `\nMy Friend Code: ${prettyCode(code)}` : ""}\nhttps://jeelive.ai``
- L56 · filename: `JEELIVE-Crown.png`
- L57 · setNote(): `Sharing could not open. Try again, or send the message only.`
- L64 · label: `SEND ON WHATSAPP`
- L64: `Sends the message`
- L64: `Your crown card + message`
- L66 · label: `Message only`
- L67 · label: `Back`

### `src/rapid/CupNight.tsx`

101 lines · 21 texts on screen

> The Colosseum stands, packed and roaring: the backdrop of Cup Night.

> The server's clock, ticking every second (the phone's clock may be off).

- L45: `DAILY · ${n.time_label.toUpperCase()}`
- L45: `Doors open in ${countdown(l)} · ${n.doors_label}`
- L45: `SEE`
- L46: `DOORS ARE OPEN`
- L46: `Starts in ${countdown(l)} · ${n.count} in`
- L46: `JOIN`
- L47: `YOU’RE IN ✓`
- L47: `OPEN`
- L48: `${n.time_label.toUpperCase()} · THE DRAW`
- L48: `Drawing tonight’s cups…`
- L49: `YOUR CUP IS ON`
- L49: `Your match is waiting. Go!`
- L49: `PLAY`
- L50: `LIVE NOW`
- L50: `${n.cups.length} cup${n.cups.length === 1 ? "" : "s"} · ${n.count} students`
- L50: `WATCH`
- L51: `CHAMPIONS CROWNED`
- L51: `DAILY CUP`
- L51: `Next one in ${countdown(l)}`
- L78 · accessibilityLabel: `Cup Night. ${kicker}. ${line}`
- L85: `Cup Night`

### `src/rapid/CupShowcase.tsx`

113 lines · 35 texts on screen

> Cup Champion showcase on a profile: every Knockout Cup won (wins against real players counted apart), cups played,
> and the last five titles. Your own profile gets a button to go and win (or defend) the crown.

- L31: `players ·`
- L31: `Open`
- L31: `Friends`
- L34: `BEAT ${rivals} REAL`
- L34: `PRACTICE`
- L48 · title: `Trophy Cabinet`
- L54: `KNOCKOUT CUPS`
- L60: `${cups.real} won against real players`
- L60: `Won against practice rivals so far`
- L62: `No crown yet`
- L63: `Win a Knockout Cup and the crown sits next to your name everywhere.`
- L63: `${name} has not won a cup yet.`
- L68 · label: `CUPS WON`
- L69 · label: `VS REAL PLAYERS`
- L70 · label: `CUPS PLAYED`
- L71 · label: `WIN %`
- L74: `LATEST TITLES`
- L80: `CHEER SQUAD`
- L80: ` · LEVEL ${squad.level}`
- L81: `Rookie Squad`
- L82: `More cup wins open a more glamorous squad.`
- L82: `Win your first cup and they dance for you.`
- L84 · label: `Squads`
- L86 · label: `Cheer squad`
- L86: `Watch them dance for your crown`
- L86: `Cheer for ${name}`
- L87 · label: `Share my crown`
- L87 · sub: `Your crown card on WhatsApp`
- L88: `DEFEND YOUR CROWN`
- L88: `PLAY A KNOCKOUT CUP`
- L88 · sub: `4 · 8 · 16 players`
- L90: `beat real players`
- L91: `practice cups`
- L94: `Challenge`
- L94: `in a Friends Cup and see who takes the crown.`

### `src/rapid/DailyMisses.tsx`

98 lines · 21 texts on screen

> The Misfires tab of the All India Rapid result: the cards of this round that were not answered right, each with the

> answer given, the right answer and the explanation. The server is asked only when the tab is first opened, and it

> sends only cards the student was shown: cards never reached stay sealed (all of India plays the same cards today).

- L16: `Wrong`
- L16: `Timed out`
- L16: `Skipped`
- L19: `${n} card${n === 1 ? "" : "s"}`
- L25: `CARD`
- L31 · text: `You chose: ${c.options[c.choice]}`
- L32 · text: `Correct: ${c.options[c.answer]}`
- L52: `No misfires. Flawless!`
- L53: `Every card right today.`
- L62: `Misfires`
- L64: `Could not get your cards`
- L64: `Getting your cards…`
- L65: `${wrong} wrong`
- L65: `${timed} timed out`
- L65: `${skipped} skipped`
- L65: `Nothing to show here`
- L73 · accessibilityLabel: `${s.name ? short(s.name) : "All subjects"}, ${cards(s.n)}`
- L74: `All`
- L81: `you did not reach`
- L81: `not shown. All of India plays the same cards today, so their answers stay sealed.`
- L82: `Wrong and timed-out cards are also kept in Revision cards in the lobby. Get one right there to clear it.`

### `src/rapid/DailyParts.tsx`

102 lines · 20 texts on screen

> Today's All India board: rank, player, cards right and the time taken (the tie-break).

- L29: `All India board · today`
- L33: `Level`
- L36: `Nobody on today’s board yet.`
- L37: `Most cards right wins; on a tie, the faster total time. Practice, not exam ranks.`
- L58: `Result`
- L58: `Misfires · ${result.total - result.correct}`
- L69: `ALL INDIA RAPID FIRE ·`
- L70: `Round complete`
- L71: `of`
- L71: `player`
- L71: `today`
- L73: `cards right`
- L74: `total time`
- L76 · label: `SHARE MY RANK`
- L76 · sub: `Champion card for WhatsApp`
- L77: `Top 10 in India!`
- L77: `Top 100 in India!`
- L77: `All India round done`
- L79: `new PCM cards at midnight. Same cards for everyone, one try.`
- L82 · label: `BACK TO RAPID FIRE`

### `src/rapid/DailyPopup.tsx`

34 lines · 7 texts on screen

> Opening Rapid Fire: today's All India round first. ENTER goes straight to the cards, EXIT stays on the Rapid Fire home.

- L17 · accessibilityLabel: `Close`
- L18: `TODAY’S BIG MATCH`
- L19: `Finish what you started!`
- L19: `All India Rapid is live!`
- L22 · label: `EXIT`
- L23: `CONTINUE`
- L23: `ENTER`

### `src/rapid/DailyScenes.tsx`

250 lines · 14 texts on screen

> The five All India card scenes share one world (the student's pick): a dark ridge against blazing red smoke, the

> student's own battleground (riders in the smoke) on the horizon, black silhouettes in front and embers rising. Every scene is drawn on a 360 × 360 stage, then scaled to the card.

> Motion is CSS animation (UI thread on phones, plain CSS on the web); with Reduce Motion each scene rests in its best pose.

- L46 · fill: `url(#aiFlare)`
- L76 · d: `M110 15 C80 1 34 5 0 15 C34 25 80 29 110 15 Z`
- L76 · fill: `url(#aiFlame)`
- L77 · d: `M110 15 C92 9 70 10 58 15 C70 20 92 21 110 15 Z`
- L93 · d: `M${c} ${c} L${c + Math.cos(a - 0.09) * c} ${c + Math.sin(a - 0.09) * c} L${c + Math.cos(a + 0.09) * c} ${c + Math.sin(a + 0.09) * c} Z`
- L102 · fill: `url(#aiCupGlow)`
- L121: `${70 + Math.cos(a) * r} ${70 + Math.sin(a) * r}`
- L137 · d: `M${BURST} Z`
- L137 · fill: `url(#aiBurst)`
- L140: `VS`
- L178 · fill: `url(#aiTarget)`
- L187 · d: `M2 2 L20 8 L2 14 L9 8 Z`
- L189 · d: `M70 3 L${ARROW} 8 L70 13 Z`
- L199 · fill: `url(#aiTrail)`

### `src/rapid/DailyShare.tsx`

86 lines · 20 texts on screen

> Champion Share Card: today's All India rank and score in the fire world (the student's battleground under the cup).

> Share today's All India result: a preview of the card, then its photo with the message (Android build: straight into
> WhatsApp; iPhone: the share sheet; see src/shareCard.ts). The web preview sends the message.

- L27: `JEELIVE.AI · ALL INDIA RAPID FIRE`
- L29: `ROUND DONE`
- L30: `of`
- L30: `player`
- L32: `cards right`
- L33: `total time`
- L37: `Same`
- L37: `PCM cards for every JEE student. Beat me!`
- L38: `FRIEND CODE`
- L50: `Me`
- L53: ``🔥 ${result.rank ? `I'm #${grouped(result.rank)} in India` : "I finished"} in today's JEELIVE.AI All India Rapid Fire!\n``
- L54: `${result.correct}/${result.total} cards right in ${secs(result.ms)} · ${grouped(result.players)} player${result.players === 1 ? "" : "s"} today.\n`
- L55: ``Same ${result.total} PCM cards for every JEE student. Can you beat me?${code ? `\nMy Friend Code: ${prettyCode(code)}` : ""}\nhttps://jeelive.ai``
- L58 · filename: `JEELIVE-All-India.png`
- L59 · setNote(): `Sharing could not open. Try again, or send the message only.`
- L66 · label: `SEND ON WHATSAPP`
- L66: `Sends the message`
- L66: `Your rank card + message`
- L68 · label: `Message only`
- L69 · label: `Back`

### `src/rapid/Diagram.tsx`

11 lines · 1 texts on screen

- L10: `This diagram cannot be displayed. Please exit and choose another round.`

### `src/rapid/FriendCodeBox.tsx`

78 lines · 13 texts on screen

> Friends are made only with a Friend Code: yours to share, and a box for a friend's. One add makes both of you friends.

- L47: `YOUR FRIEND CODE`
- L49: `Could not load. Tap to retry.`
- L51: `Friend Code copied`
- L51: `Copy your Friend Code`
- L53 · accessibilityLabel: `Share your Friend Code on WhatsApp`
- L58 · accessibilityLabel: `Enter a friend’s Friend Code`
- L58 · placeholder: `Enter a friend’s code`
- L60 · label: `Clear code`
- L63 · sub: `Level ${found.level} · ${seenText(found)}`
- L64: `That’s you`
- L65: `Friends ✓`
- L66 · label: `Add`
- L67: `Share your Friend Code or enter a friend’s, and you both become friends at once. Players who join your match link become friends too.`

### `src/rapid/FriendFeed.tsx`

56 lines · 12 texts on screen

> Friend activity: the wins, win runs, rare diamonds, level-ups and trophies of the players you added, from the last 7 days.

- L18: `won a Gang Battle for ${d.team}, ${d.mine}–${d.theirs} against ${d.vs}`
- L18: `beat ${d.vs} ${d.mine}–${d.theirs}`
- L18: `won a ${d.players}-player match with ${d.mine} correct`
- L19: `won ${d.n} matches in a row`
- L20: `won ${/^[AEIOU]/.test(gem) ? "an" : "a"} ${gem} diamond`
- L21: `reached Level ${d.level}`
- L22: `earned the ${d.title} trophy`
- L35 · title: `Friend activity`
- L35: `Show less`
- L35: `See all (${items.length})`
- L39 · accessibilityLabel: `${e.from.name} ${story(e)}. Open profile`
- L48: `Quiet for now. Your friends’ wins, streaks and diamonds show up here.`

### `src/rapid/GangTab.tsx`

115 lines · 21 texts on screen

> Gang tab. A Rapid Fire guest (src/guestMode.ts) sees what signing in brings; a student their gangs and friends.

- L44: `Gang & Friends`
- L52: `${n.from.name} added you to ${n.gang.name}`
- L52: `${n.from.name} joined your match link. You are friends now!`
- L52: `${n.from.name} added you with your Friend Code. You are friends now!`
- L56 · label: `Leave`
- L57 · label: `View gang`
- L59 · label: `OK`
- L60 · label: `Challenge`
- L66 · accessibilityLabel: `New gang`
- L69 · accessibilityLabel: `Challenge several friends`
- L72 · accessibilityLabel: `Send your Friend Code on WhatsApp`
- L73: `Invite`
- L79 · title: ``My gangs${myGangs.length ? ` (${myGangs.length})` : ""}``
- L82 · accessibilityLabel: `Open ${g.name}`
- L86: `member`
- L86: `online`
- L91: `No gang yet. Start one and challenge everybody in one tap!`
- L94 · title: ``Friends${mine.length ? ` (${mine.length})` : ""}``
- L96 · sub: `Level ${f.level} · ${seenText(f)}`
- L97 · accessibilityLabel: `Challenge ${f.name}`
- L99: `No friends yet. Send your Friend Code on WhatsApp, or enter a friend’s code above.`

### `src/rapid/GetTheApp.tsx`

87 lines · 16 texts on screen

> The browser copy of Rapid Fire (src/arenaMode.ts) began for one person: a friend who opened a match link without

> the app (owner, 28 Nov 2026: "Rapid Fire is just an app thing… browser version bas friends without app ko link ke

> liye hai"). At the very end of the result, one big card takes that friend to the app, in their own phone's store

> ("app download krne ka just at the end with result bda card me… ekdum app jaisa"). Never shown in the app itself.

> The store addresses come from the app's server (GET /api/app/switches "stores"), so the iPhone one can be added

> the day the iPhone app is in the App Store, without building this copy again.

> Since 6 Dec 2026 jeelive.ai sends iPhone, iPad and laptop students here to play (website's v8 list; owner's choice):

> - Android, and iPhone/iPad once the App Store link is set: the store card above, as before;

> - iPhone/iPad without it, and desktop/laptop: no download button, the website's own words instead; desktop/laptop

> also get "Back to jeelive.ai" (iPhone/iPad will get the App Store instead).

- L21: `All India battle every day, with its leaderboard`
- L21: `Gangs, Cups and Match Rooms with friends`
- L21: `Coins, diamonds and your daily streak`
- L23: `JEELIVE.AI app abhi sirf Android par hai.`
- L23: `Rapid Fire aur baaki sab yahin website par chalta hai.`
- L44: `YOU PLAYED IN THE BROWSER`
- L45: `PLAY IN THE APP`
- L46: `The full Rapid Fire lives in the JEELIVE.AI app. Free.`
- L53 · label: `GOOGLE PLAY`
- L53 · sub: `Get the app · Android phones`
- L54 · label: `APP STORE`
- L54 · sub: `Get the app · iPhone and iPad`
- L55: `The app link is on its way. Till then, play right here.`
- L66: `YOU PLAYED ON JEELIVE.AI`
- L67: `KEEP PLAYING HERE`
- L71 · label: `BACK TO JEELIVE.AI`

### `src/rapid/Glitter.tsx`

76 lines · 15 texts on screen

> The glittering border of every Rapid Fire card: a ring of colours running round the edge, with little stars that

> sparkle here and there. CSS animations run on the UI thread (and as plain CSS on the web), so many cards stay smooth.

- L19: `M12 0 C12.8 7 17 11.2 24 12 C17 12.8 12.8 17 12 24 C11.2 17 7 12.8 0 12 C7 11.2 11.2 7 12 0 Z`
- L25: `marginTop`
- L25: `marginBottom`
- L25: `marginLeft`
- L25: `marginRight`
- L25: `marginHorizontal`
- L25: `marginVertical`
- L25: `flexGrow`
- L25: `flexShrink`
- L25: `flexBasis`
- L26: `alignSelf`
- L26: `minWidth`
- L26: `maxWidth`
- L26: `zIndex`
- L26: `aspectRatio`

### `src/rapid/GuestDoor.tsx`

46 lines · 8 texts on screen

> A guest (src/guestMode.ts) plays all of Rapid Fire except what needs an account: friends, gangs and a name of its

> own. Signing in or up is offered, never forced, and is a fresh start: the guest's games stay with its Guest number.

> In place of friends and gangs, for a guest: what signing in brings, and the way there.

- L20: `Gang & Friends`
- L25: `Friends, gangs aur apna naam sign in karke milte hain. Rapid Fire ke saare games aap abhi bhi khel sakte ho.`
- L26 · label: `SIGN IN`
- L27 · label: `Create account`
- L36: `Sign up to put your own name on the leaderboard`
- L37: `Abhi aap`
- L37: `ho. Sign up karne par aapka apna naya account shuru hota hai.`
- L38 · label: `SIGN UP`

### `src/rapid/HeadToHead.tsx`

112 lines · 22 texts on screen

> "Badla lo": you lost a 1 v 1 and want it back. First choose the battleground again (the lost match's subjects and
> chapters are ready to keep or change), then the challenge goes to the same opponent. Render `sheet` next to the button.

- L16: `WON`
- L16: `TIE`
- L16: `LOST`
- L25 · useCached(): `rf.catalog.JEE.portrait`
- L41 · title: `Badla lo! 🔥`
- L41 · hint: ``Pick the battleground${ask?.name ? `, then ${ask.name} gets your challenge` : ""}``
- L41 · action: `SEND BADLA`
- L53 · label: `BADLA LO`
- L53 · sub: `Rematch ${name} · choose the battleground`
- L57: `Recent form`
- L63 · accessibilityLabel: `${verdict(m)} ${m.you} to ${m.them}. Open match review`
- L67: `Mixed`
- L70 · label: `Badla lo`
- L73: `1 v 1 matches only · newest first · last 30`
- L84: `HEAD TO HEAD`
- L85: `You`
- L86: `${h2h.played} match${h2h.played === 1 ? "" : "es"} played, 1 v 1 only`
- L86: `No 1 v 1 match yet`
- L87: `See every match ›`
- L91 · accessibilityLabel: `Head to head with ${name}. See every match`
- L92 · sub: `${name} won the last one. Take it back!`
- L96: `You vs`

### `src/rapid/Leagues.tsx`

113 lines · 31 texts on screen

> One ranked row: medal, face, name, and the number that ranks it.

- L19: `${d}d ${h}h`
- L19: `${h}h ${Math.floor((s % 3600) / 60)}m`
- L24 · accessibilityLabel: `Rank ${row.rank}, ${row.name}${crownText(row.crown)}, ${value}`
- L55: `FRIENDS LEAGUE ·`
- L56: `Race your friends`
- L57: `Resets in`
- L57: `· top 3 win`
- L57: `coins`
- L61: `LAST WEEK’S PODIUM`
- L64: `You`
- L65: `XP`
- L67 · label: `COLLECT ${d.last.prize} COINS`
- L67 · sub: `You finished ${d.last.rank === 1 ? "1st" : d.last.rank === 2 ? "2nd" : "3rd"}!`
- L68: `Prize collected ✓`
- L69: `coins added!`
- L72: `This week`
- L72: `All time`
- L74: `Your league is just you for now. Add friends with their Friend Code and race them every week.`
- L75 · label: `Add friends`
- L76 · value: `${r.xp} XP`
- L76 · sub: `Level ${r.level} · ${r.wins} win${r.wins === 1 ? "" : "s"}`
- L77: `Weekly XP from every sprint and match. Practice only, not exam ranks.`
- L93: `GANG WAR · TOP`
- L94: `Gang War legends`
- L95: `You: #${d.you.rank} · ${d.you.score} points in ${d.you.matches} war${d.you.matches === 1 ? "" : "s"}`
- L95: `Fight a Gang War to get on this board`
- L98 · value: `${r.score} pts`
- L98 · sub: `${r.matches} war${r.matches === 1 ? "" : "s"} · ${r.wins} won`
- L99: `No Gang War yet. Open your gang and press GANG WAR to battle another gang!`
- L100 · label: `Open my gangs`
- L101: `Points = correct answers scored for your gang in Gang vs Gang battles.`

### `src/rapid/LiveStrip.tsx`

48 lines · 9 texts on screen

> "Live now": matches your friends and gang mates are playing this minute. One tap to watch. Hidden when nobody is playing.

- L23 · title: `Live now (${items.length})`
- L27 · accessibilityLabel: `Watch ${m.teams ? m.teams.join(" vs ") : m.players.map((p) => p.name).join(" vs ")}`
- L28: `LIVE`
- L28: `STARTING`
- L28: `· CUP`
- L31: `${m.players.length}P`
- L31: `${a?.score ?? 0}–${b?.score ?? 0}`
- L34: `${a?.name} vs ${b?.name}`
- L35: `· Watch`

### `src/rapid/LobbyTab.tsx`

270 lines · 50 texts on screen

> Arena tab: a game lobby with a stage, three mode tiles, your gang and friends, and one big PLAY button.

- L45: `${label}, ${badge}`
- L53 · accessibilityLabel: `${label}. ${sub}`
- L96 · useCached(): `rf.catalog.JEE.portrait`
- L98: `u.${uid}.revision.JEE`
- L110 · exam: `JEE`
- L132: `RAPID FIRE`
- L133: `Pen down Fight`
- L135 · label: `Quests`
- L140 · label: `Revision cards`
- L143 · label: `Quick Play`
- L148 · label: `Play Friends`
- L148: `Sign in karke`
- L148: `${online} online`
- L148: `Gang or friends`
- L149 · label: `PHY CHEM MATHS`
- L149 · sub: `Revision`
- L150 · label: `Solo Sprint`
- L150 · sub: `${chosen} cards · ${CARD_SECONDS} s`
- L156 · accessibilityLabel: `Card style ${dailyStyleName(look)}. Change style`
- L159: `· Change style ›`
- L166 · accessibilityLabel: `Knockout Cup. 4, 8 or 16 players${cupLive ? ". Your cup is on" : ""}`
- L171: `YOUR CUP IS ON`
- L171: `NEW`
- L171: `NEW · KNOCKOUT CUP`
- L172: `Knockout Cup`
- L173: `4 · 8 · 16 players`
- L173: `4 · 8 · 16 players · live bracket`
- L175: `OPEN`
- L175: `PLAY`
- L184 · title: `Your gang & friends`
- L184 · action: `See all`
- L186 · accessibilityLabel: `Add a friend or start a gang`
- L188: `Add`
- L190 · accessibilityLabel: `${g.name} gang, ${g.online} online`
- L193: `online`
- L195 · accessibilityLabel: `${f.name}, ${seenText(f)}`
- L198: `Lv`
- L200: `No friends yet. Tap + and bring your gang in!`
- L204 · accessibilityLabel: `Diamond Vault`
- L206: `DIAMOND VAULT`
- L210: `Practice, not exam marks. Coins and diamonds are earned only by playing.`
- L216: `START SOLO SPRINT`
- L216: `PLAY PRACTICE RIVAL`
- L216: `Pick your subjects or chapters first`
- L222: `members ·`
- L223 · label: `CHALLENGE GANG`
- L224 · label: `Open gang`
- L228: `Level`
- L229 · label: `CHALLENGE`
- L230 · label: `View profile`

### `src/rapid/MatchParts.tsx`

142 lines · 10 texts on screen

> Live scores above the card. 1 v 1: both sides with progress. 3 to 5 players: everyone in live rank order, you in gold, with your place.

- L16: `You`
- L16: `Rival`
- L25: `Practice rival`
- L36 · width: `${Math.min(1, (p?.answered || 0) / total) * 100}%`
- L38: `cards`
- L66: `VS`
- L70: `You lead by ${lead}. Keep it up!`
- L70: `Behind by ${-lead}. Push harder!`
- L70: `Neck and neck!`
- L111 · accessibilityLabel: `${p.name}, open profile`

### `src/rapid/MatchResult.tsx`

147 lines · 41 texts on screen

> End of a match. 1 v 1: VICTORY with the Phoenix or GOOD FIGHT, score against score. 3 to 5 players: podium and full ranking. Then diamonds, rewards and what to do next.

- L24 · timed_out: `Timed out`
- L24 · skipped: `Skipped`
- L66: `VICTORY`
- L66: `IT’S A TIE`
- L66: `GOOD FIGHT`
- L67: `You go through to the next round!`
- L67: `Knocked out of the cup. Watch the rest live!`
- L68: `The gangs are level`
- L68: `Your gang wins the war!`
- L68: `Your gang lost this war`
- L69: `of`
- L69: `correct`
- L71: `You`
- L79: `Equal score. The faster player takes it.`
- L80: `left the match.`
- L90: ` · left`
- L97: `Match rewards`
- L97: `A well-earned victory`
- L97: `What a close match!`
- L97: `Every round makes you sharper`
- L99: `Players`
- L99: `Your rival`
- L101 · sub: `Practice rival`
- L102 · sub: `Level ${p.level ?? 1} · ${p.wins ?? 0} win${p.wins === 1 ? "" : "s"} · View profile`
- L103: `Friends ✓`
- L105: `Hide the cards you missed`
- L105: `Review ${missed.length} missed cards`
- L107: `No missed cards. Flawless!`
- L107: `Hide missed cards`
- L107: `Review ${missed.length} missed card${missed.length === 1 ? "" : "s"}`
- L110: `Card`
- L114: `Not reached`
- L114: `You chose: ${c.options[a.choice ?? 0]}`
- L114: `Missed`
- L115 · text: `Correct: ${c.options[c.answer]}`
- L118: `Practice match. It never changes exam marks, ranks or your series streak.`
- L126 · label: `Done`
- L127: `BACK TO CUP`
- L127: `BADLA LO`
- L127: `REMATCH`
- L127: `PLAY AGAIN`

### `src/rapid/NightReminder.tsx`

61 lines · 6 texts on screen

> 7:55 pm: "your Cup Night seat is ready", with the countdown. Shows where the challenge banner shows, when there is no challenge.

- L43: `CUP NIGHT ·`
- L44: `Your seat is ready!`
- L45: `Starts in`
- L45: `. Your first match starts by itself.`
- L49 · label: `Later`
- L50 · label: `OPEN`

### `src/rapid/RapidText.tsx`

62 lines · 3 texts on screen

- L45: `body{margin:0;background:transparent;color:${color};font:${WEIGHT[w] ?? 400} ${size}px -apple-system,Roboto,sans-serif;line-height:1.55;overflow-wrap:anywhere}#content{white-space:pre-wrap}sup,sub{font-size:.72em;line-height:0;position:relative;vertical-align:baseline}sup{top:-.45em}sub{top:.22em}.keep{white-space:nowrap}.both{display:inline-flex;flex-direction:column;vertical-align:middle;line-height:1}.both>sup,.both>sub{position:static;line-height:1.05}.katex-display{overflow-x:auto;overflow-y:hidden}.katex{font-size:1.05em}`
- L52: `\\${GREEK[base]}`
- L55: `\\${ACCENT[m]}{${out}}`

### `src/rapid/RushTrack.tsx`

68 lines · 6 texts on screen

> Diamond Rush: every diamond won today moves the track, and each milestone opens a chest. Starts again at midnight (IST).

- L25: `Opened ✓`
- L26: `OPEN`
- L46: `Diamond Rush`
- L47: `diamond`
- L47: `won today · resets at midnight`
- L53 · accessibilityLabel: `Open the ${s.chest} chest`

### `src/rapid/ScientificDiagram.tsx`

37 lines · 16 texts on screen

- L13 · d: `M65 16V53M65 64V106M65 117V158`
- L18: `d`
- L18: `S₁`
- L18: `S₂`
- L18: `P`
- L18: `O`
- L19: `D`
- L19: `screen`
- L26: `a`
- L26: `b`
- L26: `x`
- L26: `y`
- L26: `a &gt; b`
- L31: `R`
- L31: `Q`
- L35: `· not to scale`

### `src/rapid/ScopeSheet.tsx`

193 lines · 36 texts on screen

> Battleground picker. Nothing is ever ticked for the student: the picker opens on the PCM tab with every chapter unticked.
> Tabs: PCM, then each subject. Under them "Select all" and "Clear" for the tab in view, then that tab's chapters:
> for Physics, Chemistry and Maths the Class 11 chapters first, then the Class 12 ones, each under a small heading.
> Any number of chapters may be ticked, across subjects; a ticked chapter is unticked with one tap, also after Select all.

- L14: `Logical Reasoning`
- L17: `PCM`
- L19: `${n} chapter${n === 1 ? "" : "s"}`
- L33: `Cards coming soon`
- L33: `${SHORT[subject]} · ${count} cards`
- L33: `${count} cards`
- L45: `Choose your battleground`
- L63 · label: `${SHORT[s.name].toUpperCase()} · ${s.chapters.length} CHAPTERS${isBitsat(s.name) ? " · BITSAT 2026" : ""}`
- L69 · label: ``${level ? `CLASS ${level}` : "MORE"} · ${where} · ${part.length} CHAPTERS``
- L91 · accessibilityLabel: `Select all chapters of ${tab === ALL_PCM ? "Physics, Chemistry and Maths" : SHORT[tab]}`
- L95: `All selected`
- L95: `Select all`
- L96: `${tab === ALL_PCM ? "PCM" : SHORT[tab]} · ${chaptersText(shown.reduce((n, s) => n + s.chapters.length, 0))}`
- L99 · accessibilityLabel: `Clear ${tab === ALL_PCM ? "Physics, Chemistry and Maths" : SHORT[tab]}`
- L102: `Clear`
- L109 · accessibilityLabel: `Close picker`
- L115: `Any subjects, any chapters`
- L117 · accessibilityLabel: `Close`
- L121 · placeholder: `Search chapters…`
- L122 · accessibilityLabel: `Clear search`
- L139: `No chapter matches “${q}”.`
- L139: `No chapters here yet.`
- L139: `Loading chapters…`
- L145 · accessibilityLabel: `Clear ${SHORT[s.name]}`
- L147: `${SHORT[s.name]} · ${allTicked(draft, s) ? "all" : n}`
- L151: `Nothing picked yet`
- L153: `cards. Add a chapter for a full`
- L153: `-card round.`
- L155 · label: `SAVE`
- L155: `Nothing picked`
- L156 · label: `PLAY`
- L156: `Tick chapters first`
- L156: `Quick Match · ${size} cards`
- L158: `PICK CHAPTERS`
- L159: `${action ? scopeLabel(out) + " · " : ""}${chaptersText(ticked.size)} · ${cards} cards`
- L159: `Tick chapters, or tap Select all`

### `src/rapid/SoundSettings.tsx`

45 lines · 8 texts on screen

> The gear on the arena's top strip: Rapid Fire settings (card sounds and game sounds on or off, kept on this phone).

- L11 · accessibilityLabel: `${title}. ${value ? "On" : "Off"}`
- L26 · accessibilityLabel: `Rapid Fire settings${quiet ? ". Sounds off" : ""}`
- L30: `Rapid Fire settings`
- L31 · title: `Card sounds`
- L31 · sub: `Roar, rocket launch, war horn, gallop and arrow on the All India card`
- L32 · title: `Game sounds`
- L32 · sub: `Right and wrong, the clock ticking, wins and coins`
- L33: `The phone’s silent switch always wins. Saved on this phone.`

### `src/rapid/StoreParts.tsx`

55 lines · 10 texts on screen

> Store prices: most things cost coins. Diamond specials cost streak diamonds from the Vault instead.

> "Need 3 more Ruby + 1 more Sapphire": shown under a diamond price the player cannot pay yet.

- L16: ``${gemsOf(it).map(([c, n]) => `${n} ${GEM_LABEL[c]}`).join(" + ")} diamonds``
- L16: `${it?.price ?? 0} coins`
- L17: `${w?.diamonds?.[c] || 0} ${GEM_LABEL[c]}`
- L17: `${w?.coins ?? "—"}`
- L25 · accessibilityLabel: ``Need ${short.map(([c, n]) => `${n} more ${GEM_LABEL[c]}`).join(" and ")}``
- L26: `NEED`
- L27: `more`
- L35 · accessibilityLabel: `Buy for ${costText(it)}`
- L43: `YOUR DIAMONDS`
- L45: `Diamond specials wait in Avatars, Entry Effects and Frames.`

### `src/rapid/StoreTab.tsx`

137 lines · 32 texts on screen

> Store tab: avatars, entry effects, frames, arenas and power-ups, bought with coins earned in play.

- L24: `Avatars`
- L24: `Entry Effects`
- L24: `Frames`
- L24: `Arenas`
- L24: `Power-ups`
- L25: `2 coins for every correct card`
- L25: `+50 coins for winning a match with 5 or more correct`
- L25: `+30 coins for a flawless run of 10 or more cards`
- L25: `Daily quests pay 30 to 50 coins each`
- L25: `Coins are only earned by playing. No real money.`
- L51: `Your coins ·`
- L51: `streak freeze`
- L53 · label: `Earn`
- L56 · accessibilityLabel: `Cheer Squads. Unlock a squad early with diamonds`
- L60: `CHEER SQUADS`
- L61: `Unlock early with diamonds`
- L62: `Cup wins open every level. Diamonds open them today.`
- L80: `Selected ✓`
- L80: `Use · Free`
- L80: `Use`
- L87: `Watch ${it.title} entry`
- L94: `Equipped ✓`
- L94: `Equip`
- L101: `Make it yours?`
- L103: `· You have`
- L104: `Uses diamonds won with Phoenix streaks. No real money is charged.`
- L104: `Uses coins earned in the game. No real money is charged.`
- L106: `Buy with diamonds`
- L106: `Buy · ${purchase?.price || 0} coins`
- L108 · label: `Keep browsing`
- L111: `How do I earn coins?`
- L113 · label: `Got it`

### `src/rapid/StreakGem.tsx`

86 lines · 9 texts on screen

> Phoenix streak: correct answers in a row inside one match. 3 / 5 / 10 / 15 / 20 each light a diamond.

> Sits beside the score: unlit with a count (2/3) until a milestone, then burning in that diamond's colour.

- L25 · accessibilityLabel: `Phoenix streak ${streak}`
- L27: `${streak}/${GEM_AT[next]}`
- L27: `${streak} MAX`
- L35 · accessibilityLabel: `On a streak of ${streak}`
- L59: `DIAMOND!`
- L60: `correct in a row`
- L71: `DIAMONDS WON`
- L74: `No diamonds this time. 3 correct in a row lights the Red diamond.`
- L75: `Longest Phoenix streak:`

### `src/rapid/TopStrip.tsx`

57 lines · 3 texts on screen

> Top of every arena tab: you (opens your profile), your diamonds (opens the Vault) and your coins (opens the Store).
>  Narrower than 360 the gaps and pill padding are a little tighter and the name may set itself a little smaller, so a
>  name like "Abhishek" still reads (it was cut to "Ab…" at 340).

- L26 · accessibilityLabel: `Your profile`
- L37 · accessibilityLabel: `${diamonds} diamonds. Open Diamond Vault`
- L40 · accessibilityLabel: `${p?.coins ?? 0} coins. Open Store`

### `src/rapid/TrophyTab.tsx`

181 lines · 49 texts on screen

> Trophy tab: Ranks (leaderboard), Rewards (streak, quests, Diamond Vault, trophies) and My matches (history).

- L31: `All India`
- L31: `Friends`
- L31: `Gang War`
- L38: `u.${uid}.rfboard.JEE`
- L48: `Your rank #${d.you.rank}`
- L48: `Your race starts here`
- L49: `XP · Level`
- L53 · accessibilityLabel: `Rank ${row.rank}, ${row.name}${crownText(row.crown)}`
- L58: `Level`
- L58: `win`
- L60: `XP`
- L63: `Nobody on the board yet. Play a sprint and take the first spot!`
- L64: `Ranked by Rapid Fire practice XP. Not exam ranks.`
- L82: `day streak`
- L83: `Best`
- L83: `streak freeze`
- L84: `Done for today. See you tomorrow!`
- L84: `Play one match today to keep it burning.`
- L88 · title: `Daily quests`
- L94: `coins`
- L96 · label: `Claim`
- L97: `Claimed ✓`
- L97: `Going`
- L100 · title: `Diamond Vault`
- L100 · action: `Open`
- L102: `Longest Phoenix streak:`
- L104 · title: `Trophies`
- L116: `u.${uid}.rfduels.JEE`
- L117: `u.${uid}.rfhist.JEE`
- L123: `Matches`
- L123: `Solo sprints`
- L129: `WON`
- L129: `TIE`
- L129: `LOST`
- L131: `${m.scores.length} players`
- L131: `vs ${others[0]?.name || "Rival"}`
- L131: ` – ${others[0]?.score ?? 0}`
- L132: `Cup · `
- L132: `Gang War · `
- L132: `Mixed`
- L139: `Weak cards`
- L139: `Weak Topic Sprint`
- L139: `Solo Sprint`
- L144: `No matches yet. Hit PLAY in the Arena!`
- L144: `No sprints yet. Try a Solo Sprint.`
- L154: `Trophy Room`
- L155: `Ranks`
- L155: `Rewards`
- L155: `My matches`

### `src/rapid/WeakSheet.tsx`

155 lines · 24 texts on screen

> The Weak cards sheet, in two clear parts.

> Chapters: every chapter with cards still missed, under its subject; subject tabs jump straight to one subject; REPLAY deals that chapter's misses.

> Topic Sprint: the subtopics the student keeps missing, under their subject, and one START button for a sprint dealt only from them.

- L22: `${n} ${one}${n === 1 ? "" : one.endsWith("s") ? "es" : "s"}`
- L56 · exam: `JEE`
- L61 · accessibilityLabel: `Close revision cards`
- L66: `Revision cards`
- L68: `Finding your missed cards…`
- L68: `${plural(cards, "card")} to recover · ${plural(rows.length, "chapter")}`
- L68: `Nothing to recover right now`
- L71 · accessibilityLabel: `Close`
- L75: `Chapters · ${rows.length}`
- L75: `Chapters`
- L75: `Topic Sprint · ${list.length}`
- L75: `Topic Sprint`
- L82 · accessibilityLabel: `${s.name ? short(s.name) : "All subjects"}, ${plural(s.cards, "card")}`
- L83: `All`
- L98 · accessibilityLabel: `Replay ${c.chapter}, ${plural(c.remaining, "missed card")}`
- L102: `to recover ·`
- L104: `REPLAY`
- L108: `No missed cards waiting. Finish a sprint or a match: the cards you miss come here.`
- L109: `Wrong + timed-out cards only. Get one right to clear it.`
- L124: `No weak subtopics yet. Play a few sprints or matches: the ones you miss show up here.`
- L129: `Only the subtopics you keep missing ·`
- L129: `seconds a card`
- L130 · label: `START SPRINT`
- L130 · sub: `${Math.min(n, topics.data!.cards)} cards · ${CARD_SECONDS} s each`

### `src/rapid/WeakSprint.tsx`

54 lines · 12 texts on screen

> Weak Topic Sprint: a 20-second sprint dealt only from the subtopics this student keeps missing.

> Starts the sprint with the student's chosen card count. Shared by the lobby strip and the Weak cards sheet.

- L18: `u.${uid}.rfweaktopics.JEE`
- L23 · exam: `JEE`
- L25: ` +${t.length - 2} more`
- L31: `Weak Topic Sprint. ${topics.length} subtopics you often miss. Start`
- L31: `Weak Topic Sprint. Builds itself as you play`
- L35: `ONLY YOUR MISSES`
- L36: `Weak Topic Sprint`
- L38: `${topics.length} subtopic${topics.length > 1 ? "s" : ""} · ${Math.min(n, q.data!.cards)} cards · ${CARD_SECONDS} s`
- L38: `Builds itself from the cards you miss`
- L38: `Finding your weak subtopics…`
- L42: `START`
- L42: `SOON`

### `src/rapid/arena.tsx`

209 lines · 12 texts on screen

> Blood Red Arena building blocks. Shining blood red is the stage, teal is anything you press, gold is for wins and rewards.

> Shining blood-red stage: a hot glow at the top, big faint marks, darker edges and a slow band of light. `dim` quietens it all behind a question.

- L24 · d: `M-34 -18 L-18 -40 L18 -40 L34 -18 L0 42 Z M-34 -18 L34 -18 M-18 -40 L-8 -18 L0 42 L8 -18 L18 -40`
- L25 · d: `M10 -46 L-26 6 L-4 6 L-14 46 L26 -8 L4 -8 Z`
- L54: `arenaEdge`
- L64 · fill: `url(#${id}Glow)`
- L107: `${label}, ${sub}`
- L125: `Back`
- L128: `Close`
- L146: `${testID}-back`
- L147: `${testID}-title`
- L175: `${testID}-label`
- L176: `${testID}-sub`
- L180 · accessibilityLabel: `${label}. Change subject or chapter`

### `src/rapid/daily.ts`

64 lines · 10 texts on screen

> All India Rapid: the same 45 PCM cards (15 each, 20 s a card) for every JEE student each day, one try, one All India board.

> Seconds left in today's round (midnight IST), ticking every second from the server's answer.

- L16: `u.${uid}.rfdaily.JEE`
- L17: `u.${uid}.rfdailyboard.JEE`
- L23: `u.${uid}.rfdailymisses.JEE.${day}`
- L25: `${(ms / 1000).toFixed(1)} s`
- L46 · line: `A rocket blasts out of the fire and into the stars`
- L47 · line: `The golden cup blazing over your battleground`
- L48 · line: `Two lions leap and crash in a white-hot burst`
- L49 · line: `Three riders race along the burning ridge`
- L50 · line: `One arrow across the fire, dead centre: +10`
- L54: `rf.dailyStyle.v2`

### `src/rapid/juice.tsx`

123 lines · 3 texts on screen

> The playful layer of the arena: squashy presses, twinkles, confetti and counting numbers.

> Everything here is transform/opacity only and goes still when Reduce Motion is on; confetti, counting and pop-ins

> also rest on a phone that cannot move anything smoothly (useLowMotion).

> Squashy press: flattens under the thumb, then springs back with a wobble.

- L33: `M12 0 C12.8 7 17 11.2 24 12 C17 12.8 12.8 17 12 24 C11.2 17 7 12.8 0 12 C7 11.2 11.2 7 12 0 Z`
- L40 · rotate: `${t.value * 45}deg`
- L57 · rotate: `${t.value * (500 + i * 40)}deg`

### `src/rapid/notation.ts`

157 lines · 9 texts on screen

> Rapid Fire notation engine.
>
> Card text is typed on one line: x^2, v_max, e^{iπ}, ∫₀^(π/2), (∂G/∂T)_P, log_a x. This file turns those typed marks
> into real superscripts and subscripts without changing the maths. Pure functions (no React), so the phone, the
> browser arena and the whole-bank test (tests/notation_bank_tests.cjs) all read a card the same way.

> Typed text -> ordinary text and indices. A ^ or _ that is not an index (a blank ___, a lone ^) stays as typed.

- L17 · pairs(): `0123456789+−=()nix`
- L18 · pairs(): `0123456789+−=()aehijklmnoprstuvx`
- L20 · pairs(): `0123456789+−=()nixabcdegkmoprstuvyzT`
- L21 · pairs(): `0123456789+−=()aehijklmnoprstuvxβγ`
- L22: `([${Object.keys(UP).join("")}]+|[${Object.keys(DOWN).join("")}]+)`
- L26: `_{${sign === "₋" ? "−" : "+"}${v}}`
- L154: `<span class="keep">${html(p.body, text)}</span>`
- L155: `<span class="both"><sup>${html(p.sup, text)}</sup><sub>${html(p.sub, text)}</sub></span>`
- L156: `<${p.kind}>${html(p.body, text)}</${p.kind}>`

### `src/rapid/parts.tsx`

124 lines · 9 texts on screen

> A player's portrait with the green online dot. Tapping it opens their profile when `onPress` is given.

- L20 · accessibilityLabel: `${p.name || "Player"}, open profile`
- L26 · accessibilityLabel: `${GEM_LABEL[tier]} Phoenix wings`
- L27: `${testID}-${tier}`
- L34 · accessibilityLabel: `${p.name || "Player"}${crownText(p.crown)}`
- L37: `Player`
- L37: `${testID}-crown`
- L46: ``, Cup Champion${c.won > 1 ? ` ×${c.won}` : ""}``
- L55 · accessibilityLabel: ``Cup Champion, ${c.won} cup${c.won === 1 ? "" : "s"} won${c.real ? `, ${c.real} against real players` : ", practice cups"}``
- L88 · width: `${Math.max(0, Math.min(1, value)) * 100}%`

### `src/rapid/scope.ts`

140 lines · 16 texts on screen

> What a round is played on: picks, each a whole subject (chapter null) or one chapter. Mirrors backend/scope.py.

> One tidy list: no repeats, a whole subject swallows its own chapters, always in the same order.

- L8: `Physics`
- L8: `Chemistry`
- L8: `Mathematics`
- L8: `English`
- L8: `Logical Reasoning`
- L17 · Mathematics: `Maths`
- L17 · "Logical Reasoning": `Reasoning`
- L20: `${p.subject}:${p.chapter || "*"}`
- L40: `Pick a subject`
- L41: `PCM Mixed`
- L41: `Mixed ${whole.join(" + ")}`
- L44: `${chapters.length} chapters · ${names.join("+") === "Physics+Chemistry+Maths" ? "PCM" : names.join(" + ")}`
- L46: `${chapters[0]} +${chapters.length - 1} more`
- L47: `Mixed ${whole[0]} +${picks.length - 1} more`
- L129: `rf.cardCount.v1`
- L139: `${Math.ceil((n * CARD_SECONDS) / 60)} min`

### `src/rapid/social.ts`

172 lines · 16 texts on screen

> Rapid Fire social data shared by the arena screens: the inbox (presence, challenge banner, notices), friends and gangs.

> Keeps the player online and the challenge banner fresh while the app is open. Rests during a test, looks rarely
>  during a live match (invitations can't be opened mid-match), and slows down when the server says it is packed.

- L23: `Maths`
- L24: `${Math.floor(s / 60)}:${String(Math.max(0, s % 60)).padStart(2, "0")}`
- L25: `${n}${["th", "st", "nd", "rd"][n % 10 > 3 || Math.floor(n / 10) === 1 ? 0 : n % 10]}`
- L26: `${RF_BASE}/c/${cid}`
- L31: `⚔️ Rapid Fire match on JEELIVE.AI! ${label} · ${room.cards || 30} cards · 20 s each.\nTap to take a seat (app or browser). Join and we become friends:\n${roomLink(room.id)}`
- L32: `${room.revenge ? "🔥 Badla time! Rematch me" : "⚔️ Join my Rapid Fire match"} on JEELIVE.AI! ${label} · ${room.cards || 30} cards · 20 s each.\nTake your seat before the timer runs out: ${roomLink(room.id)}`
- L36: `${code.slice(0, 4)} ${code.slice(4)}`
- L40 · sendWhatsApp(): `Add me on JEELIVE.AI Rapid Fire and let’s see who is faster!\nMy Friend Code: ${prettyCode(code)}\nIn the app: Rapid Fire → Gang → Enter a friend’s code.`
- L156: `${h}h ${String(m).padStart(2, "0")}m`
- L156: `${m}:${String(t % 60).padStart(2, "0")}`
- L161: `${min} min ago`
- L161: `${Math.round(min / 60)} h ago`
- L161: `${Math.round(min / 1440)} d ago`
- L164: `Online`
- L164: `Active ${ago(p.seen_ts)}`
- L164: `Offline`

### `src/rapid/squadArt.ts`

25 lines · 1 texts on screen

> Cheer squad sprites: four poses per dancer. Level 1 ships inside the app; levels 2-4 download from the server the

> first time they are needed (then stay in the image cache), so they never add to the app size.

> `grip`: where each holder pose holds the banner pole (share of the sprite width / height), measured from the art.

- L18 · uri: `${RF_BASE}/art/squad${level}_${who}${i}.webp`

### `src/rapid/ui.tsx`

67 lines · 1 texts on screen

- L52 · accessibilityLabel: `Close`

## Rank's parts (src/rank)

### `src/rank/Bitsat.tsx`

181 lines · 47 texts on screen

> BITSAT on the Rank tab: score in, BITSAT Rank Card out, then every BITS program with its 2026 cutoff and 5-year trend.

- L24: `Pilani`
- L24: `Goa`
- L24: `Hyderabad`
- L25 · label: `All degrees`
- L25 · label: `B.E.`
- L25 · label: `M.Sc.`
- L25 · label: `B.Pharm`
- L56 · setProblem(): `BITSAT score −130 se 390 ke beech poore ank mein daalo.`
- L61 · title: `Your BITSAT score`
- L63: `Score (out of 390)`
- L65 · placeholder: `e.g. 280`
- L65 · accessibilityLabel: `BITSAT score out of 390`
- L67: `BITSAT 2026: 130 sawaal, +3 / −1. Cutoff BITS ki official 2022–2026 list se.`
- L69 · label: `Show`
- L70 · text: `${score} / 390 · BITSAT 2026`
- L75 · title: `BITS programs`
- L76: `clear`
- L78: `All campus`
- L84 · label: `Programs list ki PDF`
- L97 · badge: `BITSAT 2026`
- L99: `BEST PROGRAM`
- L100: `${r.best.college} · ${r.best.program}`
- L100: `Abhi koi program clear nahi`
- L105: `YOUR SCORE`
- L106: `${r.score} / ${r.max}`
- L108 · label: `CLEARS ${r.cleared_all} OF ${r.total_all} BITS PROGRAMS`
- L110: `Agla target: ${r.target.college} · ${r.target.program}, +${r.target.gap} marks aur (cutoff ${r.target.cutoff}).`
- L110: `Har BITS program ka 2026 cutoff clear!`
- L125: `Is score par is filter mein koi program 2026 cutoff ke paas nahi. Campus ya degree badal kar dekho.`
- L131 · title: `BAS THODA SA DOOR`
- L131 · sub: `Thode aur marks, aur ye programs bhi aapke`
- L135 · title: `BAAKI PROGRAMS`
- L138: `Baaki programs (`
- L149 · a11y: `${item.college}, ${item.program}`
- L156 · label: `CUTOFF`
- L157 · label: `2025 SE`
- L157 · value: `Naya`
- L157 · sub: `naya program`
- L158: `≈ Same`
- L158: `▲ ${d} tough`
- L158: `▼ ${-d} aasaan`
- L158 · sub: `2025: ${item.last}`
- L160 · label: `AAPKA`
- L160 · value: `+${item.gap} chahiye`
- L160 · sub: `score ${score}`
- L161 · value: `${score - item.cutoff} upar`
- L163 · teaser: `2022 se 2026 tak, 5 saal ke cutoff`

### `src/rank/CollegeBranches.tsx`

94 lines · 15 texts on screen

> A college's full branch list inside College compare ("Saari branches dekho"): every branch with its 2026 final closing

> and the marks it needs (normal paper; JEE for the student's category, gender, PwD and state), and a + button that adds

> it to the branch compare (the same list as "Add to Compare" on the College predictor cards).

- L15: `₹${(fee / 100000).toFixed(2)} L`
- L15: `₹${fmt(fee)}`
- L23: `Closing ${fmt(r.final.close)} ${r.rank_type} · ${r.final.label}`
- L23: `${r.seats} seats`
- L28: `Closing ${fmt(r.final.close)} · ${r.final.label}`
- L28: `${r.seats} GM seats`
- L32: `Cutoff ${r.cutoff} · 2026`
- L32: `2025: ${r.history[r.history.length - 2]}`
- L54: `branches · marks = normal paper par 2026 final closing`
- L54: ` (aapke profile ke liye)`
- L56: `Aapke profile par is college mein koi seat nahi khulti.`
- L69: `${r.name} compare se hatao`
- L69: `${r.name} compare mein jodo`
- L76: `branch compare mein · side by side dekho`
- L78: `Kisi bhi branch ka + dabao, wo Branches compare mein jud jayegi.`

### `src/rank/CollegeCard.tsx`

181 lines · 20 texts on screen

> One college in the College predictor lists (JEE, COMEDK, BITSAT) as its own card that reads like a button: the chance

> colour down the left edge, medal + name, type and chance tags, the course, three stat boxes, and a footer saying what is

> inside next to a bright "Cutoff dekho ›" button in the tool's colour. The whole card opens the details. Under it, two

> clear buttons: "Add to Compare" (sky blue, the College compare colour) and "Dream college" (blood red).

> Cards already opened say "Dekha". Until the student has opened any college once, the first card's button breathes and a

> hint above the list says to tap.

- L37 · accessibilityLabel: `${a11y}. Cutoff dekho`
- L60: `${testID}-viewed`
- L61: `Dekha · ${teaser}`
- L70: `${a11y} compare list se hatao`
- L70: `${a11y} compare mein jodo`
- L73: `In Compare`
- L73: `Compare`
- L73: `Add to Compare`
- L76: `${title} dream se hatao`
- L76: `${title} ko dream college banao`
- L80: `Dream ✓`
- L80: `Dream`
- L80: `Dream college`
- L84: `Compare mein juda. College compare tile mein 2–3 ko side by side dekho.`
- L105: `Band karo`
- L105: `Cutoff dekho`
- L119: `${viewed} ${what} dekhe, shabaash!`
- L119: `Kisi bhi ${what} card par tap karo`
- L120: `Aur dekho. Sahi choice wahi jo poora data dekh kar ho.`
- L120: `Har round ka cutoff, seats aur 2025 se trend: sab andar hai.`

### `src/rank/CollegeSearch.tsx`

52 lines · 5 texts on screen

> Search-and-pick sheet for a college (Target marks, College compare): a filter box over a short list, no extra package.

> `header` sits above the box (e.g. an exam switch); `picked` rows show "Juda" and tapping them again takes them off.

- L13: `College ka naam ya shehar likho`
- L13: `Koi college nahi mila. Naam thoda chhota likh kar dekho.`
- L20: `${o.title} ${o.sub} ${o.find ?? ""}`
- L31 · accessibilityLabel: `${o.title}, ${o.sub}${on ? ", juda hua" : ""}`
- L38: `Juda`

### `src/rank/CollegeSheet.tsx`

81 lines · 17 texts on screen

> College detail, opened over the Rank tab: the tapped branch's closing rank in every round (R1 to the last CSAB / JAC round)

> as a ladder, then top branches x every round, seat-path switches and the official link.

- L30: `College`
- L40: `Aapki`
- L46: `Female-only`
- L46: `Gender-neutral`
- L48: `Open`
- L48: `Category`
- L55 · title: ``${chosen.branch}${chosen.degree ? ` (${chosen.degree})` : ""}``
- L58: `Is raaste par 2026 mein koi seat nahi thi.`
- L61: `Kisi bhi branch par tap karo, uska har round upar dikhega. Hara khaana = aapki poori rank range andar, peela = range ka sirf kuch hissa.`
- L61: `CSAB rounds mein CRL dekhi jaati hai.`
- L61: `Upgrade aur Spot round ki rank JAC ne publish nahi ki.`
- L61: ` Aakhri column (${data.y25_label}) pichhle saal ki final closing rank hai.`
- L63: `Show all branches (`
- L66: `Official page kholo (`
- L66: `JoSAA`
- L66: `JAC Delhi`
- L69: `CSAB Special ka official page`

### `src/rank/Comedk.tsx`

235 lines · 48 texts on screen

> COMEDK on the Rank tab: marks or rank in, COMEDK Rank Card out, then GM (All India) college-courses with every round's

> closing rank, the 2025 trend, fee and seats. All data comes from our server (/api/rank/comedk).

- L27 · label: `All`
- L27 · label: `Bengaluru`
- L27 · label: `Other cities`
- L32: `Marks ya rank mein se koi ek daalo.`
- L35: `Rank 1 se 2,00,000 ke beech poore ank mein daalo.`
- L38: `Marks 0 se 180 ke beech poore ank mein daalo.`
- L104: `Rank ${fmt(query.rank)}`
- L104: `${query.marks} / 180 marks`
- L104: `COMEDK 2026 · GM`
- L107 · title: `Your COMEDK score`
- L110: `Marks (out of 180)`
- L112 · placeholder: `e.g. 110`
- L113 · accessibilityLabel: `COMEDK marks out of 180`
- L116: `Rank (rank card se)`
- L118 · placeholder: `e.g. 4500`
- L119 · accessibilityLabel: `COMEDK rank`
- L122: `COMEDK UGET 2026: 180 sawaal, +1 / 0 (negative marking nahi). Sirf GM (All India) seats.`
- L122: ` Dono bhare hain, to Rank se dikhayenge.`
- L127 · label: `Show`
- L135 · label: `Top 50 ki PDF`
- L139: `Data: COMEDK 2026 Round 1–4 cut-off ranks, 2025 final cut-off, 2026 seat matrix & fee (comedk.org). Marks se rank: 3 public analyses (2024–2026).`
- L141 · title: `Branch`
- L141 · allLabel: `All branches`
- L152 · badge: `COMEDK 2026`
- L154: `YOUR SCORE`
- L160: `EXPECTED RANK · GM`
- L160: `YOUR RANK · GM`
- L163 · label: `${r.in_reach} OF ${r.total} GM SEATS IN REACH`
- L166: `In reach = Safe + Likely + Borderline seats (Borderline pakki nahi).`
- L178 · title: `Top college-course`
- L179: `Top`
- L181 · label: `${a.label} ${data.reach[a.key] ?? 0}`
- L189: `Is filter mein 2026 ki koi GM seat aapki rank tak nahi gayi. Branch ya shehar badal kar dekho.`
- L192 · row(): `comedk-seat-${(page - 1) * 25 + i}`
- L197: `Page`
- L202 · title: `BAS THODA SA DOOR`
- L202 · sub: `Thode aur marks, aur ye seats bhi aapki`
- L209: `₹${(fee / 100000).toFixed(2)} L`
- L209: `₹${fmt(fee)}`
- L213 · a11y: `${item.college}, ${item.course}`
- L215 · line: ``${item.city ? `${item.city} · ` : ""}GM (All India)``
- L217 · label: `CLOSING`
- L217 · sub: `${item.round} · 2026`
- L218 · trendStat(): `${testID}-trend`
- L219 · label: `FEE / SAAL`
- L219: `${item.seats} GM seats`
- L219: `seats —`
- L222 · teaser: `Har round ka cutoff · fee · seats`

### `src/rank/ComedkSheet.tsx`

64 lines · 8 texts on screen

> COMEDK college detail over the Rank tab: the tapped course's closing rank in every round (R1 to R4) and 2025's final,

> then every GM course of the college x rounds, fee and the official link.

- L14: `₹${fmt(fee)} / saal`
- L14: `${seats} GM seats`
- L31: `College`
- L37 · label: `COMEDK · GM`
- L41: `Aapki`
- L48: `Kisi bhi course par tap karo, uska har round upar dikhega. Hara khaana = aapki poori rank range andar, peela = range ka sirf kuch hissa. — = us round mein GM seat par allotment nahi hua. Aakhri column COMEDK 2025 ki final closing rank hai.`
- L50: `Show all courses (`
- L53: `Official page kholo (COMEDK)`

### `src/rank/Compare.tsx`

177 lines · 27 texts on screen

> College compare (Rank tab tile), two ways:

> Colleges: search any college (JEE Main, COMEDK, BITS campus), add it, and read 2–3 colleges side by side (marks for

> the easiest branch, Computer Science and the toughest branch, branches, seats, fee). Each college opens its full branch

> list ("Saari branches dekho"), and any branch there can be added to the branch compare.

> Branches: 2–3 college-branches (added from a College predictor card or a college's branch list) side by side: round-wise

> closing, final and last year's cutoff, seats, fee and the chance. Everything stays text, so it costs nothing in app size.

- L35 · label: `Colleges · ${colleges.length}`
- L35 · label: `Branches · ${saved.length}`
- L35 · label: `Adv · WBJEE`
- L70 · setHint(): `Ek baar mein 3 branches tak. Pehle kisi ek ka tick hatao.`
- L74 · title: `Branches compare`
- L75: `Abhi koi branch nahi judi. College world ke kisi bhi card par “Add to Compare” dabao, ya Colleges mein kisi college ki “Saari branches dekho” se jodo. Phir yahan 2–3 branches side by side dekho.`
- L76 · label: `College world kholo`
- L79: `Ya college dhoondo, uski branches jodo`
- L84 · title: `Saved branches`
- L84: `chune`
- L89 · accessibilityLabel: `${s.title}, ${s.sub}`
- L101 · label: `${s.title}, ${s.sub} compare se hatao`
- L106: `Compare ke liye kam se kam 2 branches chuno.`
- L112: `Compare + saved list ki PDF`
- L112: `Saved list ki PDF`
- L129 · title: `Side by side`
- L133: `Ye seat 2026 ke data mein nahi mili. Isko dobara save karo.`
- L139 · row(): `Final cutoff`
- L142: `sabse aasaan`
- L144: `Round / saal-wise`
- L144: `Round-wise closing`
- L149: `CRL`
- L152 · row(): `Pichhla saal`
- L156 · row(): `Seats`
- L160 · row(): `Fee / saal`
- L160: `website par *`
- L161 · row(): `Aapka chance`

### `src/rank/CompareColleges.tsx`

228 lines · 42 texts on screen

> College vs college in College compare: a search sheet (JEE Main / COMEDK / BITSAT) adds whole colleges; tick 2–3 to read

> them side by side (entry marks, Computer Science, toughest branch, branches, seats, fee). Each college opens its full

> branch list ("Saari branches dekho"), where any branch can join the branch compare.

- L30 · sub: `${KIND[c.type]?.label ?? c.type} · ${c.city}, ${c.state}`
- L31 · sub: `COMEDK · ${c.city}`
- L31 · opt(): `${c.name} ${c.code}`
- L32 · sub: `${c.programs} programs · BITSAT`
- L37: `PwD`
- L37: `Female`
- L38: `Home state ${p.state}`
- L38: `Home state nahi chuna`
- L76 · setHint(): `Ek baar mein 3 colleges tak. Pehle kisi ek ka tick hatao.`
- L96 · title: `Colleges compare`
- L96: `chune`
- L97 · accessibilityLabel: `College dhoondo aur compare mein jodo`
- L101: `College dhoondo aur jodo`
- L102: `JEE Main · COMEDK · BITSAT, koi bhi college`
- L107: `2–3 college jodo aur side by side dekho: entry ke liye kitne marks, Computer Science kitne par, seats aur fee. Har college ke andar uski saari branches bhi.`
- L112: `Side by side ke liye kam se kam 2 college chuno.`
- L114: `JEE marks aapke liye:`
- L114: `. Badalna ho to College world form mein badlo.`
- L120 · title: `College jodo`
- L124 · label: `JEE Main`
- L124 · label: `COMEDK`
- L124 · label: `BITSAT`
- L140 · accessibilityLabel: `${c.title}, ${c.sub}`
- L152 · label: `${c.title} compare se hatao`
- L155: `${c.title} ki branches band karo`
- L155: `${c.title} ki saari branches dekho`
- L158: `Branches band karo`
- L158: `Saari branches dekho`
- L183: `Cutoff ${s.close}`
- L183: `Closing ${fmt(s.close)} ${s.rank_label}`
- L185 · title: `College vs college`
- L189: `Ye college 2026 ke data mein nahi mila.`
- L194 · row(): `Entry: sabse kam marks`
- L196: `sabse aasaan entry`
- L197: `Aapke profile par koi seat nahi`
- L198 · row(): `Computer Science`
- L199 · row(): `Sabse mushkil branch`
- L200 · row(): `Branches`
- L204 · row(): `Seats`
- L208 · row(): `Fee / saal`
- L208: `${lakh(c.fee[0])} – ${lakh(c.fee[1])}`
- L209: `website par *`

### `src/rank/Cutoff.tsx`

133 lines · 35 texts on screen

> Cut off (Rank tab tile): pick ONE thing, a college or a branch, and read every round's 2026 cut-off.

> College -> all its branches. Branch -> its 100 most wanted college-branches. JEE Main, BITSAT and COMEDK.

> A score is optional: with it only the rows the student can reach stay, tagged Safe, Likely or Borderline.

> The server does all the working out (POST /api/rank/cutoff), so the app and the website always agree.

- L22: `GEN`
- L22: `EWS`
- L22: `OBC-NCL`
- L22: `SC`
- L22: `ST`
- L30 · tab: `College se`
- L30 · pick: `College chuno`
- L30 · hint: `College ka naam ya shehar likho`
- L30 · none: `Koi college nahi mila. Naam thoda chhota likh kar dekho.`
- L31 · tab: `Branch se`
- L31 · pick: `Branch chuno`
- L31 · hint: `Branch likho, jaise CSE ya Mechanical`
- L31 · none: `Koi branch nahi mili. Naam thoda chhota likh kar dekho.`
- L35 · tab: `Campus se`
- L35 · pick: `Campus chuno`
- L35 · hint: `Pilani, Goa ya Hyderabad`
- L35 · none: `Koi campus nahi mila.`
- L36 · tab: `Program se`
- L36 · pick: `Program chuno`
- L36 · hint: `Program likho, jaise Computer Science`
- L36 · none: `Koi program nahi mila. Naam thoda chhota likh kar dekho.`
- L40 · jee: `Category, gender aur home state se seat ka raasta badalta hai, isliye cutoff bhi. Home state se NIT ki Home-state seat aur JAC Delhi ki Delhi seat khulti hai.`
- L41 · comedk: `Sirf GM (All India) seats. COMEDK mein category se cutoff nahi badalta.`
- L42 · bitsat: `BITS round-wise cutoff publish nahi karta, isliye 2022 se 2026 tak ke final cutoff score dikhenge. Category se cutoff nahi badalta.`
- L96 · label: `JEE Main`
- L96 · label: `BITSAT`
- L96 · label: `COMEDK`
- L99 · title: `Kiska cut off dekhna hai?`
- L107 · label: `Female`
- L108 · label: `PwD`
- L109: `Home state`
- L119: `${w.college.pick}: uski har branch ka har round ka cut off dikhega.`
- L119: `${w.branch.pick}: us branch ke top 100 college, har round ke cut off ke saath dikhenge.`
- L120: ` Phir apna score daal kar sirf wahi dekh sakte ho jahan aap eligible ho.`
- L122 · allLabel: `No home state`

### `src/rank/CutoffList.tsx`

180 lines · 37 texts on screen

> The answer of the Cut off tool: the heading, the optional score box ("sirf eligible dikhao"), then one card per row with

> every round's cut-off in small boxes (green = the student's rank is inside that round, amber = on the edge), 25 at a time,

> and the nearest misses under a filtered list.

- L22 · marks: `Marks`
- L22 · percentile: `Percentile`
- L22 · rank: `Rank`
- L33: ``${data.eligible} / ${data.total} ${what} eligible${data.rows.length < (data.eligible ?? 0) ? ` · top ${data.rows.length} dikh rahe` : ""}``
- L34: `Top ${data.limit} of ${data.total} ${what} · sabse zyada demand wale pehle`
- L35: `${data.total} ${what} · ${data.metric === "score" ? "5 saal ke cutoff score" : "har round ki closing rank"}`
- L38: `Pehle apna score daalo.`
- L50: `AAPKA SCORE`
- L54 · label: `${TAG[c].label} ${you.counts[c]}`
- L57: `Hara box = 2026 ka cutoff aap clear karte ho. Peela = kinare par, pakka nahi.`
- L57: `Hara box = us round mein aap andar. Peela = kinare par, pakka nahi.`
- L61: `Score badlo`
- L62: `Sab cutoffs dikhao`
- L65: `Sirf wahi dekhna hai jahan aap eligible ho?`
- L66: `Apna score daalo (optional). Sirf Safe, Likely aur Borderline options bachenge.`
- L75: `Aapki shift ka paper kaisa tha?`
- L81 · label: `Eligible dikhao`
- L86: `Eligible list ki PDF`
- L86: `Cut off list ki PDF`
- L90: `Is score par yahan 2026 mein koi option eligible nahi tha.${data.near.length ? " Neeche dekho, kitna door ho." : ""}`
- L90: `Aapki category, gender aur home state ke liye yahan 2026 ki koi seat nahi thi.`
- L94: `Aur dikhao (`
- L94: `baaki)`
- L97 · title: `BAS THODA SA DOOR`
- L97 · sub: `Thoda aur, aur ye bhi aapke`
- L113: `≈ ${r.need.marks}+ marks (${LEVEL[r.need.level].label} paper)`
- L113: `≈ ${r.need.marks}+ marks / 180`
- L114: `${r.final.label} cutoff: ${r.final.close} / 390`
- L115: `Closing ${r.final.label}: ${fmt(r.final.close)} ${r.rank_type}`
- L115: `${r.seats} seats`
- L115: `₹${fmt(r.fee)} / saal`
- L124: `${r.place} · ${r.path}`
- L140 · accessibilityLabel: `${by === "college" ? r.branch : r.college} ${saved ? "Compare se hatao" : "Compare mein daalo"}`
- L142: `Compare mein`
- L142: `Compare`
- L151 · accessibilityLabel: `${c.label}: ${c.close ? fmt(c.close) : "nahi"}${c.state === "in" ? ", aap andar" : c.state === "edge" ? ", kinare par" : ""}`
- L152: ` · CRL`

### `src/rank/Diamond.tsx`

67 lines · 5 texts on screen

> A brilliant-cut diamond in side view (crown, girdle, pavilion) drawn as faceted SVG: silver-white facets with a few

> catching the card's own colour, and optional sparkles at the tips. DiamondLine is the same stone seen from above,

> drawn in hairlines only, for the quiet watermark on the Rank Card. No image, so it costs nothing in app size.

> viewBox 0 0 100 80: table y=8 (x 30–70), girdle y=30 (x 2–98), culet (50, 78). t = facet takes the card's tint.

- L17: `M${x} ${y - r}Q${x} ${y} ${x + r} ${y}Q${x} ${y} ${x} ${y + r}Q${x} ${y} ${x - r} ${y}Q${x} ${y} ${x} ${y - r}Z`
- L35: `${(100 + r * Math.cos(a)).toFixed(1)},${(100 + r * Math.sin(a)).toFixed(1)}`
- L40: `M${at(46, 22.5 + 45 * k)}L${at(96, 22.5 + 45 * k)}`
- L41: `M${at(72, 45 * k)}L${at(96, 45 * k - 14)}M${at(72, 45 * k)}L${at(96, 45 * k + 14)}`
- L63 · d: `M2 30H98M30 8L18 30L50 78L34 30L43.3 8M70 8L82 30L50 78L66 30L56.7 8M34 30L50 8L66 30`

### `src/rank/InputCard.tsx`

108 lines · 29 texts on screen

> The input part of the Rank tab: marks / percentile, paper level and the optional chips. Shrinks to one line after Show.

> Form -> request body, or a short message saying what to fix.

- L12 · category: `GEN`
- L14: `EWS`
- L14: `OBC-NCL`
- L14: `SC`
- L14: `ST`
- L19: `Marks, percentile ya rank mein se koi ek daalo.`
- L23: `Marks −75 se 300 ke beech poore ank mein daalo.`
- L28: `Percentile 0 se 100 ke beech daalo.`
- L33: `Rank 1 se 20,00,000 ke beech poore ank mein daalo.`
- L40: `All branches`
- L40: `${b.length} branches`
- L58 · title: `Your score`
- L61: `Marks (out of 300)`
- L63 · placeholder: `e.g. 180`
- L63 · accessibilityLabel: `Marks out of 300`
- L66: `Percentile`
- L68 · placeholder: `e.g. 97.4`
- L72: `Rank (CRL), scorecard se`
- L74 · placeholder: `e.g. 12000`
- L74 · accessibilityLabel: `All India Rank, CRL`
- L77: `Ek se zyada bhare hain: sabse pakka number chalega. Pehle Rank, phir Percentile, phir Marks.`
- L77: `Koi ek kaafi hai: marks, percentile ya rank.`
- L80: `Paper`
- L87 · label: `Female`
- L88 · label: `PwD`
- L89: `Home state`
- L93 · label: `Show`
- L94 · allLabel: `No home state`
- L96 · title: `Branch`

### `src/rank/JewelFace.tsx`

44 lines · 0 texts on screen

> The face of each Rank tool tile: the tool's own colour from corner to corner (maroon, indigo, teal, blood red, gold or

> violet) with a faceted diamond in its corner. There is no black in it; the page behind stays black. ToolGrid lays the

> gloss, the glass glint and the running edge over it.

> The chosen tile's diamond is brighter and carries two sparkles.

### `src/rank/Medal.tsx`

54 lines · 0 texts on screen

> List positions as coins: 1-3 are gold, silver and bronze medals with a soft glow, 4 onwards a navy coin with a gold rim.

> One SVG circle pair + a text number, so it costs nothing in app size.

> The top three rows get a soft wash in their medal's colour that fades to the right.

### `src/rank/MetalCard.tsx`

157 lines · 5 texts on screen

> The Rank Card, after a quiet black metal membership card: soft graphite fading to black, one faint diagonal sheen,

> a hairline diamond across its right side, a small diamond mark by the name, sparkle-silver serif with a twinkling glint

> and blood-red hairlines. Gradients, SVG and text only, so it costs nothing in app size.

- L30: `JEELIVE.AI`
- L46 · d: `M${c} 0Q${c} ${c} ${size} ${c}Q${c} ${c} ${c} ${size}Q${c} ${c} 0 ${c}Q${c} ${c} ${c} 0Z`
- L118 · label: `WhatsApp`
- L118 · accessibilityLabel: `Card WhatsApp par bhejo`
- L119 · label: `Shortlist ${saved ?? 0}`

### `src/rank/PdfButton.tsx`

63 lines · 11 texts on screen

> PDF for any Rank list: a green "WhatsApp" (the file goes straight to a friend) and a "PDF" (save / print / any app),

> a spinner while the server draws it, then a one-line result.

> `card` = the Rank card above the list: where the phone allows, its photo goes to WhatsApp together with the PDF.

- L13: `📄 Meri college list, JEELIVE.AI (2026 ke official data par). Apni list free mein banao: ${link}`
- L15: `WhatsApp khul gaya, PDF attach hai: bas dost chuno aur bhejo`
- L16: `WhatsApp khul gaya, card ki photo aur PDF dono attach hain: bas dost chuno aur bhejo`
- L17: `${name} taiyaar: list mein WhatsApp chuno aur bhejo`
- L18: `${name} download hui. WhatsApp khul gaya: PDF attach karke bhejo`
- L40 · text: `${await savePdf(path, body)} taiyaar`
- L41: `PDF nahi bani. Dobara try karo.`
- L46 · label: `PDF WhatsApp`
- L47 · accessibilityLabel: `${label} WhatsApp par dost ko bhejo`
- L49 · accessibilityLabel: `${label}. Print karo ya phone mein save karo`
- L52: `Safed A4 PDF: seedha WhatsApp par bhejo, print karo ya phone mein save karo.`

### `src/rank/PercentileChart.tsx`

75 lines · 11 texts on screen

> Percentile chart: 99.9 to 80 percentile, one line open at a time with its 20 most wanted seats.

- L12: `GEN`
- L12: `EWS`
- L12: `OBC-NCL`
- L12: `SC`
- L12: `ST`
- L34 · title: `Percentile chart`
- L40: `PERCENTILE`
- L41: `~ RANK`
- L42: `~ MARKS*`
- L56: `Is percentile par 2026 mein koi seat nahi mili.`
- L61: `*Normal paper mein lagbhag marks. Seats: General list se shuru, bina home state, gender-neutral.`

### `src/rank/ProfileBar.tsx`

147 lines · 36 texts on screen

> "Meri details" at the top of the Rank tab: marks, percentile, rank and category, typed once (all optional).

> Closed it is one baby pink bar ("Add details" + Click, or the saved line + Edit) with a row of lights running round it;

> open it is a small form per exam. Save fills every Rank tool with these values.

- L19: `GEN`
- L19: `EWS`
- L19: `OBC-NCL`
- L19: `SC`
- L19: `ST`
- L24: `${j.marks} marks`
- L24: `${j.pct} percentile`
- L24: `rank ${fmt(Number(j.rank))}`
- L25: `Female`
- L25: `PwD`
- L26: `${p.comedk.marks} marks`
- L26: `rank ${fmt(Number(p.comedk.rank))}`
- L27: `JEE Main: ${jee}`
- L27: `COMEDK: ${comedk}`
- L27: `BITSAT: ${p.bitsat.score}`
- L49: `Meri details: ${profileLine(profile)}. Edit karo`
- L49: `Add details`
- L54: `Meri details`
- L56: `Marks, percentile, rank aur category. Har tool mein pehle se bhare milenge.`
- L58: `Save ho gaya. Har tool mein bhar diya; kisi bhi tool mein alag se badal sakte ho.`
- L62: `Edit`
- L62: `Click`
- L89 · label: `Meri details band karo`
- L90: `Ek baar bharo, sab optional hai. Save karte hi ye har tool mein pehle se bhara milega; kisi bhi tool mein alag se badal sakte ho.`
- L92 · label: `JEE Main`
- L92 · label: `BITSAT`
- L92 · label: `COMEDK`
- L100: `Ek se zyada bhare hain: sabse pakka number chalega. Pehle Rank, phir Percentile, phir Marks.`
- L100: `Jo pata hai wahi bharo, koi ek kaafi hai.`
- L103: `Paper`
- L112: `Home state`
- L119: `COMEDK mein sabki ek hi merit list hai, isliye category nahi lagti. Dono bhare ho to Rank chalegi.`
- L124: `BITSAT mein sirf score chalta hai: percentile, rank aur category nahi lagte.`
- L127 · label: `Save karo`
- L129: `Meri details hatao`
- L131 · allLabel: `No home state`

### `src/rank/RankPredictor.tsx`

252 lines · 40 texts on screen

> Rank predictor (Rank tab, first tile): pick JEE Main or COMEDK, type marks (JEE: category, PwD, paper type) and get the

> expected rank and percentile only. JEE shows all three paper types side by side; COMEDK shows what each analysis says.

> Right under the card: "Is score se colleges dekho" (carries the same score into the College predictor) and WhatsApp.

- L25: `GEN`
- L25: `EWS`
- L25: `OBC-NCL`
- L25: `SC`
- L25: `ST`
- L34: `Marks daalo.`
- L36: `Marks ${min === 0 ? "0" : "−75"} se ${MAX[f.exam]} ke beech poore ank mein daalo.`
- L41: `${q.marks} / 300 marks`
- L41: `${LEVEL[q.level].label} paper`
- L41: `PwD`
- L41: `JEE Main 2026`
- L42: `${q.marks} / 180 marks · COMEDK 2026`
- L110 · label: `JEE Main`
- L110 · label: `COMEDK`
- L112 · title: `Your marks`
- L114: `Marks (out of`
- L117: `e.g. 180`
- L117: `e.g. 110`
- L118 · accessibilityLabel: `Marks out of ${MAX[form.exam]}`
- L122: `Paper`
- L125: `Paper type = aapki shift ka paper kaisa tha (pata na ho to Normal rakho).`
- L130: `COMEDK UGET 2026: 180 sawaal, +1 / 0. Sabki ek hi merit list, isliye category aur paper type nahi lagte.`
- L132 · label: `Predict rank`
- L144 · label: `Is score se colleges dekho`
- L157 · badge: `JEE MAIN 2026`
- L159: `YOUR SCORE`
- L165: `EXPECTED PERCENTILE`
- L168 · label: `RANK (CRL)  ${fmtRange(r.crl)}`
- L175 · title: `Paper type ke hisaab se`
- L179 · accessibilityLabel: `${LEVEL[l.level].label} paper: ${fmtPct(l.percentile)} percentile, rank ${fmtRange(l.crl)}`
- L183: `aapka paper`
- L188: `percentile`
- L192: `rank (CRL)`
- L200: `Same marks par shift ka paper tough tha to percentile zyada aata hai. Kisi bhi row par tap karo, card us paper ke hisaab se badal jayega.`
- L211 · badge: `COMEDK 2026`
- L219: `EXPECTED RANK`
- L222 · label: `PERCENTILE  ${fmtPct(data.percentile)}`
- L225 · title: `3 analyses kya kehte hain`
- L230: `Beech wala andaaza (№`
- L230: `) card par hai; range = sabse achha se sabse kharab andaaza.`

### `src/rank/ResultCard.tsx`

42 lines · 7 texts on screen

> The JEE Main Rank Card: expected rank (CRL) in silver serif, percentile on the blue rule, honest notes and share under it.

- L14: `${result.percentile[0].toFixed(2)} – ${result.percentile[1].toFixed(2)}`
- L17 · badge: `JEE MAIN 2026`
- L19: `YOUR SCORE`
- L25: `EXPECTED RANK · CRL`
- L28 · label: `PERCENTILE  ${pct}`
- L36: `Sirf marks se ye range estimate ka beech ka hissa hai, guarantee nahi.`
- L37: `Category aur PwD rank estimate hain; NTA inki table nahi deta.`

### `src/rank/Rounds.tsx`

154 lines · 22 texts on screen

> Round-wise closing ranks of one college-course: a ladder (R1 to the last round, then last year's final) and the

> branches x rounds grid of the college sheet. Shared by JEE (JoSAA / CSAB / JAC) and COMEDK.

> Every round's closing rank as a blood-red bar; the silver line and soft band are the student's rank (best to worst estimate).

- L26: `ROUND-WISE CLOSING RANK`
- L36: `silver = aapki rank`
- L37: `laal patti = closing rank`
- L46: `${name}: aapki rank ${rounds[sure]} se andar aati hai.`
- L47: `${name}: ${rounds[maybe]} se borderline, aapki range ke andar par pakka nahi.`
- L48: `${name}: aapki rank kisi round ki closing rank tak nahi pahunchi.`
- L57: `2025 mein is seat ka data nahi`
- L57: `JAC ne ye rank publish nahi ki`
- L57: `is round mein allotment nahi`
- L58 · in: `, aapki rank andar`
- L58 · maybe: `, borderline`
- L58 · out: `, aapki rank bahar`
- L60: `aapki rank andar`
- L61: `borderline · aapki range ke andar`
- L62: `aapki rank bahar`
- L63 · accessibilityLabel: ``${label}: ${has ? `closing ${fmt(cell.close!)}` : empty}${state ? said[state] : ""}``
- L69 · width: `${fill * 100}%`
- L71 · left: `${mark! * 100}%`
- L71 · width: `${band * 100}%`
- L72 · left: `${mark * 100}%`
- L76: `open`
- L92: `BRANCH`

### `src/rank/SeatList.tsx`

98 lines · 27 texts on screen

> The JEE college list: a filter panel (college-type segments, branch, PDF), a tap hint, then every college-branch as its

> own card with "Cutoff dekho ›" (25 per page), the pager and the near misses as cards too.

> The 2025 → 2026 stat box of a card (final round, same seat path; a higher closing rank this year = easier): ▼ Aasaan (closing went up), ▲ Tough, ≈ Same; "Naya" when 2025 had no such seat.

- L15: `NIT`
- L15: `IIIT`
- L15: `GFTI`
- L15: `DELHI`
- L19 · label: `2025 SE`
- L19 · value: `Naya`
- L19 · sub: `2025 mein nahi tha`
- L21: `≈ Same`
- L21: `▼ Aasaan`
- L21: `▲ Tough`
- L21 · sub: `${fmt(y25)} → ${fmt(y26)}`
- L32 · a11y: `${seat.college}, ${seat.branch}`
- L37 · sub: ``${seat.branch}${seat.degree ? ` (${seat.degree})` : ""}``
- L39 · label: `CLOSING`
- L39 · sub: `${seat.rank_type} · 2026`
- L40 · label: `ROUND`
- L40 · sub: `jahan seat mili`
- L41 · trendStat(): `${testID}-trend`
- L44 · teaser: `Har round ka cutoff + sab branches`
- L57 · title: `Top college-branch`
- L58: `Top`
- L62 · label: `${k ? k.label : "All"} ${data.reach?.[s] ?? data.counts[s] ?? 0}`
- L72: `Is filter mein 2026 ki koi seat aapki rank tak nahi gayi. Branch ya segment badal kar dekho.`
- L75 · card(): `rank-seat-${(page - 1) * 25 + i}`
- L80: `Page`
- L85 · title: `BAS THODA SA DOOR`
- L85 · sub: `Thode aur marks, aur ye seats bhi aapki`

### `src/rank/ShortlistSheet.tsx`

98 lines · 10 texts on screen

> "Meri shortlist": every college-branch added to Compare (JEE, COMEDK, BITS) in one sheet, with remove, PDF and WhatsApp share.

> WhatsApp sends a Shortlist card photo (drawn off screen, in the Rank card's black metal) with a short caption.

- L30 · title: `Meri shortlist`
- L32: `Abhi kuch save nahi kiya. Kisi bhi college card par “Add to Compare” dabao, wo yahan aa jayega.`
- L38 · label: `${s.title}, ${s.sub}`
- L49 · label: `${s.title} shortlist se hatao`
- L52 · label: `Shortlist card WhatsApp par bhejo`
- L54 · label: `Shortlist ki PDF`
- L63 · badge: `MERI SHORTLIST`
- L65: `${list.length} COLLEGES · 2026 CUTOFF`
- L66: `Meri dream list`
- L77: `aur`

### `src/rank/TargetMarks.tsx`

298 lines · 58 texts on screen

> Target marks (Rank tab tile): pick a college and see, branch by branch, how many marks 2026's closing rank needed —

> JEE Main per paper type and round, COMEDK as the range of the 3 analyses, BITSAT straight from the official cutoff.

> Loads once per screen and caches through re-renders.

- L24: `GEN`
- L24: `EWS`
- L24: `OBC-NCL`
- L24: `SC`
- L24: `ST`
- L77 · label: `JEE Main`
- L77 · label: `BITSAT`
- L77 · label: `COMEDK`
- L87: `College chuno`
- L119 · sub: `${KIND[c.type].label} · ${c.city}, ${c.state}`
- L121 · title: `Aapki details`
- L126 · label: `Female`
- L127 · label: `PwD`
- L128: `Home state`
- L131: `Home state se NIT ki Home-state seat aur JAC Delhi ki Delhi seat khulti hai.`
- L135: `branches · tap karo, har round ka target`
- L136 · label: `Is college ki PDF`
- L137: `Aapke category / state / gender ke liye is college mein 2026 ki koi seat nahi thi.`
- L140: `College chuno, phir har branch ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.`
- L141 · allLabel: `No home state`
- L151 · accessibilityLabel: `${r.branch}: Normal paper ${f.marks.normal} marks`
- L155: `Closing`
- L155: ` · ${r.seats} seats`
- L159: `marks · Normal`
- L162: `Tough paper`
- L162: `+ · Easy paper`
- L162: `percentile`
- L177 · head(): `Round`
- L186: `Marks = us round ki closing tak pahunchne ke liye.`
- L186: ` CSAB rounds CRL par band hote hain.`
- L187: `* JAC ne Upgrade / Spot round ki rank publish nahi ki.`
- L196: `Karnataka`
- L198 · title: `College`
- L200: `Sirf GM (All India) seats. COMEDK mein category se cutoff nahi badalta.`
- L204: `College chuno, phir har course ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.`
- L210 · label: `COMEDK · GM`
- L211: `courses · tap karo, har round ka target`
- L221 · accessibilityLabel: `${r.course}: lagbhag ${f.mid} marks`
- L224: `· GM`
- L229: `marks / 180`
- L232: `3 analyses ki range:`
- L232: `marks`
- L235: `ROUND`
- L236: `CLOSING`
- L237: `MARKS`
- L242: `${c.mid} (${c.marks[0]}–${c.marks[1]})`
- L242: `allotment nahi`
- L252 · title: `Campus`
- L254: `Pilani`
- L254: `Goa`
- L254: `Hyderabad`
- L254: `All campuses`
- L258 · title: `BITSAT target`
- L258: `score /`
- L259 · label: `Target list ki PDF`
- L266: `${y}: ${r.history[k] ?? "—"}`
- L267: `Safe target`
- L271: `2026 cutoff`

### `src/rank/ToolGrid.tsx`

85 lines · 17 texts on screen

> The Rank tab's six tools as Home-style tiles, two per row, on the black page.

> Every tile is its tool's own colour (maroon, indigo, teal, blood red, gold, violet) with a diamond in the corner, a soft

> gloss, a glass glint that crosses from corner to corner and three matching colours running round its edge.

> The chosen tile glows in its form's bright colour, and that colour and white run round its thicker edge: the same colour

> the form below wears.

- L21 · title: `RANK WORLD`
- L21 · value: `marks se rank`
- L22 · title: `CUT OFF`
- L22 · value: `college / branch`
- L22 · badge: `NEW`
- L23 · title: `TARGET MARKS`
- L23 · value: `college ke liye`
- L24 · title: `COLLEGE WORLD`
- L24 · value: `colleges + cutoffs`
- L25 · title: `COLLEGE COMPARE`
- L25 · value: `side by side`
- L26 · title: `DREAM COLLEGE`
- L26 · value: `kitne marks door`
- L36: `${colleges} college`
- L36: `${saved} branch`
- L37: `${dreams} dream chune`
- L47 · accessibilityLabel: `${t.title}. ${value}`

### `src/rank/XLists.tsx`

160 lines · 36 texts on screen

> JEE Advanced and WBJEE in Cut off, Target marks and College compare.

> Cut off: one college's every branch, or one branch's 100 most wanted college-branches, round by round (a score adds the chance).

> Target marks: one college, every branch: the marks its 2026 closing rank needed, round by round.

> College compare: 2-3 colleges side by side for the student's seat path (toughest, Computer Science, easiest branch).

- L24 · sub: `${c.kind} · ${c.city} · ${c.programs} branches`
- L46 · sub: `Top 100 college-branch`
- L49 · title: `Kiska cut off dekhna hai?`
- L50 · label: `College se`
- L50 · label: `Branch se`
- L51: `College chuno`
- L51: `Branch chuno`
- L54: `Score optional hai: daaloge to har row par Safe / Likely / Borderline aur aapke rounds dikhenge.`
- L56 · label: `Cut off dikhao`
- L59: `rows`
- L61: `Aapki details ke liye yahan 2026 ki koi seat nahi thi.`
- L63: ``${r.branch}${r.degree ? ` (${r.degree})` : ""}``
- L63: `${r.branch} · ${r.kind} · ${r.place}`
- L68: `College chuno: uski har branch ka har round ka cut off dikhega.`
- L68: `Branch chuno: us branch ke top 100 college, har round ke cut off ke saath.`
- L70: `College ka naam ya shehar likho`
- L70: `Branch likho, jaise Computer`
- L90 · title: `Aapki details`
- L93: `Marks = JEE (Advanced) 2026 ki official report se, us list ki closing rank par.`
- L93: `Marks = 3 public analyses ka beech wala andaaza (WBJEEB marks-rank publish nahi karta).`
- L97: `branches · tap karo, har round ka target`
- L98: `Aapki details ke liye is college mein 2026 ki koi seat nahi thi.`
- L105: `College chuno, phir har branch ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.`
- L130: ` · ${s.need}+ marks`
- L133 · title: `${m.name} colleges`
- L137 · label: `Compare se hatao`
- L139: `Ek aur college jodo`
- L139: `College jodo`
- L140: `Compare ke liye kam se kam 2 college chuno.`
- L143 · title: `Side by side`
- L145: `Sabse tough branch`
- L145: `Computer Science`
- L145: `Sabse aasaan branch`
- L145: `Branches`
- L148: `College nahi mila`
- L150: ` (CS ${c.cs_count})`

### `src/rank/XParts.tsx`

146 lines · 20 texts on screen

> Shared pieces of the JEE Advanced / WBJEE tools: the details form (category, PwD, gender or West Bengal domicile,

> TFW, score boxes), round-by-round closing cells and one college-branch row. Text only, in the dark Rank look.

> The exam's colleges, branches and rules (loaded once per app run).

- L34 · label: `PwD`
- L35 · label: `Female`
- L36 · label: `West Bengal domicile`
- L37 · label: `TFW eligible`
- L49: `e.g. 180`
- L49: `e.g. 120`
- L51 · placeholder: `e.g. 4500`
- L54 · label: `${cat} rank (optional)`
- L55 · placeholder: `rank card se`
- L56 · label: ``${p.category === "GEN" ? "CRL-PwD" : `${cat}-PwD`} rank (optional)``
- L58 · label: `JEE Main CRL (optional)`
- L59 · placeholder: `JEE Main seats ke liye`
- L61: `Dono bhare hain, to rank se dikhayenge.`
- L73: `+ marks`
- L94: `Final`
- L94: ` · ${trend}: ${fmt(row.y25)}`
- L99 · accessibilityLabel: `${title}, ${sub}`
- L108: `rank se`
- L108: `marks / ${max}`
- L117: `Is score se koi rank list nahi bani.`

### `src/rank/XTools.tsx`

196 lines · 36 texts on screen

> JEE Advanced and WBJEE in the Rank predictor and the College predictor.

> Rank predictor: marks -> every rank list the student is on (JEE Advanced: official 2026 report tables; WBJEE: 3 public analyses).

> College predictor: details + score -> the college-branches in reach (Safe / Likely / Borderline), "bas thoda sa door" ones,

> and any college's every branch, round by round. The server does all the working out (/api/rank/x/...).

- L33 · badge: `${m.name.toUpperCase()} ${m.year}`
- L34: `YOUR SCORE`
- L38: `${r.from_marks ? "EXPECTED" : "YOUR"} ${r.main.label.toUpperCase()}`
- L38: `RANK LIST`
- L39: `List mein nahi`
- L44 · label: `${r.in_reach} OF ${r.total} COLLEGE-BRANCH IN REACH`
- L63: `Marks daalo.`
- L68 · title: `Your marks`
- L72 · label: `Predict rank`
- L73: `${q.marks} marks · ${m.name}`
- L77 · label: `Is score se colleges dekho`
- L80 · title: `3 analyses kya kehte hain`
- L86 · title: `Rank list mein aane ke liye`
- L89: `+ marks`
- L91: `JEE (Advanced) 2026 report: har list ke aakhri rank ke marks.`
- L125 · title: `Your ${m.name} score`
- L130 · label: `Show`
- L135: `In reach = Safe + Likely + Borderline (Borderline pakki nahi).`
- L136 · title: `Top college-branch`
- L136: `Top`
- L138: `All`
- L142: `Is filter mein 2026 ki koi seat aapki rank tak nahi gayi. Branch ya filter badal kar dekho.`
- L143 · row(): `xc-seat-${(page - 1) * 25 + i}`
- L147: `Page`
- L151 · title: `BAS THODA SA DOOR`
- L151 · sub: `Thode aur marks, aur ye seats bhi aapki`
- L156: `Data:`
- L157 · title: `Branch`
- L157 · allLabel: `All branches`
- L164 · accessibilityLabel: `${it.college}, ${it.branch}. Har round ka cutoff`
- L174: `· closing`
- L174: ` · ${trend}: ${fmt(it.y25)}`
- L176: `Har round ka cutoff ›`
- L184: `College`
- L187: `branches`
- L189 · title: ``${r.branch}${r.degree ? ` (${r.degree})` : ""}``

### `src/rank/accent.tsx`

54 lines · 0 texts on screen

> Each Rank tool's form colour: Rank predictor maroon, Cut off teal, Target marks lime, College predictor

> blood red, College compare sky blue. The chosen tile glows in it and the form below wears it (running edge, glossy header band,

> chosen chips, fields and the main button), so the student sees at once which form belongs to the tile they tapped.

> ink = the colour (fills), on = text on it, text = the colour for words, icons and tile glow on black.
>  edge = the colours that run round the form; gloss / glint = the shine on its header band.
>  bar = the score bar after Show in its own look (College predictor: shining purple), with the Edit button in `ink`.

> The tool's colour, but only inside its form panel.

### `src/rank/api.ts`

208 lines · 6 texts on screen

> Rank tab data: everything comes from our server (/api/rank), nothing is bundled in the app.

> Indian grouping: 107693 -> 1,07,693.

- L51: `GET`
- L51: `POST`
- L58: `Rank abhi load nahi hua. Retry dabao.`
- L62: `Network kamzor hai. Retry dabao.`
- L119: `${r[0].toFixed(2)} – ${r[1].toFixed(2)}`
- L207: `${fmt(r[0])} – ${fmt(r[1])}`

### `src/rank/colleges.ts`

38 lines · 0 texts on screen

> Whole colleges added to College compare (college vs college), kept on the phone like the saved branches. Newest first.

> key = JEE institute number, COMEDK code or BITS campus (what the server's college compare needs).

### `src/rank/compareKit.tsx`

38 lines · 0 texts on screen

> Shared look of the College compare tables (branch vs branch, college vs college). Every column fits on the phone

> (no sideways scroll): a full-width label line, then one row of 2–3 equal cells, so each row grows to its tallest cell

> and the columns always stay level. `best` = the column to highlight (the easiest choice).

### `src/rank/controls.tsx`

225 lines · 5 texts on screen

> Small text-only building blocks of the dark Rank tab: section panel, switch, colour tag, toggle chip, remove button and a list picker.

> Section title in the Rank Card's voice: a blood-red hairline, then widely tracked silver caps.

- L31: `${testID}-head`
- L120: `Edit`
- L123 · accessibilityLabel: `${text}. Edit karke doosra number dekho`
- L129: `Doosra number dekhna hai?`
- L182 · accessibilityLabel: `Done`

### `src/rank/pdf.ts`

93 lines · 5 texts on screen

> White A4 PDFs of the Rank lists. The server draws them (so the app does not grow); the phone saves the file and

> either opens the share sheet (Drive, Files, Print...) or goes straight into WhatsApp with the file attached.

- L11: `PDF nahi bani. Network check karke dobara try karo.`
- L12: `JEELIVE-Rank-Card.png`
- L25: `Network kamzor hai. Dobara try karo.`
- L31: `JEELIVE-Rank.pdf`
- L53: `Is phone par PDF share nahi ho paayi. Dobara try karo.`

### `src/rank/profile.ts`

160 lines · 23 texts on screen

> "Meri details" (top of the Rank tab): the student's score and category, typed once. Saving it writes those values into

> every Rank tool's saved form as that tool's starting values. After that each tool is edited on its own: the edit stays

> in that tool and the profile is not touched, until the student saves the profile again.

> Typed text -> the number, null when the box is empty, or the line saying what to fix.

- L20 · category: `GEN`
- L34 · label: `Marks / 300`
- L34 · hint: `e.g. 180`
- L34 · bad: `JEE Main marks −75 se 300 ke beech poore ank mein daalo.`
- L35 · label: `Percentile`
- L35 · hint: `e.g. 97.4`
- L35 · bad: `Percentile 0 se 100 ke beech daalo.`
- L36 · label: `Rank (CRL)`
- L36 · hint: `e.g. 12000`
- L36 · bad: `JEE Main rank 1 se 20,00,000 ke beech poore ank mein daalo.`
- L39 · label: `Marks / 180`
- L39 · hint: `e.g. 110`
- L39 · bad: `COMEDK marks 0 se 180 ke beech poore ank mein daalo.`
- L40 · label: `COMEDK rank`
- L40 · hint: `e.g. 4500`
- L40 · bad: `COMEDK rank 1 se 2,00,000 ke beech poore ank mein daalo.`
- L43 · label: `Score / 390`
- L43 · hint: `e.g. 280`
- L43 · bad: `BITSAT score −130 se 390 ke beech poore ank mein daalo.`
- L64: `EWS`
- L64: `OBC-NCL`
- L64: `SC`
- L64: `ST`

### `src/rank/profileSync.ts`

64 lines · 0 texts on screen

> "Meri details" for one account, the same on the phone and on jeelive.ai (owner, 28 Nov 2026: "Haan, dono jagah ek",

> and kept by the WEBSITE with the student's account: "website se kyu call nahi kr skte?"). The website's door, asked in

> memory/APP_REPLY_V5.md (part 3); the app reaches it through its usual relay with the student's own session:

> GET /api/profile/rank-details                       -> { "rank_details": <profile> | null, "at": <ms, 0 = never> }

> PUT /api/profile/rank-details  { "rank_details": <profile> | null, "at": <ms> }  -> the same answer

> <profile> = { at, jee: { marks, pct, rank, level, category, female, pwd, state }, comedk: { marks, rank }, bitsat: { score } }

> (the browser's rank.profile.v1 shape). null + at = emptied at that time ("Meri details hatao").

> The newer side wins, by `at`, except the student's own change on this phone: it always goes up (stamped just after

> the account's copy, so a phone whose clock is behind does not lose it), also when it was made without a line (it

> waits, marked, for the next look). Signed out, or before the door exists (404), everything stays on the phone exactly

> as before; a missing door is asked for again after 6 hours. Another account's details on this phone never go to an

> account, and a profile typed before signing in goes to the account only when the account has none yet.

> On opening the Rank tab (at most every 5 minutes) and right after the student's own save or removal (`own`).
>  Never throws.

### `src/rank/share.ts`

77 lines · 32 texts on screen

> What goes out when a Rank card is shared: the card's photo (see src/shareCard.ts) with a short caption and the student's

> own link. `fallback` is the full text, used where a photo cannot be made (an older app build, a browser without sharing).

- L9: `2026 ke data par estimate, guarantee nahi.`
- L10: `Apna rank aur college free mein dekho 👉 ${link}`
- L12: `${r.percentile[0].toFixed(2)} – ${r.percentile[1].toFixed(2)}`
- L20: `Expected percentile: ${pctText(r)}`
- L28 · pack(): `JEELIVE-Rank-Card.png`
- L28: `🎯 Mera JEELIVE.AI Rank Card · JEE Main 2026`
- L28: `Expected rank (CRL): ${fmtRange(r.crl)}`
- L36 · pack(): `JEELIVE-BITSAT-Card.png`
- L36: `🎯 Mera JEELIVE.AI Rank Card · BITSAT 2026`
- L36: `Score: ${r.score} / ${r.max}`
- L37: `2026 cutoff se ${r.cleared_all} / ${r.total_all} BITS programs clear`
- L42: `${r.in_reach} / ${r.total} GM college-course pahunch mein`
- L48 · pack(): `JEELIVE-COMEDK-Card.png`
- L48: `🎯 Mera JEELIVE.AI Rank Card · COMEDK 2026`
- L49: `${r.from_marks ? "Expected rank" : "Rank"} (GM): ${fmtRange(r.rank)}`
- L53 · pack(): `JEELIVE-Rank-World.png`
- L53: `🎯 Mera JEELIVE.AI Rank World · COMEDK 2026`
- L54: `Expected rank: ${fmtRange(d.rank)}`
- L54: `Percentile: lagbhag ${fmtPct(d.percentile)}`
- L56: `🎯 Mera JEELIVE.AI Rank World · JEE Main 2026`
- L56: `Rank (CRL): ${fmtRange(r.crl)}`
- L57: `Percentile: ${fmtPct(r.percentile)}`
- L58: `${r.cat_rank.label}: ${fmtRange(r.cat_rank.range)}`
- L59: `${r.pwd_rank.label}: ${fmtRange(r.pwd_rank.range)}`
- L60: `Paper type ke hisaab se:`
- L61: `${LEVEL[l.level].label}: ${fmtPct(l.percentile)} percentile · rank ${fmtRange(l.crl)}`
- L69 · pack(): `JEELIVE-Shortlist.png`
- L69: `⭐ Meri college shortlist (JEELIVE.AI)`
- L69: `${list.length} colleges, 2026 cutoff ke saath`
- L74: `🎯 Mera JEELIVE.AI Rank World · ${name} 2026`
- L75: `${r.main.label}: ${fmtRange(r.main.range)}`
- L75: `${l.label}: ${fmtRange(l.range)}`

### `src/rank/shortlist.ts`

77 lines · 8 texts on screen

> Saved college-branches (JEE, COMEDK, BITS programs) for College compare and the shortlist, kept on the phone so they open

> instantly and offline. Added from a College predictor card ("Add to Compare") or from a college's branch list in Compare.

> `jee` = how the server finds a JEE seat added from a college's branch list (a predictor card carries the full `seat`).

- L41 · sub: ``${s.branch}${s.degree ? ` (${s.degree})` : ""}``
- L42 · line: `Closing ${fmt(s.close)} ${s.rank_type} · ${s.round} · ${s.path}`
- L46 · line: `BITSAT 2026 cutoff ${b.cutoff} / 390`
- L58 · sub: ``${r.branch}${r.degree ? ` (${r.degree})` : ""}``
- L59 · line: `Closing ${fmt(r.final.close)} ${r.rank_type} · ${r.final.label} · ${r.path}`
- L63 · line: `COMEDK 2026 closing ${fmt(r.final.close)} · ${r.final.label} · GM`
- L66 · line: `BITSAT 2026 cutoff ${r.cutoff} / 390`
- L75 · line: `COMEDK 2026 closing ${fmt(c.close)} · ${c.round} · GM`

### `src/rank/tones.ts`

41 lines · 23 texts on screen

> Colour coding for the Rank tab: chance tags, college types, paper level and the three section strips.

- L7 · label: `Safe`
- L8 · label: `Likely`
- L9 · label: `Borderline`
- L13 · label: `NIT`
- L14 · label: `IIIT`
- L15 · label: `GFTI`
- L16 · label: `Delhi`
- L20 · label: `Tough`
- L21 · label: `Normal`
- L22 · label: `Easy`
- L25 · GEN: `General`
- L25 · EWS: `EWS`
- L25: `OBC-NCL`
- L25 · SC: `SC`
- L25 · ST: `ST`
- L28 · ios: `Georgia`
- L28 · default: `Georgia, 'Times New Roman', serif`
- L31 · label: `Pilani`
- L32 · label: `Goa`
- L33 · label: `Hyderabad`
- L37 · label: `JEE`
- L38 · label: `BITSAT`
- L39 · label: `COMEDK`

### `src/rank/xApi.ts`

100 lines · 9 texts on screen

> JEE Advanced and WBJEE on the Rank tab: every number comes from our server (/api/rank/x/{adv|wb}/...), nothing is bundled.

> One saved set of details per exam (category, PwD, gender / West Bengal domicile, TFW, score) is shared by all five tools,

> so a student types it once and every tool answers for the same student.

- L9 · label: `JEE Adv`
- L9 · label: `WBJEE`
- L50 · category: `GEN`
- L86: `Category rank`
- L86: `PwD rank`
- L86: `JEE Main rank`
- L87: `${label}: 1 se upar poora ank daalo.`
- L90: `Marks ${m.score.marks_min} se ${m.max_marks} ke beech poore ank mein daalo.`
- L97: `Marks ya rank mein se koi ek daalo.`

## The browser arena's switches

### `src/arenaGate.tsx`

22 lines · 0 texts on screen

> In the browser arena (Rapid Fire only) a screen outside Rapid Fire is never even mounted, so it draws and reads

> nothing, while the guard in app/_layout.tsx sends the student to the lobby (testing agent, iteration 193: a typed

> /api/arena/(tabs) or /api/arena/live used to mount Home or Live for a moment and read the website). The same holds for

> a Rapid Fire guest anywhere (src/guestMode.ts). For everyone else every screen is mounted exactly as before.

### `src/arenaMode.ts`

53 lines · 2 texts on screen

> The browser arena: the web build served by our server under /api/arena, Rapid Fire only.

- L29: `Rapid Fire · JEELIVE.AI`
- L32: `html{background:${arena.bg} radial-gradient(ellipse at 50% 0,${arena.bgTop},${arena.bg} 55%,${arena.bgDeep});min-height:100%} ⏎ body{max-width:${COLUMN}px;width:100%;margin:0 auto!important;transform:translateZ(0);box-shadow:0 0 80px ${arena.vignette}}`

## Stories (app/stories, src/stories, and the shine its cards use)

### `app/stories/[id].tsx`

54 lines · 0 texts on screen

> One of Home's stories, full screen (src/stories). Closing goes back to where it was opened; a story's button opens

> its feature in the viewer's place, so Back from there returns to Home. The row and the 12-hour edition are read once,

> so a change the owner saves meanwhile never reorders the stories under the student's thumb, and a story being watched

> at 12 o'clock does not change half-way (the new edition shows the next time the viewer opens). A link to a story that

> is not in the row (an old or mistyped one) goes to Home.

### `src/analysis/Shine.tsx`

141 lines · 2 texts on screen

> The shine of the Analysis screen's section pills and report card, of My Tests' tabs, of the All India cards and of the

> Rank tab's tool tiles and forms: a running coloured edge, a soft gloss on the upper half and a glass glint that crosses

> on the diagonal. A face given two `tones` also keeps changing them over; a face with its own `backdrop` is never

> recoloured. Same engine as Rapid Fire's glitter ring: CSS animations on the UI thread (plain CSS on the web), moving

> and fading only, so the screen stays light.

> Under Reduce Motion, or while the screen is covered or hidden, everything rests and the edge is a still coloured slope.

> On a phone that cannot keep up it calms by itself (./smooth.ts): only the glint crosses, or nothing moves.

> Wraps a face in the running coloured edge and gives it the gloss and the glint.
> `tones` = the face's own colours, corner to corner (they change places as time passes); a face that already has its own
> picture passes it as `backdrop` and is left exactly as it is. `edge` = the colours that run round it (the five by
> default; a face with `ring` 0 has no edge); `gloss` and `glint` are each drawn only when given; `face` = how the face
> lays out what is inside it; `band` = how wide the glint is; `corner` = the glint goes
> from one corner to the opposite one (for a big card); `fill` = stretch to the height of the row it sits in; `delay`
> staggers neighbours; `rest` holds everything still; `dots` = a dotted edge: the rim is painted in this colour and the
> running colours show only through a row of round holes in it, like a string of lights.

- L29: `M12 0 C12.8 7 17 11.2 24 12 C17 12.8 12.8 17 12 24 C11.2 17 7 12.8 0 12 C7 11.2 11.2 7 12 0 Z`
- L51 · rotate: `${Math.round(Math.atan2(rh, rw) * 180 / Math.PI)}deg`

### `src/stories/Glow.tsx`

51 lines · 0 texts on screen

> The two big soft lights that drift very slowly over a story's world (Stories 2.0, plan/plan.md "jewel-box"). Drawn,

> never a picture; they only move and never change size, so the page stays light. Still under Reduce Motion, on a phone

> that cannot keep up, while the viewer is not in front (useStill), or on a story that is not the one in front (rest).

### `src/stories/JewelCard.tsx`

116 lines · 0 texts on screen

> A live story's slide as a jewel tile (Stories 2.0, plan/plan.md "jewel-box"): the Rank tab's tile family made big. The

> story's two colours from corner to corner (a Rank slide: that tool's own jewel, with the diamond in its corner), gloss

> on the upper half, a glint that crosses corner to corner, and a thin edge of the story's colours that keeps running.

> A title that starts with a number shows that number big, counting up from 0. The card rises 12 points as it comes.

> Reduce Motion or a phone that cannot keep up: everything still (Shine and useLowMotion decide, as on the Rank tab).

> The rise runs only on the story in front: measured on a turned side of the cube (a neighbour drawn ahead), the web

> kept that squeezed width on the card, so the card is drawn afresh (no rise) there and rises once it is in front.

> "30 asli papers" → 30 and "asli papers"; a title without a leading number has no big number.

### `src/stories/Ring.tsx`

78 lines · 1 texts on screen

> The moving ring of a story not opened today (plan SR1, Instagram look): Instagram's five ring colours blended into one

> smooth gradient, no gaps, turning in one continuous circle; a glossy sheen on the face and a light ray that crosses

> from the upper corner to the lower one now and then. All rings share one clock (two shared values on the UI thread:

> no re-renders); it stops while Home is not in front, while the app is in the background, and never starts when the

> phone asks for reduced motion (the ring then stands still, same colours).

- L41 · rotate: `${clock.spin.get() * 360}deg`

### `src/stories/SlideCard.tsx`

27 lines · 0 texts on screen

> The body of one slide, between the story's name and its two buttons: a live story's jewel tile

> (src/stories/JewelCard.tsx) or a coming-soon story's picture, gold pill and exam date (src/stories/SoonCard.tsx).

> Drawn (the picture aside), so a slide is ready the moment its numbers are. Its room: below the bars and the name

> (72 + the top inset) and above the two buttons (136 + the bottom inset, the viewer's foot, and 8 to spare).

> front: this story is the one in front (its neighbours are drawn on the cube's turned sides).

### `src/stories/SoonCard.tsx`

86 lines · 10 texts on screen

> A coming-soon story's slide (Stories 2.0, plan/plan.md pocket 5): on top (about 45% of the page) the exam's picture,

> with rounded corners, melting into the page's colour below; until the picture has arrived (it is kept on the phone

> after the first time) a drawn scene in the story's colours stands in its place, never an empty box. Below it

> "IT'S COMING SOON" in a shining gold pill with soft sparkles ("IT'S TODAY" on the day, none once it is over), the

> exam's name in big letters, and its date: the days

> to go as the biggest number, "today", "over", or "not announced yet". The words are all the app's own; the picture

> has none.

- L45: `IT'S TODAY`
- L45: `IT'S COMING SOON`
- L53: `din baaki`
- L55: `Exam:`
- L57: `Aaj exam hai`
- L58: `· All the best!`
- L60: `Exam ho gaya`
- L61: `ko hua. Ab cut off aur colleges dekho.`
- L63: `Tareekh abhi announce nahi hui`
- L64: `Official tareekh aate hi yahan ulti ginti dikhegi.`

### `src/stories/StoriesRail.tsx`

65 lines · 2 texts on screen

> Home's Stories row (plan/plan_contacts_stories.md, B1; Stories 2.0 plan/plan.md §1): the nine stories in the owner's

> order, each a round ring that opens its story full screen. Moving 5-colour ring = not opened in this 12-hour edition

> (all nine, "Jaldi aa raha" ones too, with their badge), grey = opened. At 12 o'clock the rings light up again in

> place. Its height never changes, so Home never jumps; the built-in row is drawn until our server's order arrives.

- L41 · accessibilityLabel: `${story.name} story${soon ? ", jaldi aa raha" : ""}${seen ? "" : ", nayi"}`
- L45: `JALDI`

### `src/stories/StoryPage.tsx`

114 lines · 0 texts on screen

### `src/stories/Viewer.tsx`

208 lines · 5 texts on screen

> The full-screen stories, Instagram's way: tap right = next, tap left = back, hold = pause, swipe sideways = the next

> story with a cube turn, swipe down = close, swipe up = the slide's button. Every move runs on the UI thread; only the

> story in front and its two neighbours are drawn.

- L135: `${story.name}: ${slide?.title ?? ""}`
- L136 · label: `Agli slide`
- L136 · label: `Pichhli slide`
- L147 · accessibilityLabel: `Story band karo`
- L188 · rotateY: `${Math.max(-1, Math.min(1, p)) * 90}deg`

### `src/stories/config.ts`

136 lines · 7 texts on screen

> Home's Stories row (plan/plan_contacts_stories.md). Our server (GET /api/app/stories, backend/stories.py) orders,

> names and switches the nine stories; the app knows what each one opens. Until the server has answered once, the

> built-in row is drawn, so Home never jumps; after that the last answer is kept on the phone.

> The row in the owner's order, without the hidden ones.

- L64 · label: `Rapid Fire kholo`
- L65 · label: `Papers dekho`
- L66 · label: `Mocks kholo`
- L67 · label: `Bloodline kholo`
- L68 · label: `Wing Fire kholo`
- L69 · label: `Chapters kholo`
- L77: `stories ${r.status}`

### `src/stories/edition.ts`

90 lines · 0 texts on screen

> Stories 2.0, pocket 1 (plan/plan.md §1): one 12-hour edition for every student, starting at 00:00 and 12:00 India

> time. Our server says which edition it is and what time it is, in the same answer that brings the row

> (GET /api/app/stories). The phone keeps the difference from its own clock, so a phone with a wrong clock, or one that

> is offline, still shows the right edition. Once the server's time is known the edition never goes back. While the

> row is on screen a timer turns the edition over at 12 o'clock, so the rings light up again in place.

> Our server's answer: its time (ms) and edition, and when this phone sent the request and got the answer.

### `src/stories/examDate.ts`

28 lines · 13 texts on screen

> Stories 2.0, pocket 5 (plan/plan.md): an exam's date on its coming-soon story, by India's calendar and our server's

> clock (src/stories/edition.ts), so a phone with a wrong clock still counts right. Four states: not announced yet

> (no date: the owner has not written one), so many days to go, the exam is today, the exam is over.

- L5: `Jan`
- L5: `Feb`
- L5: `Mar`
- L5: `Apr`
- L5: `May`
- L5: `Jun`
- L5: `Jul`
- L5: `Aug`
- L5: `Sep`
- L5: `Oct`
- L5: `Nov`
- L5: `Dec`
- L19 · date: `${d} ${MONTHS[mo - 1]} ${y}`

### `src/stories/parts.ts`

221 lines · 117 texts on screen

> Each live story's content (Stories 2.0, plan/plan.md §2): its hero, the half-done thing if any, and its spotlight

> pool, from the same reads (and the same keys) as the screens they open, so what Home already warmed shows at once and

> a tap lands on a screen that is already filled. A pool holds only what this student has data for, so a spotlight is

> never empty; with nothing done yet the words are a first step instead.

- L21 · label: `Rapid Fire kholo`
- L22 · label: `Gang kholo`
- L31 · eyebrow: `TUMHARA FRIEND CODE`
- L31: `Friend Code`
- L31 · subtitle: `Dost ko bhejo: Rapid Fire → Gang → code daalo.`
- L32 · eyebrow: `RAPID FIRE · GANG`
- L32 · title: `Apni Gang banao`
- L32 · subtitle: `Dosto ke saath Gang, Cups aur Match Rooms.`
- L34 · eyebrow: `1V1 CHALLENGE`
- L34 · title: `Dost ko 1v1 challenge karo`
- L34: `${online[0].name} abhi online hai.`
- L34: `Rapid Fire mein kisi bhi dost ko 1v1 bulao.`
- L34 · label: `Challenge karo`
- L35 · title: `Pehle ek dost jodo`
- L35 · subtitle: `Friend Code bhejo, phir 1v1 challenge karo.`
- L37 · eyebrow: `ONLINE DOST`
- L37 · title: `${online.length} dost abhi online`
- L37 · sub: `Level ${p.level}`
- L40 · eyebrow: `RAPID FIRE · DOST`
- L41: `${online.length} dost online hain`
- L41: `${items.length} dost jude hain`
- L41: `Dost jodo, saath khelo`
- L42: `Kisi bhi dost ko 1v1 Rapid Fire mein challenge karo.`
- L42: `Apna Friend Code bhejo. Jo judenge, woh yahan dikhenge.`
- L43 · label: `Dost`
- L43 · label: `Online`
- L51: `${p.exam_date} · Shift ${p.shift}`
- L65 · eyebrow: `SABSE NAYE PAPERS`
- L65: `JEE Main ${years[0]}`
- L65: `Naye papers`
- L65 · sub: `${p.count} sawal · ${p.minutes} min`
- L66 · eyebrow: `SAAL-WISE`
- L66 · title: `${years.length} saal ke papers`
- L66 · subtitle: `Har saal ki har shift, asli paper.`
- L69 · eyebrow: `AAJ KA PAPER`
- L69 · subtitle: `${p.count} sawal · ${p.minutes} min · ${p.maximum} marks`
- L71 · eyebrow: `KITNE KIYE`
- L71: `${done} papers kiye`
- L71: `Abhi 0 papers kiye`
- L71: `Baaki papers bhi pakdo.`
- L71: `Pehla paper aaj shuru karo.`
- L72 · label: `Kiye`
- L72 · label: `Baaki`
- L72 · label: `Papers`
- L75 · eyebrow: `JEE MAIN · ASLI PAPERS`
- L75 · title: `${d.total} asli papers`
- L76: `Pehla paper shuru karo. Har shift ka asli paper.`
- L76: `${years[years.length - 1]} se ${years[0]} tak, har shift ka paper.`
- L76: `Har shift ka asli paper.`
- L77 · label: `Saal`
- L79 · eyebrow: `ADHOORA PAPER`
- L79 · subtitle: `Jahan chhoda tha, wahin se shuru.`
- L79 · label: `Wapas shuru karo`
- L87: `−${-v}`
- L101 · eyebrow: `AGLA MOCK`
- L101: `BITSAT Mock`
- L101: `${start.count} sawal, asli BITSAT jaisa.`
- L101 · label: `Shuru karo`
- L102: `${done} mocks kiye`
- L102: `Abhi 0 mocks kiye`
- L102: `${left} baaki. Agla aaj hi do.`
- L102: `Pehla full mock aaj do.`
- L103 · label: `Mocks`
- L106 · eyebrow: `FULL MOCK KA PATTERN`
- L106: `${shape.count} sawal · ${mins} min`
- L106: `${shape.count} sawal`
- L107: `Har sahi par ${signed(r.correct)}, har galat par ${signed(r.wrong)}.`
- L108 · label: `Sawal`
- L108 · label: `Minute`
- L108 · label: `Marks`
- L112 · eyebrow: `BITSAT · FULL MOCKS`
- L112 · title: `${total} full mocks`
- L112: `Asli BITSAT jaisa paper, asli time ke saath.`
- L112: `Pehla mock shuru karo. Asli BITSAT jaisa paper.`
- L115 · eyebrow: `ADHOORA MOCK`
- L115 · subtitle: ``${resume.count ? `${resume.count} sawal · ` : ""}jahan chhoda tha wahin se``
- L115 · label: `Jaari rakho`
- L128 · subtitle: `${t.promise}. Mocks jaldi khulenge.`
- L132 · title: `Mock ${next.n}`
- L132 · subtitle: `${story.name} ka agla paper tayaar hai.`
- L133 · eyebrow: `BEST VS TARGET`
- L133: `${bestN} / ${best.max}`
- L133: `Target ${t.target}`
- L134: `Pehla mock do, phir yahan best score dikhega.`
- L134: `Target ${t.target} paar. Ab aur upar.`
- L134: `Target ${t.target} se ${t.target - bestN} marks door.`
- L135 · label: `Best`
- L135 · label: `Target`
- L136 · eyebrow: `WEIGHTAGE PRECISED MOCK`
- L136 · title: `Apna naya paper`
- L136 · subtitle: `Sabse zyada aane wale chapters par, sirf tumhare liye.`
- L136 · label: `Paper banwao`
- L139: `${t.promise}. Pehla mock aaj do.`
- L140 · label: `Mocks kiye`
- L140 · value: `${done}/${MOCKS}`
- L148: `Physics`
- L148: `Chemistry`
- L148: `Mathematics`
- L148: `Maths`
- L161 · label: `Physics chapters`
- L163 · eyebrow: `CHAPTER-WISE`
- L163 · subtitle: `${counts[s] || d.items.length} chapters, har chapter ka apna test.`
- L164 · label: `${short} chapters`
- L166 · eyebrow: `PHYSICS · KITNE BAAKI`
- L166 · title: `${left.length} chapters baaki`
- L166: `Ek-ek karke sab pakdo.`
- L166: `Pehla chapter test aaj do.`
- L170 · eyebrow: `JEE MAIN · CHAPTER-WISE`
- L170 · title: `${sum || d.items.length} chapter tests`
- L170 · subtitle: `Ek chapter, ek test. Kamzor chapter pakdo.`
- L173 · eyebrow: `ADHOORA CHAPTER TEST`
- L173: `Chapter test`
- L197: `${name} Mock`
- L197: `${start.count} sawal, asli ${name} jaisa.`
- L208 · eyebrow: `${name.toUpperCase()} · FULL MOCKS`
- L208: `Asli ${name} jaisa paper, asli time ke saath.`
- L208: `Pehla mock shuru karo. Asli ${name} jaisa paper.`

### `src/stories/rankSlide.ts`

61 lines · 24 texts on screen

> Stories 2.0, pocket 3 (plan/plan.md §4): each story's Rank slide and Rank button, one tool per 12-hour edition, from

> the tools the Rank tab really has for the story's exam. The tool comes from the edition and the story's place in the

> row: two stories side by side of the same exam never show the same tool, and no story shows the same tool in two

> editions running (when its exam has more than one).

> A coming-soon story's two Rank tools this edition: the edition's one and the next in its exam's list.

- L14 · jee: `JEE Main`
- L14 · bitsat: `BITSAT`
- L14 · comedk: `COMEDK`
- L14 · adv: `JEE Advanced`
- L14 · wb: `WBJEE`
- L28 · label: `Rank predict karo`
- L28 · title: `Marks se rank jaano`
- L28: `${e} ke marks daalo, expected rank turant.`
- L29 · label: `Cut off dekho`
- L29 · title: `Kis college ka kitna cut off?`
- L29: `${e} ke har round ka cut off, college ya branch se.`
- L30 · label: `Target marks dekho`
- L30 · title: `Dream seat ke liye kitne marks?`
- L30: `College chuno, dekho ${e} mein kitne marks chahiye.`
- L31 · label: `Colleges dekho`
- L31 · title: `Apne score se colleges dekho`
- L31: `${e} score se Safe, Likely aur Borderline seats.`
- L32 · label: `Colleges compare karo`
- L32 · title: `Do colleges, side by side`
- L32: `Branch, cut off aur seats ek saath milao.`
- L33 · label: `Dream college chuno`
- L33 · title: `Dream college kitna door?`
- L33: `Dream college chuno, dekho kitne marks door hai.`
- L58 · eyebrow: `RANK · ${c.name}`

### `src/stories/seen.ts`

46 lines · 0 texts on screen

> Which stories this phone has opened, for each 12-hour edition (src/stories/edition.ts): every ring, "Jaldi aa raha"

> ones too, lights up again in a new edition. The mark also holds the story's state, so a story the owner turns from

> "Jaldi aa raha" to live is new at once; a new name alone changes nothing. Nothing personal: kept on the phone only.

### `src/stories/slides.ts`

98 lines · 9 texts on screen

> What a story shows (Stories 2.0, plan/plan.md §2–3): up to four slides — its hero; "tumhara agla kadam" when

> something is left half-done (always before the rest); one spotlight from the story's own pool, a different one each

> 12-hour edition; and the edition's Rank slide. Every slide has two buttons: on top the slide's own feature, below

> the edition's Rank tool; the Rank slide turns them round.

> The slides in order, both buttons on each. The owner's card for this edition, if any, is the spotlight.

- L39: `${state.days} din baaki`
- L39: `Aaj exam hai`
- L40: `Exam ho gaya`
- L40: `Tareekh abhi announce nahi hui`
- L42 · title: `${exam} · ${said}`
- L44: `${BACKEND}/api/app/stories/art/${story.id}?v=${encodeURIComponent(sha)}`
- L50 · eyebrow: `JEELIVE`
- L50 · subtitle: `Ek tap mein seedha wahin.`
- L71 · eyebrow: `JEELIVE SE`

### `src/stories/taps.ts`

21 lines · 0 texts on screen

> Counts one story open or button tap on our server (backend/stories.py POST /api/app/stories/tap): only the story,
>  the button and an owner card's id; no student, no name. Nothing is sent when the student has turned analytics off
>  (Settings > Privacy keeps "jl_optout"; read here each time, as taps are few, so it is right from the first tap).


# Appendix B — Every server module: its notes, fixed values and texts

Every server module of the three features: 30 modules, 173 notes, 734 texts. The notes are the developers' own words in the code (Python docstrings), copied as they are. The fixed values are the numbers and tables the rules use, copied from the code by its own parser (`ast`): a timer, a reward, a limit is what it says here.

## Rapid Fire on JEELIVE's server

### `backend/sprints.py`

248 lines · 0 fixed values · 2 notes · 8 texts

> Solo Rapid Fire sprints: deal a round (fresh, weak chapter, weak subtopics, missed cards again), finish it, history.

**What each part does** (the code's own notes):

- `finish` (L132): Closes a sprint with the student's answers and pays it once. A sprint already closed answers as it did then.
- `rf_offline` (L187): A Solo Sprint the phone dealt from its own copy of the cards (rf_bank.py) and played without the server: it is written and closed here in one go. The same request_id is the same sprint, so a phone may send it again until it hears the answer. No arena seat is asked for: the round is already over.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L90: `Diagram sprints are archived in this app.`
- L100: `No weak subtopics yet. Play a few sprints or matches and your Weak Topic Sprint builds itself.`
- L101: `Weak Topic Sprint · {len(topics)} subtopic{('s' if len(topics) > 1 else '')}`
- L107: `No missed cards left here. Play a sprint to build your revision list.`
- L120: `No reviewed cards are available for this selection yet.`
- L169: `This sprint ran out of time. Start a new one.`
- L182: `Session not found.`
- L199: `These cards are no longer in the bank.`

### `backend/scope.py`

75 lines · 6 fixed values · 3 notes · 7 texts

> What a round is played on: picks, each a whole subject or one chapter. "PCM Mixed" is the three whole subjects.
> Since 27 Nov 2026 a student may tick any number of chapters; a list of up to 5 picks is stored, named and matched exactly as before.

**Fixed values** (as written in the code):

```
L9    ORDER = ("Physics", "Chemistry", "Mathematics", "English", "Logical Reasoning")
L10   SHORT = {"Physics": "Physics", "Chemistry": "Chemistry", "Mathematics": "Maths", "English": "English", "Logical Reasoning": "Reasoning"}
L11   CLASSIC_PICKS = 5
L12   MAX_PICKS = 150
L14   CARD_COUNTS = (30, 50, 100)
L15   CARD_SECONDS = 20
```

**What each part does** (the code's own notes):

- `normalise` (L24): One tidy list: no repeats, a whole subject swallows its own chapters, always in the same order.
- `scope_fields` (L52): The fields every sprint, match, room and cup stores. `subject` and `chapter` stay for older readers.
- `stored_scope` (L65): The scope fields of a stored room or match (older ones have only a subject and a chapter).

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L9: `Logical Reasoning`
- L35: `Pick up to {MAX_PICKS} subjects or chapters.`
- L43: `PCM Mixed`
- L47: `{len(chapters)} chapters ·`
- L48: `{chapters[0]} +{len(chapters) - 1} more`
- L49: `Mixed {whole[0]} +{len(picks) - 1} more`
- L54: `{p['subject']}:{p['chapter'] or '*'}`

### `backend/rapid_deck.py`

115 lines · 1 fixed values · 5 notes · 2 texts

> Balanced decks: cache only selection metadata; fetch 30 authoritative cards.

**Fixed values** (as written in the code):

```
L9    KINDS = {'ydse', 'ellipse', 'charged_ring'}
```

**What each part does** (the code's own notes):

- `selection_pool` (L16): One subject's playable cards, by chapter: {chapter: [[card id, short prompt fingerprint], ...]}. Kept small on purpose (a third of the size of one row per card with a full fingerprint) so every subject stays in memory.
- `seen_cards` (L29): Cards this student met in their recent rounds (solo sprints and matches): dealt again only after the unseen ones.
- `choose` (L39): Every pick (a whole subject or one chapter) gets an even share; inside a whole subject every chapter does. No prompt twice. Inside each chapter the cards in `avoid` (already seen by this student) come last. Only the chapters a round really draws from are touched: a 30-card round never shuffles a 5,000-card subject.
- `draw` (L52): One more card of this chapter, in random order, unseen cards first. None once the chapter is used up.
- `fresh_deck` (L89): `picks` (whole subjects or chapters) wins over the single subject and chapter. With `uid`, unseen cards come first.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L85: `This selection has {len(picked)} unique quick-recall cards. Add another chapter or choose fewer cards for a {count}-card round.`
- L115: `The question bank changed. Please start this round again.`

### `backend/card_bank.py`

140 lines · 5 fixed values · 0 notes · 2 texts

> The Rapid Fire question bank: card files on disk -> `rf_cards` (synced every minute by content hash) and the public catalog.

**Fixed values** (as written in the code):

```
L20   CARDS_DIR = ROOT_DIR / 'rapidfire' / 'cards'
L21   MAX_ROUND = max(CARD_COUNTS)
L47   CARD_HASHES = {}
L48   CARD_KEYS = {}
L49   CARD_STAT = {}
```

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L36: `JEE Main`
- L135: `Full-bank quick-recall suitability pass completed. Answer time is an editorial estimate, not a student timing guarantee.`

### `backend/rf_bank.py`

109 lines · 2 fixed values · 1 notes · 2 texts

> The Rapid Fire cards a phone keeps for itself (27 Nov 2026).
>
>   GET /api/rf/bank?exam=JEE                               the list: one part per subject, with the hash of its bytes
>   GET /api/rf/bank/part?exam=JEE&subject=Physics&h=<hash>  one subject's playable cards, the ones a sprint deals from
>
> The app asks for the list when it opens and fetches only the parts whose hash it does not have. With the cards on the
> phone a Solo Sprint is dealt there: at once on a slow line, and with no line at all (the round comes up afterwards,
> POST /api/rf/sessions/offline in sprints.py). Signed-in students only, like every /api/rf door, and shed first when the
> server is packed (load_guard.BACKGROUND): nothing here is urgent.
>
> A part is built once per server copy and kept gzipped in memory (JEE: under 2 MB in all). Whether the cards changed is
> looked at at most once a minute, from two things that are already at hand: the card files' own hashes (rf_meta
> "card_files", written by card_bank.sync_cards: a card's words changed) and the ids a sprint deals from right now
> (rapid_deck.selection_pool, kept in memory there: a card was added or retired). So the 16,000 cards are read again only
> when something really changed (and in any case every half hour).

**Fixed values** (as written in the code):

```
L32   KEEP = ("id", "chapter", "topic", "prompt", "formula", "options", "answer", "explain")
L33   CHECK_SECONDS, REBUILD_SECONDS = 60, 1800
```

**What each part does** (the code's own notes):

- `pack` (L38): One subject's part: the same cards in the same order give the same bytes, so every server copy says the same hash.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L104: `No such part.`
- L106: `The cards changed. Ask for the list again.`

### `backend/rf_guest.py`

101 lines · 5 fixed values · 1 notes · 4 texts

> Rapid Fire guests (owner, 7 Dec 2026: Rapid Fire never asks anyone to sign in; plan/plan.md "Rapid Fire bina sign-in").
>
> A guest is a player with no JEELIVE.AI account, shown everywhere as "Guest N". N comes from one counter that only goes
> up, so a number is never given twice. The device keeps a random secret (never in a link, never in a log); only its
> SHA-256 is kept here. The same secret brings back the same guest and number, so a browser or an app install keeps its
> Guest number, also after a sign-out. Signing in or up is a fresh start: the guest's games stay with the Guest number.
>
> A guest gets the same short Rapid Fire grant as a student (rf_access, marked `guest: True`); the guard in rf_access.py
> keeps friends, gangs, Dream, Mission and notifications for students. One network may make GUESTS_PER_HOUR new guests
> in an hour; coming back with a kept secret is never limited. Every score is still worked out by the server from the
> answer key (sprints.finish, duels, daily, cups), for guests as for students.

**Fixed values** (as written in the code):

```
L28   GUESTS_PER_HOUR = 60
L29   GRANT_MINUTES = 15
L30   PREFIX = "guest-"
L32   UNKNOWN = "This guest is not known here any more. A new guest is made."
L33   BUSY = "Abhi is network se bahut naye guests aaye hain. Thodi der baad phir try karo, ya sign in karke khelo."
```

**What each part does** (the code's own notes):

- `room_on` (L64): One more new guest from this network in this hour, or 429. The address itself is never kept, only a hash.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L32: `This guest is not known here any more. A new guest is made.`
- L33: `Abhi is network se bahut naye guests aaye hain. Thodi der baad phir try karo, ya sign in karke khelo.`
- L37: `Guest {n:,}`
- L77: `Please retry.`

### `backend/duels.py`

908 lines · 7 fixed values · 21 notes · 14 texts

> Rapid Fire Duels: two students, same 30 cards, live score race (WebSocket push, polling fallback).

**Fixed values** (as written in the code):

```
L28   DUEL_CARDS = 30
L29   MAX_CARDS = max(CARD_COUNTS)
L30   WAIT_SECONDS = 120
L31   MAX_PLAYERS = 5
L32   MAX_WATCHERS = 100
L33   CIRCLE_SECONDS = 20
L34   EVENTS_BYTES, EVENTS_MAX = 128 * 1024 * 1024, 500000
```

**What each part does** (the code's own notes):

- `trailing` (L37): Correct answers in a row right now (the Phoenix streak rivals can see).
- `entry_seconds` (L47): Entry show: 0.5 s build-up, 3.5 s per player, 1.3 s VS slam, 0.7 s FIGHT (2 players = 9.5 s, 5 players = 20 s).
- `mark` (L184): Queue a push for this match if anyone here is watching it. `entry` is (doc, read_at), or None to re-read.
- `notify` (L190): A match changed: push here right away and tell only the other servers that hold its sockets.
- `next_beat` (L233): Seconds until this match needs a look without anyone doing anything.
- `state_sig` (L249): What a player's screen shows, minus the clock: a push goes out only when this changes.
- `presence` (L295): Waiting rooms only: quick-match pairs a student with a host seen in the last 6 seconds.
- `count_watchers` (L307): Spectators on every server (rf_watch). Matches nobody watches (no recent `watched_ts`) cost nothing.
- `pick_cards` (L361): The deck for a match. When the chosen subjects or chapters are too small for 50 or 100 cards, the largest count that fits is dealt.
- `make_bot` (L370): A practice rival's seat. A knockout cup passes its own rival so the same one plays every round.
- `seat_duel` (L378): A Match Room or a cup round started: 2 to 5 players seated at once (or two gang teams of up to 5), entry show starts on every phone.
- `ranking` (L401): Live order: players who left go last, then higher score, then less answer time.
- `simulate_bot` (L446): Seated arena opponent (fills a quick match when no student joins): paces itself; never lowers its score.
- `view` (L534): A player's look over HTTP (first load and the polling fallback).
- `render` (L548): The per-player state of a settled match. No database writes; cards come from the in-memory cache.
- `can_watch` (L581): Friends of a player, their gang mates, and everybody in the same knockout cup may watch a match.
- `spectate` (L591): What a spectator sees: live scores, streaks and progress. Never the cards, so nobody can help a player from outside.
- `circle_of` (L659): The players whose live matches this player may see on the lobby strip: friends and gang mates, without anyone blocked either way. Every open lobby asks for the strip every 8 s, and each time it read the block list, the friend list and the gangs again; they change rarely, so one read (the three side by side) now serves 20 s. Opening a match to watch is still checked against the database at that moment (can_watch).
- `live_now` (L679): Matches being played right now by your friends and gang mates, to watch.
- `quick_answer` (L754): The common case in one database round trip: no read before the write. The server measures the answer time inside the update from the player's last answer, exactly like the full path. Anything unusual (a replay, a card out of order, a match that is over, a player who left) gets None and takes the full path, which explains it.
- `close_all` (L878): This copy is stopping (a new release, a restart): every phone here is told at once (1012 = "service restart") and reconnects within a second or two to another copy, which picks the match up from the database; meanwhile the app keeps the match going by polling. This copy leaves every match's socket list in one write.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L351: `Duel not found.`
- L537: `Rapid Fire is refreshing. Please retry shortly.`
- L640: `This is a {existing['exam']} duel. Switch your arena exam to join.`
- L646: `This code is invalid, already used, or expired.`
- L648: `This is a {invitation['exam']} duel. Switch your arena exam to join.`
- L651: `Duel codes are only for friends. Add this player with their Friend Code first.`
- L697: `This match is not open to watch.`
- L703: `{MAX_WATCHERS} people are already watching this match. Try again in a moment.`
- L737: `This duel already has an opponent.`
- L795: `Unknown card.`
- L802: `This duel is not accepting answers.`
- L807: `Answer cards in order.`
- L816: `Answer already recorded.`
- L828: `Invalid socket authentication.`

### `backend/rooms.py`

397 lines · 6 fixed values · 7 notes · 38 texts

> Rapid Fire Match Rooms: challenge one friend, several friends (up to 4) or a whole gang. Up to 5 players per match.
>
> A room stays open for 3 minutes. It starts when the single invited friend accepts, when the host presses START,
> when all 5 seats are full, when everyone invited has answered, or at the 3-minute mark with whoever joined.

**Fixed values** (as written in the code):

```
L27   ROOM_SECONDS = 180
L28   SEATS = 5
L29   MAX_INVITES = 25
L30   APP_SCHEME = "frontend"
L31   WAITING = ["sent", "seen"]
L32   ORDER = {"joined": 0, "seen": 1, "sent": 2, "declined": 3, "left": 3}
```

**What each part does** (the code's own notes):

- `team_counts` (L64): Joined players on each side of a Gang Battle (the host is on team A and is not counted here).
- `battle_sides` (L70): Both gangs of a Gang Battle and who gets invited to which team.
- `settle` (L97): Start or close a room whose moment has come.
- `owned` (L150): The room, if this player is its host or invited. With `link`, a match-link room is open to anyone not blocked by the host.
- `free` (L158): One open challenge at a time: close the rooms this player hosts and leave the ones they joined.
- `seat_rule` (L164): The condition that keeps a room from over-filling. A Gang Battle counts seats per team: 5 each, the host holds one of team A's.
- `count_open` (L361): A person opening a match link (not a link-preview robot): counted once per browser and per phone.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L75: `Gang not found.`
- L79: `That gang has nobody to battle yet.`
- L155: `This challenge isn’t for you, or it no longer exists.`
- L176: `Only invited players can accept.`
- L189: `Match full.`
- L189: `This challenge is no longer open.`
- L206: `Match not found.`
- L223: `Rematches are for friends. Add this player with their Friend Code first.`
- L238: `You can’t challenge yourself.`
- L240: `You can’t challenge this player.`
- L243: `Add this player with their Friend Code first.`
- L246: `There’s nobody to challenge here yet.`
- L287: `Only the player who sent the challenge can start it.`
- L289: `Wait for at least one rival to join.`
- L291: `Wait for at least one friend to join.`
- L339: `<div class="code" data-testid="rf-link-code">{html.escape(code)}</div>`
- L340: `<a class="s" data-testid="rf-link-browser" href="{html.escape(web)}">Play in your browser</a>`
- L341: `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{t} · JEELIVE.AI</title><meta property="og:site_name" content="JEELIVE.AI"><meta property="og:title" content="{t}"><meta property="og:description" content="{lead_}">\n<style>body{{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at 50% 0,#8C1227,#3D0610);color:#fff;font-family:system-ui,sans-serif}}\nmain{{max-width:380px;padding:32px 24px;text-align:center}}.k{{letter-spacing:3px;font-size:12px;color:#FFD75E;font-weight:800}}h1{{font-size:28px;margin:14px 0 8px;color:#FFD75E}}p{{color:#9EF3E6;line-height:1.5}}\na{{display:block;margin-top:14px;padding:16px;border-radius:16px;font-weight:800;text-decoration:none}}.p{{background:linear-gradient(#2FE0C8,#12B5A0);border-bottom:5px solid #0A6E63;color:#fff}}.s{{border:1px solid #8A2A3C;background:#3E0A14;color:#fff}}\n.code{{margin-top:22px;padding:12px;border-radius:14px;border:1px dashed #C2485C;font-size:20px;letter-spacing:4px;font-weight:800}}</style></head>\n<body><main data-testid="rf-link-page"><div class="k">JEELIVE.AI · RAPID FIRE</div><h1 data-testid="rf-link-title">{t}</h1><p>{lead_}</p>\n<a class="p" data-testid="rf-link-open" href="{deep}">{html.escape(button)}</a>{browser}<a class="s" data-testid="rf-link-download" href="https://jeelive.ai">Get the app</a>\n{box}<p style="font-size:12px">{html.escape(hint)}</p></main></body></html>`
- L358: `Join {g['name']} on Rapid Fire`
- L358: `{len(g['members'])} players are already in. Take your place and battle other gangs together.`
- L359: `Join the gang`
- L359: `Rival gangs can battle you with this gang code.`
- L378: `Challenge not found.`
- L384: `{c.get('cards_n') or 30} cards · {CARD_SECONDS} seconds each`
- L388: `{name} wants you in a Rapid Fire match · {label_for(c)}`
- L389: `{size} · {seats} of {SEATS - 1} seats open. Take a seat before the timer ends and you two become friends.`
- L390: `No app? Play in your browser with the same JEELIVE.AI account.`
- L390: `Open in the app`
- L391: `This match has started`
- L391: `This match link has closed`
- L392: `Ask {name} for a new link, or play a Quick Match in Rapid Fire.`
- L392: `Open Rapid Fire`
- L393: `This challenge has closed`
- L393: `{name} challenged you · {label_for(c)}`
- L394: `Ask your friend to send a new one from Rapid Fire.`
- L394: `{size}. Take your seat in the Match Room before the timer runs out.`
- L395: `Already in the app? The invitation is waiting on your Rapid Fire screen.`
- L395: `Open the Match Room`

### `backend/cups.py`

649 lines · 16 fixed values · 20 notes · 21 texts

> Knockout Cups: single elimination, 15-card matches, every round starts for everyone at the same moment.
>
> Open Cup: 4, 8 or 16 seats, anyone can join; practice rivals take the seats nobody filled. Friends Cup: 4, 8 or 16 seats
> for the host's friends or one of their gangs; the host may start early and empty seats become byes. The cup moves on by
> itself as soon as a round is decided. Every cup has a 6-letter watch code: up to 100 people can follow it live.

**Fixed values** (as written in the code):

```
L29   CUP_CARDS = 15
L31   LOBBY_SECONDS = {"open": 40, "private": 300}
L32   BREAK_SECONDS = 10
L33   ACTIVE = ["open", "live"]
L34   ROUND_NAMES = {1: "Final", 2: "Semi-finals", 4: "Quarter-finals", 8: "Round of 16"}
L35   SHOWN = ("pid", "name", "avatar", "frame", "level")
L36   MAX_SPECTATORS = 100
L37   CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
L38   IST = timezone(timedelta(hours=5, minutes=30))
L41   DOORS_SECONDS = 3600
L42   NIGHT_SEATS = 16
L43   NIGHT_LEAD = 30
L44   NIGHT_GUARD = 900
L45   NIGHT_REMIND = 300
L46   NIGHT_PICKS = [{"subject": s, "chapter": None} for s in ("Physics", "Chemistry", "Mathematics")]
L48   CUP_GEMS = {4: ({"red": 3}, {"red": 1}), 8: ({"red": 3, "blue": 2}, {"red": 2}), 16: ({"blue": 3, "emerald": 1}, {"blue": 1, "red": 2})}
```

**What each part does** (the code's own notes):

- `night_of` (L64): Today's Cup Night (IST date) and the moment it starts.
- `ist_time` (L70): "8:00 pm" in IST, for the app to show as it is.
- `fill` (L108): Seat every match of a round. Safe to run twice: matches are found again by their cup, round and number.
- `begin` (L131): The lobby closes: practice rivals fill an Open Cup, the draw is made and round 1 starts.
- `decide` (L145): Who goes through. A tie goes to the real player over a practice rival, then to the faster one.
- `pay_cup` (L168): Coins, diamonds and the crown for the champion and runner-up. Each player is paid exactly once (pay_once), so a cup whose server stopped half-way is simply paid again by the sweep: whoever was paid already is skipped.
- `resume_payouts` (L190): Cups that finished more than 30 s ago and are still marked unpaid: their server stopped while paying.
- `settle` (L197): Move the cup on when its moment has come: start it, record finished matches, seat the next round, crown the champion.
- `open_for` (L274): A cup this player may look at: they play in it, were invited, follow it with its code, or are friends with someone playing.
- `insert` (L283): Store a new cup with a watch code nobody else has.
- `mine` (L295): Your last 10 cups, newest first.
- `night_list` (L329): The first 20 cups of the night (the same for everybody); a player's own cup is added to it separately.
- `draw` (L339): 8 pm: everybody with a seat is drawn into cups of up to 16 (evenly split); practice rivals fill the empty seats.
- `night_tick` (L407): Called every few seconds by every server: the 7:55 pm reminder, then the 8 pm draw (one server does it), even if nobody has the app open.
- `migrate_nights` (L435): Once: nights stored the old way (every seat in one `uids` list) move to one seat document each.
- `night` (L450): Tonight's Cup Night: the countdown, who has joined (your friends first), and after 8 pm the cups with their champions.
- `night_start` (L479): The start of today's night: the one it was opened with, else the daily time.
- `night_guard` (L483): In the last 15 minutes before Cup Night, a player with a seat stays free for it.
- `champions` (L523): Champions Wall: the last Cup Night's champions (real players only), shown until the next night's doors open.
- `watch` (L547): Follow a cup with its watch code: its bracket and every live match. Up to 100 people per cup.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L34: `Round of 16`
- L73: `{d.hour % 12 or 12}:{d.minute:02d} {('am' if d.hour < 12 else 'pm')}`
- L270: `Round {k + 1}`
- L280: `Cup not found.`
- L292: `Could not open the cup. Please try again.`
- L477: `PCM Mixed`
- L490: `Cup Night starts at {ist_time(start)} and your seat is waiting. Leave Cup Night first to play another cup now.`
- L499: `Tonight's Cup Night has started. The next one is tomorrow at {ist_time(start)}.`
- L501: `Doors open at {ist_time(start - DOORS_SECONDS)}. Come back then to take your seat.`
- L503: `Finish the cup you are in first.`
- L515: `Cup Night has started. Leaving a match now counts as a loss.`
- L554: `No cup has this code. Check it and try again.`
- L562: `{MAX_SPECTATORS} people are already watching this cup.`
- L587: `Add this player with their Friend Code first.`
- L591: `Gang not found.`
- L596: `Pick friends or a gang for your cup.`
- L611: `This cup is for invited friends.`
- L620: `This cup is full or has already started.`
- L630: `The cup has started. Leaving a match now counts as a loss.`
- L643: `Only the player who opened the cup can start it.`
- L645: `Wait for at least one friend to join.`

### `backend/jobs.py`

60 lines · 0 fixed values · 2 notes · 0 texts

> Work the server does by itself: Cup Night's 3-second tick and the 5-minute sweep (one server process at a time).
> Each run is recorded for the App Health page (health_stats.job).

**What each part does** (the code's own notes):

- `cup_night_loop` (L16): Cup Night starts at 8 pm IST on its own: every 3 seconds, seat tonight's cups once their moment has come.
- `sweep` (L29): Closes what nobody came back to: matches left waiting or past their end (their rewards are paid now), sprints never finished, and cup payouts cut off by a server restart.

### `backend/daily.py`

402 lines · 8 fixed values · 14 notes · 4 texts

> All India Rapid: the same 45 PCM cards (15 Physics, 15 Chemistry, 15 Maths, 20 s each) for every student each day (IST),
> with one All India board.
>
> The server deals one card at a time and keeps the clock, so the board is fair: the answer key never reaches the phone
> before a card is answered, a card can never be read before its turn, and the time on the board is the server's time.
> Cards used on an earlier day never come back (the bank lasts well over a year of days).

**Fixed values** (as written in the code):

```
L29   SUBJECTS = ("Physics", "Chemistry", "Mathematics")
L30   PER_SUBJECT = 15
L31   TOTAL = PER_SUBJECT * len(SUBJECTS)
L32   GRACE = 2.5
L33   START_IN = 3.0
L34   DECK_SECONDS = 60
L35   SLOT_MS = 10_000
L36   REVEAL = {"correct": 1.0, "incorrect": 2.4, "timed_out": 2.4, "skipped": 0.3}
```

**What each part does** (the code's own notes):

- `public` (L57): What the phone may see before answering: no id, no key, no explanation.
- `dealt` (L76): (card ids, cards by id) of a day that is being played. Every student plays the same cards, so each server process reads them once a minute instead of two or three times on every answer of every student.
- `deck` (L85): Today's 45 card ids: 15 per subject, 15 different chapters each, never a card from an earlier day. A day keeps the deck it was first played with; a shorter deck from before the 45-card rule that nobody has played yet is dealt again.
- `rank_of` (L142): A finished run's place. In the top 100 it is the place on the board the student is looking at; below that, counting everyone ahead is the costly part, so the count is kept for 15 s (as long as the board itself).
- `read_board` (L177): (players, top rows, when the read began, finished runs by (score, 10 s of time)) for a day: the lobby of every student asks for it. Today's is kept 15 s; a day that is over cannot change any more (only a run that began just before midnight may still end), so it is kept 5 minutes.
- `board` (L193): (players, top rows). With a big crowd the 15 s pass runs in the background while this copy answers.
- `add_to_board` (L198): A run just finished: the player takes their place on this server's copy of the board, and the count goes up by one. The copy used to be thrown away on every finish instead; with a crowd finishing every second it was then never kept, and every lobby that opened counted the whole day's runs again.
- `settle` (L235): Last card done: pay the reward once and record the misses for Weak cards.
- `current` (L246): The card on screen now. A card left past its time (the app was closed) counts as timed out, then the next is dealt.
- `move` (L262): Record card i once (the filter on i makes a double tap or a retry harmless) and deal the next one.
- `status` (L275): The lobby card and the pop-up: today's state, how many have played, the top three, and yesterday's champions.
- `start` (L291): One try a day. Opening it again carries on from the card on screen (its clock kept running).
- `finish` (L341): Leave early: the cards not answered count as skipped, and the score goes on the board.
- `misses` (L373): The result screen's Misfires tab: the cards of the student's own finished run that were not answered right, each with the answer they gave, the right answer and the explanation. Only cards the student was shown. Cards never reached (the round was left early) stay sealed: all of India plays the same cards today, so their answers must not leave the server through a student who quits at card 1.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L174: `JEE Aspirant`
- L298: `Today's All India Rapid is not ready yet. Please try again in a minute.`
- L313: `Start today's All India Rapid first.`
- L382: `Finish this All India Rapid round first.`

### `backend/gamify.py`

497 lines · 7 fixed values · 11 notes · 31 texts

> Rapid Fire game layer: XP, levels, coins, daily streak and badges (practice only — never touches exam marks).

**Fixed values** (as written in the code):

```
L23   IST = timezone(timedelta(hours=5, minutes=30))
L25   LADDER_SECONDS = 30
L26   LADDER_QUICK = 0.05
L42   MILESTONES = ((3, "red"), (5, "blue"), (10, "emerald"), (15, "gold"), (20, "kohinoor"))
L43   DIAMONDS = tuple(c for _, c in MILESTONES)
L71   RUSH = ((1, "Bronze", 25, None), (3, "Silver", 50, None), (6, "Gold", 80, "freeze"), (10, "Royal", 120, "blue"), (15, "Phoenix", 200, "gold"))
L134  AWARD_STALE = 15
```

**What each part does** (the code's own notes):

- `phoenix` (L46): Diamonds won and the longest streak for one match. Wrong, timed-out and skipped cards restart the count.
- `vault_of` (L58): Diamonds in hand (the Store spends these).
- `vault_total` (L64): Every diamond ever collected, including the ones already spent in the Store.
- `crown_of` (L81): The champion's crown next to a player's name: every Knockout Cup they won, and how many of those beat real players.
- `ist_week` (L100): The league week (Monday to Sunday, IST) a moment falls in.
- `week_ends_in` (L106): Seconds until the leagues reset (next Monday 00:00 IST).
- `pay_once` (L137): Applies `update` to the player's profile exactly once per `ref` and returns the profile after it, or None if this ref was already paid. The ref is recorded in the same atomic write, so a retry after a crash never pays twice.
- `streak_after` (L147): (streak, uses a freeze) for a played match, from the profile as read.
- `build_ladder` (L169): How many players stand at each XP: one pass over the XP index answers "how many are above me?" for everybody. Before, each student's own rank made the database walk every player above them (half of all players on average) whenever their lobby opened. QA players (TEST…) are a handful, read through their own indexes and left out.
- `ladder` (L201): The ladder this server has now. A new pass starts when one is due. While players keep asking, nobody waits for a long pass (the ladder there is at most two gaps old); a quick pass, the very first one and a pass after a quiet spell are waited for (2 s at most), so a rank is never read from a ladder older than that. None only when the first pass of a huge crowd is still running.
- `award` (L215): Idempotent per (uid, ref): replays return the original reward. `meta` describes the match for the friend feed. Every counter moves with $inc on its own field, so a quest claim, a chest or another match landing at the same moment is never overwritten; the profile write records `ref`, so a crash half-way never pays twice or loses it.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L28: `Finished your first Rapid Fire session`
- L28: `First Sprint`
- L29: `First Blood`
- L29: `Won your first duel`
- L30: `3-day Rapid Fire streak`
- L30: `On Fire`
- L31: `7-day Rapid Fire streak`
- L32: `30-day Rapid Fire streak`
- L33: `90%+ accuracy in a 30-card run`
- L34: `Every card correct in a session of 10+`
- L35: `Played 10 duels`
- L36: `Won 10 duels`
- L37: `Cup Champion`
- L37: `Won a knockout cup`
- L352: `{exam} Aspirant`
- L379: `Exam-only practice XP. Wallet, streak and overall level remain shared.`
- L386: `Name required.`
- L422: `Item not found.`
- L425: `You already own this. It is free for everyone.`
- L438: `{n} {c.title()}`
- L439: `Not enough diamonds. You need {need}. Win them with Phoenix streaks.`
- L439: `You already own this.`
- L440: `Not enough coins — you need {item['price']}. Earn more in sprints and duels.`
- L449: `Chest not found.`
- L455: `This chest is not ready yet, or you already opened it.`
- L464: `Unknown slot.`
- L468: `Buy this item first.`
- L477: `Unknown avatar.`
- L479: `Buy this avatar first.`
- L489: `Quest not ready to claim.`
- L493: `Already claimed.`

### `backend/shop.py`

97 lines · 10 fixed values · 1 notes · 96 texts

> Coin shop, cosmetics, daily quests and AI-rival names for the Rapid Fire arena (earned coins only, no payments).

**Fixed values** (as written in the code):

```
L36   SHOP_BY_ID = {i["id"]: i for i in SHOP + GEM_SHOP}
L37   FREE_ENTRY = "entry_spark"
L69   AVATAR_GEMS = {"av_ruby": {"red": 8, "blue": 2}, "av_emperor": {"emerald": 2, "gold": 1}}
L70   AVATAR_ITEMS = [{"id": i, "slot": "avatar", "title": t, "rarity": r, "price": p, "prompt": pr, **({"gems": AVATAR_GEMS[i]} if i in AVATAR_GEMS else {})} for i, t, r, p, pr in _AV]
L71   AVATAR_BY_ID = {a["id"]: a for a in AVATAR_ITEMS}
L72   FREE_AVATARS = [a["id"] for a in AVATAR_ITEMS if not a["price"] and not a.get("gems")]
L73   AVATARS = [a["id"] for a in AVATAR_ITEMS]
L74   BUYABLE = {**SHOP_BY_ID, **{a["id"]: a for a in AVATAR_ITEMS if a["price"] or a.get("gems")}}
L80   QUESTS = [ {"id": "q_sprint", "title": "Finish 1 Solo Sprint", "goal": 1, "stat": "sprints", "coins": 30}, {"id": "q_correct", "title": "Get 25 cards correct", "goal": 25, "stat": "correct", "coins": 40}, {"id": "q_duel", "title": "Win 1 duel", "goal": 1, "stat": "wins", "coins": 50}, ]
L92   RIVAL_NAMES = [f"{f} {l}" for f in _FIRST for l in _LAST][:1000]
```

**What each part does** (the code's own notes):

- `equipped_of` (L44): No entry effect picked: the app plays the default Royal entry.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L5: `Protects your streak for one missed day.`
- L5: `Streak Freeze`
- L6: `Gold Frame`
- L6: `Shining gold ring around your avatar.`
- L7: `Cyan neon ring that pulses in duels.`
- L7: `Neon Pulse`
- L8: `Blazing orange fire ring.`
- L8: `Inferno Frame`
- L9: `Diamond Crown`
- L9: `The rarest frame in the arena.`
- L10: `Free for every student. Burst in with neon sparks.`
- L10: `Neon Spark`
- L11: `Blast into the duel on a rocket trail.`
- L11: `Rocket Launch`
- L12: `Arrive with a lightning storm.`
- L12: `Thunder Strike`
- L13: `Drift in with speed lines and smoke.`
- L13: `Supercar Drift`
- L14: `A golden crown descends with sparkles.`
- L14: `Royal Parade`
- L15: `Cyclone Spin`
- L15: `Spin in on a roaring tornado.`
- L16: `Meteor Crash`
- L16: `Smash down like a burning meteor.`
- L17: `Dragon Inferno`
- L17: `Ride in on dragon fire and embers.`
- L18: `Phoenix Rise`
- L18: `Rise from flames on golden wings.`
- L19: `Galaxy Warp`
- L19: `Warp in through a swirling galaxy.`
- L20: `Black Hole`
- L20: `Emerge from a black hole. Legendary.`
- L21: `Inferno Arena`
- L21: `Red-orange battle arena.`
- L22: `Calm teal depths.`
- L22: `Deep Ocean`
- L23: `Champion’s gold arena.`
- L23: `Royal Gold`
- L27: `A burning ruby ring around your avatar.`
- L27: `Ruby Blaze`
- L28: `A royal-blue halo that pulses in matches.`
- L28: `Sapphire Halo`
- L29: `Deep green glow for long streaks.`
- L29: `Emerald Aura`
- L30: `Kohinoor Crown`
- L30: `The rarest ring in the arena.`
- L31: `Arrive inside a storm of red diamonds.`
- L31: `Ruby Storm`
- L32: `Sapphire Comet`
- L32: `Streak in like a blue comet.`
- L33: `Emerald Surge`
- L33: `Rise on a wave of green light.`
- L34: `A white-gold nova. Only for 20-streak legends.`
- L34: `Kohinoor Nova`
- L49: `Neon Topper`
- L49: `a cheerful Indian teen boy student with headphones and a glowing cyan hoodie`
- L50: `Cyber Scholar`
- L50: `a smart Indian teen girl with round glasses, ponytail and a purple tech jacket`
- L51: `Robo Buddy`
- L51: `a friendly round white-and-cyan robot with big glowing eyes`
- L52: `Kung-Fu Panda`
- L52: `a cute determined panda warrior with a red headband`
- L53: `Photon Girl`
- L53: `a teen girl superhero made of light, golden visor, glowing yellow energy hair`
- L54: `Atom Knight`
- L54: `a young knight in sleek blue armour with a glowing atom emblem on the chest`
- L55: `Quantum Ninja`
- L55: `a masked ninja with a glowing violet quantum blade aura and neon eyes`
- L56: `Rocket Ranger`
- L56: `a young astronaut ranger with an orange space helmet visor up, smiling boldly`
- L57: `Thunder Prince`
- L57: `a fierce young prince crackling with blue lightning, silver crown, storm aura`
- L58: `Crystal Mage`
- L58: `a mystical girl mage with floating pink crystals and glowing magenta eyes`
- L59: `Code Samurai`
- L59: `a cyberpunk samurai with a green digital-code glowing mask and katana on back`
- L60: `Ice Titan`
- L60: `a powerful ice giant hero with frost armour and glowing icy blue eyes`
- L61: `Phoenix Warrior`
- L61: `a heroic warrior girl with blazing phoenix fire wings and golden armour`
- L62: `Dragon Master`
- L62: `a confident young dragon master with a small red dragon on the shoulder, fiery glow`
- L63: `Galaxy Queen`
- L63: `a regal cosmic queen with a starry galaxy cape, nebula hair and a glowing tiara`
- L64: `Professor Nova`
- L64: `a genius wild-white-haired scientist hero with glowing formula holograms around`
- L65: `Ruby Striker`
- L65: `a fierce teen warrior girl in crimson crystal armour with glowing ruby gems on the shoulders and a red diamond visor`
- L66: `Diamond Emperor`
- L66: `a majestic young emperor in white-gold diamond armour with a brilliant kohinoor diamond on the forehead and prismatic rainbow light`
- L81: `Finish 1 Solo Sprint`
- L82: `Get 25 cards correct`
- L83: `Win 1 duel`
- L86: `Aarav Vivaan Aditya Arjun Sai Reyansh Krishna Ishaan Shaurya Atharv Kabir Rudra Ayaan Dhruv Kian Advik Arnav Vihaan Yash Rohan Ananya Diya Aadhya Saanvi Myra Ira Anika Navya Pari Riya Kiara Sara Aanya Meera Tara Nisha Kavya Siya Avni Ishita Rahul Karan Nikhil Varun Aman Harsh Dev Parth Om Laksh Neha Pooja Sneha Shreya Tanvi Isha Mahi Zoya Aisha Fatima Imran Zaid Arham Rehan Faiz Simran Harleen Jaspreet Gurleen Manav Tejas Pranav Shiv Aryan Ritvik Lavanya Pallavi Trisha Ritika Bhavya Ganesh Murali Karthik Vignesh Lakshmi Divya Keerthi Abhinav Siddharth Anirudh`
- L91: `S. K. M. R. P. A. V. D. G. N.`
- L92: `{f} {l}`

### `backend/leagues.py`

119 lines · 3 fixed values · 6 notes · 2 texts

> Leagues and boards.
>
> Friends League: you and your friends ranked by the week's XP (Monday to Sunday, IST); last week's top 3 collect coins.
> Gang War board: the top 100 scorers of every Gang vs Gang battle ever played (no weekly table).

**Fixed values** (as written in the code):

```
L18   FRIEND_PRIZES = (150, 100, 50)
L19   EMPTY = {"xp": 0, "wins": 0, "correct": 0, "matches": 0}
L20   BOARD_SIZE = 100
```

**What each part does** (the code's own notes):

- `week_stats` (L23): A player's totals for one league week (this week's, or last week's once the week has turned).
- `record_battle` (L32): A Gang War ended: both gangs' all-time record, counted once.
- `circle` (L44): Me and my friends.
- `friend_result` (L59): Last week's final table (players who scored), my row, and my prize: top 3 of a league with at least 3 active players.
- `read_standings` (L95): Every Gang War player's total, in board order: (top rows, everyone's (-score, -wins) in order, totals by player). One pass over the battles every 20 s serves everybody, whatever their rank (with a big crowd it runs in the background).
- `gang_war_board` (L105): Everyone who played Gang vs Gang, ranked by the points they scored for their gang. Top 100, all time.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L82: `No prize this time. Finish in the top 3 of a league with at least 3 active players.`
- L85: `You already collected this prize.`

### `backend/gangs.py`

267 lines · 5 fixed values · 4 notes · 15 texts

> Rapid Fire gangs: a shared group of friends with a name and an emblem. Any member can challenge the whole gang.

**Fixed values** (as written in the code):

```
L15   EMBLEMS = ("lion", "eagle", "thunder", "crown", "shield", "dragon", "wolf", "rocket")
L16   MAX_MEMBERS, MAX_GANGS = 20, 10
L17   BATCH_MEMBERS = 200
L19   BLOCKED = ("fuck", "shit", "bitch", "asshole", "bastard", "pussy", "slut", "whore", "nigg", "rapist", "porn", "chutiya", "chutia", "bhosdi", "bhosad", "madarchod", "behenchod", "bhenchod", "gandu", "gaand", "lund", "lauda", "lavda", "randi", "harami", "bsdk", "chod")
L21   LOOKALIKE = str.maketrans("013457@$!", "oieastasi")
```

**What each part does** (the code's own notes):

- `record_of` (L63): Gang War record: wars won, lost and tied against other gangs.
- `add` (L89): Any member adds their own friends straight in. Returns how many joined and why the rest could not.
- `search` (L138): Find a rival gang for a Gang Battle by its name or its gang code.
- `join` (L192): Join with the gang's invite link.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L27: `Gang names are 2 to 20 characters.`
- L30: `Please pick a different gang name.`
- L78: `Pick one of the gang emblems.`
- L84: `Gang not found.`
- L86: `Only the gang leader can do this.`
- L99: `Gang is full`
- L99: `Not in your friends`
- L100: `Already in 10 gangs`
- L130: `You’re already in 10 gangs. Leave one to start another.`
- L197: `This invite link no longer works. Ask for a new one.`
- L201: `You can’t join this gang.`
- L204: `Become friends with a member first: enter their Friend Code in Gang & Friends.`
- L206: `You’re already in 10 gangs. Leave one to join another.`
- L210: `This gang is full.`
- L242: `Use Leave to step out of your own gang.`

### `backend/squads.py`

94 lines · 1 fixed values · 2 notes · 16 texts

> Cheer Squads: the dancers who cheer for a champion in their Trophy Cabinet.
> Every level opens with more Knockout Cup wins; any level can also be bought early with streak diamonds. A champion's
> squad is the one they picked, else the best one they have, so more wins bring a more glamorous squad.

**Fixed values** (as written in the code):

```
L21   BY_ID = {s["id"]: s for s in SQUADS}
```

**What each part does** (the code's own notes):

- `squad_of` (L31): The squad that dances for this player: the one they picked if they still have it, else their best.
- `art` (L85): Squad levels 2-4 are downloaded when first needed, so they never add to the app's size. So is the 30-second "Dream Unlocked" cheer track the Kohinoor Legends dance to (made by rapidfire/make_dream_cheer.py).

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L16: `Crimson, royal blue and white-gold. They dance for your first crown.`
- L16: `Rookie Squad`
- L17: `Gold sequins, rhinestones and a sky full of fireworks.`
- L17: `Golden Glam`
- L18: `Crystal-studded purple and silver, capes and tiaras.`
- L18: `Royal Sapphire`
- L19: `Diamond-studded white and rose-gold with crystal crowns. The whole stage sparkles.`
- L19: `Kohinoor Legends`
- L56: `This squad is not for sale.`
- L65: `You already have this squad.`
- L67: `Your cup wins already opened this squad. Tap USE to pick it.`
- L69: `{n - wallet.get(c, 0)} more {c.title()}`
- L70: `Not enough diamonds. You need {short}. Win them in cups and Phoenix streaks.`
- L80: `Win more cups or buy this squad with diamonds first.`
- L89: `public, max-age=31536000, immutable`
- L91: `Not found.`

### `backend/social.py`

451 lines · 5 fixed values · 16 notes · 15 texts

> Rapid Fire social layer: verified player identity, profiles, friends (made only with a Friend Code), blocks and one-tap challenges.
>
> Everything lives in the Rapid Fire companion collections (never on the canonical website). Phone numbers are
> never stored in clear text: only an HMAC (for exact-number search) and the last 4 digits (for masked names).

**Fixed values** (as written in the code):

```
L26   ONLINE_SECONDS = 60
L27   BADLA_MAX = 5
L28   TITLES = {"Physics": "Physics Ace", "Chemistry": "Chemistry Ace", "Mathematics": "Maths Ace"}
L56   CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
L58   MAX_FRIENDS = 500
```

**What each part does** (the code's own notes):

- `public_name` (L75): The name the student wrote for themselves (`chosen_name`: the website keeps it and checked it); otherwise the account's name on the website (`display_name`, "Learner" and a code); otherwise the phone with all but the last 4 digits hidden.
- `remember_identity` (L88): Called only after the canonical session was verified: the name and number are never client-asserted.
- `set_chosen_name` (L110): The name a student wrote for themselves, as the website kept it ("" or None = taken away): Rapid Fire shows the same one. Only ever called with the website's own answer, never with a name the app says.
- `name_kept` (L120): After the website kept or took away a student's name (PUT profile/display-name through our proxy, answered with success). Whose session it is comes from the cookie jar (written from the website's own sign-in answer); the name comes from the website's answer. Trouble here is only logged: the student's answer from the website is never changed.
- `team_scores` (L146): Gang vs Gang: each side's best N scores count, N = the size of the smaller side, so 3 v 5 stays fair.
- `team_line` (L153): One player's view of a gang battle: my gang against theirs, with both team scores.
- `make_friends` (L181): Both players become friends at once and `them` gets a "friend added" notice (`via` "link": `uid` joined their match link). True if they were not friends before. A full friend list stops it: an error when `strict`, otherwise nothing happens.
- `blocked_uids` (L208): Everyone this player blocked, or who blocked this player.
- `by_code` (L219): The player who owns this Friend Code. Wrong codes are counted: 20 in 10 minutes locks the search for a while.
- `head_to_head` (L324): Every 1 v 1 match between you and this player, newest first.
- `badla_pending` (L337): Friends you owe a Badla: your latest 1 v 1s against them were losses (ties skipped). It is gone once you win one back, or after BADLA_MAX losses in a row; the next loss after a win starts a new one.
- `feed` (L365): What your friends did in the arena over the last 7 days: wins, win runs, rare diamonds, level-ups and trophies.
- `my_name` (L375): The name the student wrote for themselves ("" = none yet), for the Account screen.
- `my_code` (L393): Your own Friend Code, to share with the people you want as friends.
- `friend_preview` (L398): Who owns this Friend Code (shown before you add them).
- `add_friend` (L405): A Friend Code makes both players friends at once: whoever shares their code agrees to it.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L28: `Chemistry Ace`
- L28: `Maths Ace`
- L28: `Physics Ace`
- L72: `Could not make your Friend Code. Please try again.`
- L133: `A saved name could not be noted for Rapid Fire`
- L177: `Player not found.`
- L189: `This player’s friend list is full.`
- L189: `Your friend list is full.`
- L224: `Too many wrong codes. Try again in a few minutes.`
- L229: `No player has this Friend Code. Check it and try again.`
- L271: `{len(others)} players`
- L275: `Arena Rookie`
- L302: `Knockout Cup`
- L411: `That’s your own code! Share it with a friend.`
- L429: `That’s you!`

### `backend/later.py`

35 lines · 1 fixed values · 1 notes · 0 texts

> Work nobody waits for (Phase 3, Level 5): a friend-feed row, a session's once-a-day touch.
>
> It runs right after the answer has gone out instead of before it. Coins, answers and rewards are never put here: they
> are always written before the answer. Bounded: when too much is already waiting, the work simply runs in place.

**Fixed values** (as written in the code):

```
L8    MAX_PENDING = 2000
```

**What each part does** (the code's own notes):

- `drain` (L32): At shutdown: let what is waiting finish (a few seconds at most).

### `backend/rf_access.py`

235 lines · 4 fixed values · 4 notes · 8 texts

> Short-lived companion access derived ONLY from a verified canonical session.
>
> No PIN/password storage, no new accounts, no client-asserted identity. Web reuses
> the existing proxy SID; native supplies its canonical access cookie after refresh.

**Fixed values** (as written in the code):

```
L24   SLOW_DOWN = 'Too many requests at once. Please wait a moment.'
L28   TRUST_HOURS = 6
L42   GRANT_RECHECK, GRANT_MEMORY = 30, 200_000
L157  STUDENTS_ONLY = 'Friends, gangs aur apna naam sign in karke milte hain.'
```

**What each part does** (the code's own notes):

- `forget_grants` (L69): Account deleted: this process stops honouring the player's grants at once (others within GRANT_RECHECK).
- `maintenance_on` (L75): The question-bank refresh switch, read from Mongo at most every 5 seconds per process.
- `make_access_router` (L87): `client` returns the server's shared canonical HTTP client (pooled connections, no TLS handshake per sign-in).
- `rf_user` (L231): The player id the guard above wrote into X-RF-User from a verified grant (anything the phone sent is replaced).

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L24: `Too many requests at once. Please wait a moment.`
- L53: `Sign in to use Rapid Fire.`
- L61: `Rapid Fire session expired. Please reconnect.`
- L101: `Your canonical session needs refreshing.`
- L110: `Could not verify your session. Please retry.`
- L116: `Canonical identity could not be verified.`
- L157: `Friends, gangs aur apna naam sign in karke milte hain.`
- L179: `Rapid Fire is refreshing its question bank. Please retry shortly.`

### `backend/rf_website.py`

414 lines · 9 fixed values · 8 notes · 4 texts

> Browser Rapid Fire follows the jeelive.ai sign-in (website contract docs/app_reply_rf_v2/MESSAGE_FOR_APP.md, 7 Dec 2026).
>
> The arena lives on our own address, so it cannot see the jeelive.ai sign-in. One top-level visit (a "bounce") to the
> website's /api/rapid-fire/connect comes back with a one-time code (a student is signed in in this browser) or guest=1
> (nobody, or a staff login). Our server swaps the code once, with its PKCE verifier and APP_SERVER_KEY, for a link id and
> the student. The link id stays on this server; the browser keeps only an httpOnly cookie naming its session here.
> A link lives exactly as long as that website sign-in: the website's check says when it ended, and its sign-out notice
> (POST /api/rf/website-signout) ends it at once. An open tab asks at least every 25 s, and a score is saved only after a
> check of the last few seconds; an ended link makes the browser play as its guest. The website out of reach never stops
> a game: up to TRUST_SECONDS after the last good check the student plays on, then as a guest until a check succeeds.
> Nothing personal goes in a link, a page or a log (the return address's code and state are cut from the access log).

**Fixed values** (as written in the code):

```
L32   RETURN_TO = "https://jeelive-mobile.emergent.host/api/arena/website-signin"
L33   LIVE_HOST = urlsplit(RETURN_TO).netloc
L34   STATE_COOKIE, WEB_COOKIE, BACK_COOKIE = "jl_rf_state", "jl_rf_web", "jl_rf_back"
L37   TEST_COOKIE = "jl_rf_bounce_test"
L38   NO_STORE = {"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"}
L45   CHECK_EVERY, SCORE_CHECK, PLAY_CHECK, TRUST_SECONDS = 20, 5, 25, 60
L48   HANDOFF_MINUTES, GRANT_MINUTES = 10, 15
L49   MESSAGES = { "no_link": "No jeelive.ai sign-in is joined to Rapid Fire in this browser.", "link_ended": "Aap jeelive.ai se sign out ho gaye. Rapid Fire ab guest ki tarah chal raha hai.", "unverified": "jeelive.ai abhi jawab nahi de raha. Rapid Fire tab tak guest ki tarah chal raha hai.", }
L96   BOUNCES_PER_MINUTE = 120
```

**What each part does** (the code's own notes):

- `arena_path` (L86): Where the browser goes after a bounce: an arena page of our own, never anything else. No encoded, dot or backslash segments (a browser would resolve them out of the arena), and never the bounce's own doors (one bounce per load).
- `too_many_bounces` (L100): More than BOUNCES_PER_MINUTE from one network: that visit plays as a guest at once instead (no handoff made).
- `_data` (L123): The website's usual wrapper {data, error, meta}: the answer inside it.
- `ask` (L154): True: that website sign-in is still on. False: it ended for good. None: the website could not be asked.
- `freshen` (L209): "on", "link_ended" or "unverified" for a link row, asking the website when its last good check is older than `within` s.
- `web_gate` (L228): The Rapid Fire guard's question for a grant that came from a website link: None (play on) or the 401 code.
- `swap` (L264): The website's code, swapped once for the student and a link id (None on any trouble: the browser plays as a guest).
- `stop` (L285): This browser's session here ends (its student is gone from this browser).

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L50: `No jeelive.ai sign-in is joined to Rapid Fire in this browser.`
- L51: `Aap jeelive.ai se sign out ho gaye. Rapid Fire ab guest ki tarah chal raha hai.`
- L401: `Only the website can send this.`
- L408: `links_sha256 is needed.`

### `backend/arena_web.py`

48 lines · 2 fixed values · 0 notes · 4 texts

> Browser arena: the app's own web build (Rapid Fire only), served at /api/arena so it works on the live server.
>
> Build it with /app/scripts/build_arena_web.sh before Publish. Only files inside ARENA_DIR are ever sent.

**Fixed values** (as written in the code):

```
L12   SAFE = {"X-Content-Type-Options": "nosniff", "Referrer-Policy": "strict-origin-when-cross-origin"}
L15   PACKAGES = ("assets/node_modules/", "assets/_modules/")
```

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L21: `The browser arena is being prepared. Please try again in a few minutes.`
- L44: `public, max-age=31536000, immutable`
- L44: `public, max-age=3600`
- L46: `Not found`

## Rank on JEELIVE's server

### `backend/rank_predictor.py`

607 lines · 28 fixed values · 4 notes · 72 texts

> JEELIVE.AI Rank: JEE Main 2026 marks / percentile -> rank -> college-branch, from backend/rank_data only.
>
> Everything here is a pure in-memory lookup over the official 2026 data (built by tools/rank_data/build_rank_data.py);
> no request ever reaches a government site, so a result comes back in a few milliseconds.

**Fixed values** (as written in the code):

```
L18   DATA = json.load(gzip.open(DIR / "jee_main_2026.json.gz", "rt", encoding="utf-8"))
L20   Y25_LABEL = f"2025 R{_T25['round']}"
L21   Y25 = {tuple(r[:5]): r[5] for r in _T25["seats"]}
L22   NTA = DATA["meta"]["nta"]
L24   INST, PROGS = DATA["institutes"], DATA["programs"]
L26   STATES = [ "Andaman & Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chandigarh", "Chhattisgarh", "Dadra & Nagar Haveli and Daman & Diu", "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jammu & Kashmir", "Jharkhand", "Karnataka", "Kerala", "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal", ]
L33   GROUPS = ["Computer Science", "AI & Data Science", "Information Technology", "Mathematics & Computing", "Electronics & Communication", "Electrical", "Instrumentation", "Mechanical", "Civil", "Chemical", "Metallurgy & Materials", "Production & Industrial", "Aerospace", "Biotechnology", "Engineering Physics", "Mining", "Robotics & Mechatronics", "Environmental", "Food/Textile/Ceramic", "Science & integrated courses"]
L37   CATEGORIES = ["GEN", "EWS", "OBC-NCL", "SC", "ST"]
L38   JOSAA_ROUNDS = ["R1", "R2", "R3", "R4", "R5", "CSAB 1", "CSAB 2"]
L39   JAC_ROUNDS = ["R1", "R2", "R3", "R4", "Upgrade", "Spot"]
L40   QUOTA_LABEL = {"AI": "All India", "HS": "Home state", "OS": "Other state", "GO": "Goa quota", "JK": "J&K quota", "LA": "Ladakh quota", "DL": "Delhi region", "OD": "Outside Delhi"}
L42   OFFICIAL = {"josaa": "https://josaa.admissions.nic.in/Applicant/SeatAllotmentResult/CurrentORCR.aspx", "csab": "https://admissions.nic.in/csabspl/Applicant/seatallotmentresult/currentorcr.aspx", "jac": "https://jacdelhi.admissions.nic.in/or-cr/"}
L45   NOTE = "2026 ke data par estimate. Asli cutoff har saal badalta hai."
L46   MISSING = ["JAC Delhi ki Upgradation aur Spot round ki closing rank JAC ne publish nahi ki, isliye wo khaane khaali hain.", "IIIT-Delhi Round 1 ki PDF ka format alag hai; uski Round 1 rank abhi shaamil nahi."]
L50   CURVES = {lvl: (c["pct"], c["marks"]) for lvl, c in DATA["marks"].items()}
L74   P_UR, R_UR = NTA["advanced_cutoff"][0][2], NTA["advanced_cutoff"][0][3]
L75   K_UR = R_UR / ((100 - P_UR) / 100 * N)
L103  TOP_SHARE = {"EWS": 0.13, "OBC-NCL": 0.27, "SC": 0.045, "ST": 0.013}
L104  PWD_SHARE = NTA["categories"]["PwD"] / N
L116  BANDS = {c: _bands(c) for c in TOP_SHARE}
L156  SEATS = [Seat(r) for r in DATA["seats"]]
L157  BY_INST = {}
L209  FORM_FIELDS = ("marks", "percentile", "rank", "level", "category", "female", "pwd", "state", "branches")
L285  STATUS_ORDER = {"safe": 3, "likely": 2, "borderline": 1}
L409  MIX = (("borderline", 20), ("likely", 15), ("safe", 15))
L462  SPECIAL_STATE = {"GO": "Goa", "JK": "Jammu & Kashmir", "LA": "Ladakh"}
L546  CHART = [round(99.9 - 0.1 * i, 1) for i in range(10)] + [round(98.8 - 0.2 * i, 1) for i in range(20)] + [round(94.5 - 0.5 * i, 1) for i in range(10)] + [float(89 - i) for i in range(10)]
L572  EST_NOTES = ["Tough / Normal / Easy = aapki shift ka paper kaisa tha; NTA 2026 ke shift-wise percentile data se.", "Category aur PwD rank estimate hain; NTA inki table nahi deta.", "Ye 2026 ke data par andaaza hai, guarantee nahi."]
```

**What each part does** (the code's own notes):

- `best_paths` (L306): Per program: the easiest seat this student can get, or the nearest miss. `seats`: look only at these (Cut off: one college); `every_miss`: keep each program's nearest miss however far it is.
- `marks_gap` (L393): How much more the student needs for this closing rank: marks if they typed marks, ranks for a rank, else percentile.
- `blocked` (L465): Why this quota / gender path is closed to this student, or None if it is open to them.
- `estimate` (L577): Rank predictor: marks -> percentile and rank only (no colleges), with all three paper types side by side.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L20: `2025 R{_T25['round']}`
- L27: `Andaman & Nicobar Islands`
- L27: `Andhra Pradesh`
- L27: `Arunachal Pradesh`
- L28: `Dadra & Nagar Haveli and Daman & Diu`
- L28: `Himachal Pradesh`
- L28: `Jammu & Kashmir`
- L29: `Madhya Pradesh`
- L30: `Tamil Nadu`
- L31: `Uttar Pradesh`
- L31: `West Bengal`
- L33: `AI & Data Science`
- L33: `Computer Science`
- L33: `Electronics & Communication`
- L33: `Information Technology`
- L33: `Mathematics & Computing`
- L34: `Metallurgy & Materials`
- L34: `Production & Industrial`
- L35: `Engineering Physics`
- L35: `Robotics & Mechatronics`
- L36: `Science & integrated courses`
- L38: `CSAB 1`
- L38: `CSAB 2`
- L40: `All India`
- L40: `Goa quota`
- L40: `Home state`
- L40: `J&K quota`
- L40: `Other state`
- L41: `Delhi region`
- L41: `Ladakh quota`
- L41: `Outside Delhi`
- L45: `2026 ke data par estimate. Asli cutoff har saal badalta hai.`
- L46: `JAC Delhi ki Upgradation aur Spot round ki closing rank JAC ne publish nahi ki, isliye wo khaane khaali hain.`
- L47: `IIIT-Delhi Round 1 ki PDF ka format alag hai; uski Round 1 rank abhi shaamil nahi.`
- L197: `unknown state`
- L232: `Marks, percentile ya rank mein se koi ek daalo.`
- L264: `PwD rank`
- L264: `{cat} rank`
- L264: `{cat}-PwD rank`
- L363: `Rank {fmt(f.rank)}`
- L363: `{f.marks} marks`
- L363: `{f.percentile:g} percentile`
- L371: `{st.cat} rank`
- L374: `{st.cat}-PwD rank`
- L379: `Tough paper hota to rank lagbhag {fmt(tough)}, Easy paper hota to lagbhag {fmt(easy)}.`
- L383: `Aapke marks ke hisaab se paper {paper.capitalize()} jaisa tha.`
- L385: `Marks aur {st.source} aapas mein mel nahi kha rahe, ek baar check kar lo.`
- L387: `Rank aur percentile aapas mein mel nahi kha rahe, ek baar check kar lo.`
- L389: `Delhi region cutoff ke liye 11th-12th Delhi ke school se hona zaroori hai.`
- L400: `rank lagbhag {fmt(max(1, round(st.mid - crl_needed)))} aur upar chahiye`
- L404: `lagbhag +{max(1, gap)} marks aur`
- L405: `lagbhag +{max(0.01, p_need - st.pct):.2f} percentile aur`
- L469: `Female-only seat sirf girls ke liye hai`
- L471: `Home state quota sirf {inst['state']} ke students ke liye hai`
- L473: `Aapka home state {inst['state']} hai, isliye Other state seat nahi milegi`
- L475: `Delhi region seat sirf Delhi se 12th pass students ke liye hai`
- L477: `Delhi ke students Delhi region seat lete hain, Outside Delhi nahi`
- L479: `{QUOTA_LABEL[quota]} sirf {SPECIAL_STATE[quota]} ke students ke liye hai`
- L485: `College nahi mila.`
- L527: `Ye raasta aapke liye nahi: {block}.`
- L531: `Is raaste se aapki rank in branches ke kisi round mein andar nahi aayi.`
- L555: `NTA JEE Main 2026 result (20 Apr 2026)`
- L556: `CSAB Special 2026 Round 1-2`
- L556: `JoSAA 2026 Round 1-5`
- L557: `JAC Delhi 2026 Round 1-4`
- L558: `JoSAA 2025 final round (archive)`
- L559: `BITS admissions: BITSAT cut-offs`
- L572: `Tough / Normal / Easy = aapki shift ka paper kaisa tha; NTA 2026 ke shift-wise percentile data se.`
- L573: `Category aur PwD rank estimate hain; NTA inki table nahi deta.`
- L574: `Ye 2026 ke data par andaaza hai, guarantee nahi.`
- L581: `COMEDK marks 0 se 180 ke beech daalo.`
- L591: `Rank predictor`

### `backend/rank_tools.py`

302 lines · 4 fixed values · 3 notes · 32 texts

> JEELIVE.AI Rank tools beside the two predictors: NTA percentile -> rank, target marks for a chosen college, and the
> side-by-side compare of saved colleges. Same in-memory data as rank_predictor / rank_comedk / rank_bitsat, plus the
> JoSAA 2026 seat matrix (tools/rank_data/build_seat_matrix.py).

**Fixed values** (as written in the code):

```
L16   JEE_SEATS = {int(k): v for k, v in json.load(open(_SM))["seats"].items()} if _SM.exists() else {}
L17   LEVELS = ("tough", "normal", "easy")
L19   JEE_FEE_NOTE = "JoSAA college-wise fee publish nahi karta; JEE colleges ki fee college ki website par dekho."
L247  CS = "Computer Science"
```

**What each part does** (the code's own notes):

- `_crl_needed` (L44): The CRL a student needs for a closing rank: CSAB and JAC close on CRL, JoSAA category / PwD seats on their own rank.
- `_jee_seat` (L182): Saved JEE items carry prog, quota, gender and the readable path 'Home state · OBC-NCL (PwD) · Female-only'.
- `_college_one` (L250): One college as a whole: how many branches, the branch needing the fewest / most marks, its Computer Science seat, seats and fee. Marks = normal paper, the same numbers as Target marks (JEE: the student's easiest seat path).

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L19: `JoSAA college-wise fee publish nahi karta; JEE colleges ki fee college ki website par dekho.`
- L33: `Rank NTA JEE Main 2026 ke 15.38 lakh candidates ke percentile data se; same percentile par rank ki chhoti si range banti hai.`
- L34: `Category aur PwD rank estimate hain; NTA inki table nahi deta.`
- L35: `Marks = is percentile ke liye us type ki shift mein lagbhag kitne marks lage.`
- L56: `PwD rank`
- L56: `{s.cat}-PwD rank`
- L57: `{s.cat} rank`
- L71: `unknown state`
- L81: `College nahi mila.`
- L115: `Target = 2026 mein us round ki closing rank tak pahunchne ke liye lagbhag kitne marks (paper type ke hisaab se).`
- L116: `Sabse aasaan seat raasta liya gaya hai jo aapke category, state aur gender par khulta hai.`
- L117: `Cutoff har saal badalta hai; 10-15 marks extra ka target rakho.`
- L146: `Target = 2026 mein us round ki GM closing rank tak pahunchne ke liye lagbhag kitne marks (3 public analyses ki range).`
- L147: `COMEDK marks-rank table publish nahi karta; 5-10 marks extra ka target rakho.`
- L154: `BITSAT mein cutoff hi target hai: 2026 final cutoff, sab categories ke liye ek.`
- L155: `Safe = cutoff + 10, kyunki cutoff har saal 10-20 marks upar-neeche hota hai.`
- L163: `BITS {campus}`
- L200: `{inst['city']}, {inst['state']}`
- L207: `JoSAA seats (sab quota)`
- L216: `COMEDK rank`
- L216: `GM · All India`
- L218: `2025 final`
- L219: `GM seats`
- L225: `Sab categories, ek cutoff`
- L225: `score / {rank_bitsat.MAX}`
- L228: `BITS program-wise fee aur seats bits-pilani.ac.in par.`
- L233: `Closing rank: chhota number = mushkil seat. BITSAT mein ulta: zyada cutoff score = mushkil.`
- L234: `JEE seats = JoSAA 2026 seat matrix (us branch ki saari quota-category seats). COMEDK seats = sirf GM.`
- L247: `Computer Science`
- L261: `{c['city']}, {c['state']}`
- L290: `Marks = normal paper par 2026 ki final closing tak pahunchne ke liye lagbhag kitne marks. JEE: aapki category, state aur gender ka sabse aasaan seat raasta.`
- L291: `Sabse aasaan branch = jisme sabse kam marks chahiye; sabse mushkil = sabse zyada.`

### `backend/rank_seats.py`

544 lines · 2 fixed values · 7 notes · 39 texts

> JEELIVE.AI Rank: JEE Advanced (IIT + IISc seats of JoSAA 2026) and WBJEE (WBJEEB 2026 counselling) for every Rank tool.
>
> Data: rank_data/jee_adv_2026.json.gz (tools/rank_data/build_advanced.py) and rank_data/wbjee_2026.json.gz
> (tools/rank_data/build_wbjee.py), all official opening/closing ranks, every round, college-wise and branch-wise.
> JEE Advanced marks -> rank comes from the official JEE (Advanced) 2026 report tables; WBJEE does not publish one, so three
> public analyses are kept side by side (like COMEDK). Pure in-memory lookups; the website can call the same routes:
>   GET  /api/rank/x/{exam}/meta                 exam = adv | wb
>   POST /api/rank/x/{exam}/estimate | predict | college | branch | compare

**Fixed values** (as written in the code):

```
L18   CAT_LABEL = {"GEN": "General", "OPEN": "Open", "EWS": "EWS", "OBC-NCL": "OBC-NCL", "OBC": "OBC", "SC": "SC", "ST": "ST", "TFW": "TFW"}
L333  EXAMS = {}
```

**What each part does** (the code's own notes):

- `rank_at` (L122): Rank reached with these marks (inverse of the table); None below the list's last ranked marks.
- `own_path` (L171): No score: the seat a student of this profile would look at first.
- `band` (L270): (best, middle, worst) estimate for a list; an exact rank gets the small band that marks Borderline.
- `best` (L283): The eligible seat with the most room for this student (closing rank / own rank on that list).
- `row_of` (L367): A program's round-by-round line on one seat path (the student's best, or the profile's own path).
- `profile_student` (L383): With a score: the real student. Without: a stand-in that only carries the profile (for the seat path).
- `estimate` (L518): Rank predictor: marks -> every rank list the student is on (JEE Advanced) / GMR range with each analysis (WBJEE).

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L84: `JEE Advanced`
- L89: `CRL rank (rank card se)`
- L89: `Marks (out of 360)`
- L91: `Sirf IIT (aur IISc) seats, JoSAA 2026 Round 1-5. Category seat ki closing rank us category ki rank list mein hai.`
- L92: `Marks se rank: JEE (Advanced) 2026 ki official report (har 100vi rank ke marks). Category-PwD list report mein nahi, wo rank card se daalo.`
- L93: `Closing rank = us round mein seat par allot hui aakhri rank. Preparatory (P) ranks list mein nahi.`
- L143: `Marks ya CRL rank mein se koi ek daalo.`
- L163: `{CAT_LABEL[s.cat]}{(' (PwD)' if s.pwd else '')} · {('Female-only' if s.female else 'Gender-neutral')}`
- L166: `{self.list_of(s)} rank`
- L185: `GMR (rank card se)`
- L185: `Marks (out of 200)`
- L186: `WBJEE seats GMR (General Merit Rank) par bharti hain, category seats bhi GMR par. JEE(Main) seats JEE Main CRL par.`
- L187: `Home State seats sirf West Bengal domicile ke liye; All India seats sabke liye. TFW = Tuition Fee Waiver (income limit wale WB students).`
- L188: `WBJEEB marks-rank table publish nahi karta; marks se GMR 3 public analyses ki range hai. Rank card aa gaya ho to GMR daalo.`
- L229: `Marks ya GMR mein se koi ek daalo.`
- L230: `JEE Main CRL`
- L247: `All India`
- L247: `Home State`
- L247: `JEE Main seat · All India`
- L248: `{where} · {CAT_LABEL[s.cat]}{(' (PwD)' if s.pwd else '')}`
- L300: `lagbhag +{max(1, round(need - self.marks))} marks aur`
- L301: `{lst} lagbhag {fmt(max(1, lo - s.close))} aur upar chahiye`
- L338: `Exam nahi mila.`
- L350: `Category in mein se ek chuno: {', '.join(x.categories)}.`
- L352: `Marks {x.score_help['marks_min']} se {x.max_marks} ke beech daalo.`
- L393: `{('CRL' if x.key == 'adv' else 'GMR')} {fmt(f.rank)}`
- L393: `{f.marks} / {x.max_marks} marks`
- L394: `Rank {fmt(f.cat_rank or f.jee_rank or 0)}`
- L396: `Other state`
- L396: `WB domicile`
- L397: `JEE Main {fmt(f.jee_rank)}`
- L402: `{k} rank`
- L407: `{st.marks} marks par CRL mein jagah nahi (CRL ke aakhri rank par {x.lists['CRL'][-1][1]} marks).`
- L409: `{st.cat}-PwD rank report mein nahi; rank card se daaloge to {st.cat}-PwD seats bhi judengi.`
- L412: `{st.marks} marks par 3 analyses GMR {fmt(min(rs))} se {fmt(max(rs))} batate hain; beech ka andaaza {fmt(statistics.median(rs))}.`
- L458: `College nahi mila.`
- L473: `Branch nahi mili.`
- L508: `Aapki profile ({summary_profile(x, st)}) ke seat path par, {x.rounds[-1]} tak ki closing rank.`
- L523: `Marks daalo.`

### `backend/rank_cutoff.py`

335 lines · 8 fixed values · 4 notes · 70 texts

> JEELIVE.AI Rank: Cut off. The student picks ONE thing, a college or a branch, and sees every round's 2026 cut-off:
>
>     by = "college"  ->  every branch of that college
>     by = "branch"   ->  the 100 most wanted college-branches of that branch
>
> A score (marks, percentile or rank) is optional. With it only the rows the student can reach stay: Safe, Likely and
> Borderline, by the College predictor's own rule (rank_predictor.judge / rank_comedk.Student.judge / rank_bitsat.chance).
> JEE Main, COMEDK and BITSAT; the same in-memory data as every other Rank tool, so an answer takes a few milliseconds.

**Fixed values** (as written in the code):

```
L20   LIMIT = 100
L21   NEAR = 3
L22   KIND = {"NIT": "NIT", "IIIT": "IIIT", "GFTI": "GFTI", "DELHI": "JAC Delhi"}
L23   JEE_COLUMNS, JAC_COLUMNS = rp.JOSAA_ROUNDS, rp.JAC_ROUNDS[:4]
L24   COMEDK_MID = [ck.mid_rank(m) for m in range(ck.MAX_MARKS + 1)]
L25   ELIGIBLE = "Eligible = Safe + Likely + Borderline, College world wala hi rule. Borderline kinare par hai, pakka nahi."
L285  SHORT = {"Computer Science": "CSE CS", "AI & Data Science": "AI ML DS AIML AIDS", "Information Technology": "IT", "Mathematics & Computing": "MnC MNC", "Electronics & Communication": "ECE EC ENTC VLSI", "Electrical": "EE EEE", "Instrumentation": "EIE ICE", "Mechanical": "ME Mech", "Civil": "CE", "Chemical": "CH ChE", "Metallurgy & Materials": "MME Meta", "Production & Industrial": "PIE", "Aerospace": "AE Aero", "Biotechnology": "BT Biotech", "Cyber Security & IoT": "Cyber IoT", "Information Science & IT": "ISE IT"}
L326  OPTIONS = _options()
```

**What each part does** (the code's own notes):

- `_cell` (L39): One round of one row. state: "in" = the whole rank range is inside, "edge" = only part of it, "out".
- `_trend` (L55): Last year vs this year's closing. higher_harder: a bigger number is tougher (BITSAT score). For a closing rank a smaller number is tougher. dir = "tough" / "easy" / "same" so the app can draw an up / down / level arrow.
- `_answer` (L68): rows = every row that passed, most wanted first; a branch list keeps the first LIMIT of them.
- `_options` (L295): Everything the two pickers need, per exam. `key` goes back to POST /rank/cutoff exactly as it is.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L22: `JAC Delhi`
- L25: `Eligible = Safe + Likely + Borderline, College world wala hi rule. Borderline kinare par hai, pakka nahi.`
- L62: `≈ pichhle saal jaisa`
- L65: `is saal aur mushkil`
- L65: `is saal thoda aasaan`
- L101: `{inst['city']}, {inst['state']}`
- L110: `Closing {rp.fmt(close)} {rank_type} · {own[rnd]} · {path}`
- L116: `JEE Main marks −75 se 300 ke beech daalo.`
- L119: `College nahi mila.`
- L123: `{KIND[inst['type']]} · {inst['city']}, {inst['state']}`
- L126: `Branch nahi mili.`
- L128: `JEE Main 2026 · NIT, IIIT, GFTI aur Delhi (JAC)`
- L145: `Closing rank = us round mein us seat par allot hui aakhri rank. Chhota number = mushkil seat.`
- L146: `Har row ka seat raasta likha hai: aapki category, gender, PwD aur home state par khulne wala sabse aasaan raasta.`
- L147: `JoSAA rounds (R1–R5) seat ke apne rank type par band hote hain; CSAB 1 aur CSAB 2 hamesha CRL par.`
- L148: `≈ Marks = final closing tak pahunchne ke liye lagbhag kitne marks (aapka chuna hua paper type).`
- L150: `JAC Delhi (DTU, NSUT, IIIT-Delhi, IGDTUW): sirf R1–R4. Upgrade aur Spot round ki rank JAC ne publish nahi ki.`
- L166: `({body.level.capitalize()} paper)`
- L168: `{_pct(res['percentile'])} percentile`
- L170: `rank {_rng(res['crl'])} (CRL)`
- L174: `CSAB 1 / CSAB 2 sirf bachi hui seats ke round hain: jo seat sirf wahan se milti hai wo hamesha Borderline hai, isliye uska box peela.`
- L180: `{rp.fmt(r[0])} – {rp.fmt(r[1])}`
- L184: `{r[0]:.2f} – {r[1]:.2f}`
- L194: `COMEDK rank`
- L194: `GM · All India`
- L195: `2025 final`
- L199: `COMEDK 2026 closing {ck.fmt(s.close)} · {ck.ROUNDS[s.rnd]} · GM`
- L204: `COMEDK mein percentile nahi chalta. Marks ya rank daalo.`
- L206: `COMEDK marks 0 se 180 ke beech daalo.`
- L208: `COMEDK rank 1 se 2,00,000 ke beech daalo.`
- L213: `COMEDK · GM · {c['city'] or 'Karnataka'}`
- L218: `COMEDK 2026 · GM (All India) seats`
- L219: `Closing rank = us round mein GM seat par allot hui aakhri rank. Chhota number = mushkil seat.`
- L220: `— = us round mein is seat par allotment nahi hua.`
- L220: `≈ Marks = final closing tak pahunchne ke liye lagbhag kitne marks (180 mein se).`
- L230: `COMEDK marks-rank table publish nahi karta, isliye marks se rank ek andaaza hai.`
- L231: `{body.marks} / {ck.MAX_MARKS} marks ≈ rank {_rng(st.shown)} (beech ka andaaza {rp.fmt(st.mid)}) ≈ {_pct(est['percentile'])} percentile`
- L232: `Rank {rp.fmt(body.rank)} · GM (All India)`
- L244: `Sab categories, ek cutoff`
- L245: `score / {rb.MAX}`
- L249: `BITSAT 2026 cutoff {r['cutoff']} / {rb.MAX}`
- L254: `BITSAT mein sirf score chalta hai (390 mein se).`
- L258: `Campus nahi mila.`
- L259: `BITSAT · {body.key} campus`
- L263: `Program nahi mila.`
- L264: `BITSAT · Pilani, Goa aur Hyderabad`
- L266: `BITS round-wise cutoff publish nahi karta. Yahan 5 saal ke final cutoff score hain; sabse naya saal hi aaj ka cutoff hai.`
- L267: `Cutoff score: bada number = mushkil. Aapka score cutoff ke barabar ya zyada ho to seat milti hai.`
- L273: `{body.marks} / {rb.MAX}`
- L274: `Score {body.marks} / {rb.MAX} · BITSAT mein percentile aur rank publish nahi hote, seedha cutoff score se milaya`
- L275: `+{r['cutoff'] - body.marks} marks aur`
- L277: `Eligible = Safe (cutoff se 10+ upar), Likely (cutoff ya upar) aur Borderline (cutoff se 5 tak neeche, pakka nahi).`
- L285: `AI ML DS AIML AIDS`
- L285: `CSE CS`
- L285: `MnC MNC`
- L286: `ECE EC ENTC VLSI`
- L286: `EE EEE`
- L286: `EIE ICE`
- L286: `ME Mech`
- L287: `AE Aero`
- L287: `BT Biotech`
- L287: `CH ChE`
- L287: `MME Meta`
- L288: `Cyber IoT`
- L288: `ISE IT`
- L308: `JEE Main`
- L309: `{KIND[rp.INST[i]['type']]} · {rp.INST[i]['city']}, {rp.INST[i]['state']}`
- L311: `{len(jee_progs[g])} college-branch · {len({rp.PROGS[p]['inst'] for p in jee_progs[g]})} colleges`
- L316: `{len(v)} college-course · {len({s.code for s in v})} colleges`
- L319: `{sum((r['campus'] == c for r in rb.ROWS))} programs`

### `backend/rank_bitsat.py`

58 lines · 4 fixed values · 0 notes · 6 texts

> JEELIVE.AI Rank: BITSAT score -> BITS Pilani / Goa / Hyderabad programs, from the official 2022-2026 final cut-offs.
>
> BITSAT has no category quota, so one cut-off per program decides everything. Data: rank_data/bitsat_cutoffs.json.

**Fixed values** (as written in the code):

```
L12   SOURCE, MAX, YEARS, NAMES = _B["source"], _B["max"], _B["years"], _B["programs"]
L13   COLLEGE = {"Pilani": "BITS Pilani", "Goa": "BITS Goa", "Hyderabad": "BITS Hyderabad"}
L20   ROWS = sorted(({"id": f"{c}-{k}", "campus": c, "college": COLLEGE[c], "program": NAMES[k], "degree": _degree(NAMES[k]), "history": h, "cutoff": h[-1], "last": h[-2]} for c, progs in _B["campus"].items() for k, h in progs.items()), key=lambda r: (-r["cutoff"], r["id"]))
L23   NOTES = ["BITSAT mein category reservation nahi hai, sabke liye ek hi cutoff.", "Cutoff har saal 10-20 marks upar-neeche hota hai (2024 se 2025 mein lagbhag 20 gira, 2026 mein phir chadha).", "Same score par seats kam padein to PCM marks se tie todi jaati hai."]
```

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L13: `BITS Goa`
- L13: `BITS Hyderabad`
- L13: `BITS Pilani`
- L23: `BITSAT mein category reservation nahi hai, sabke liye ek hi cutoff.`
- L24: `Cutoff har saal 10-20 marks upar-neeche hota hai (2024 se 2025 mein lagbhag 20 gira, 2026 mein phir chadha).`
- L25: `Same score par seats kam padein to PCM marks se tie todi jaati hai.`

### `backend/rank_comedk.py`

288 lines · 12 fixed values · 3 notes · 36 texts

> JEELIVE.AI Rank: COMEDK UGET 2026 marks or rank -> Karnataka college-course, GM (General Merit, All India) seats only.
>
> Data: rank_data/comedk_2026.json (official COMEDK Round 1-4 cut-off PDFs, 2025 final, 2026 seat & fee matrix),
> built by tools/rank_data/build_comedk.py. Pure in-memory lookups, so a result comes back in a few milliseconds.

**Fixed values** (as written in the code):

```
L15   ROUNDS, CURVES = _D["rounds"], _D["candidates"], _D["marks_rank"]
L16   MAX_MARKS = 180
L18   GROUPS = { "Computer Science": "CS CR CN CE CIT CCC FSD SPE CBD CSD CG CB CM QC", "AI & Data Science": "AI AD CA CI CD CP DS AIF", "Cyber Security & IoT": "CY CX IC CO CSB", "Information Science & IT": "IS IFS IST INT ITE IAR IDA", "Electronics & Communication": "EC ED EES ELE ET EI MD VL VLS UE", "Electrical": "EE EEC ECE", "Mechanical & Robotics": "ME AU AVE MT AR RBE RA RI ROB IM IP MR", "Aeronautical & Aerospace": "AE AS", "Civil & Planning": "CV BP IMP", "Chemical & Biotech": "CH BT BM CC TX AG AL", "Design": "BD DC DF DI DL DE", }
L31   GROUP_OF = {cc: g for g, codes in GROUPS.items() for cc in codes.split()}
L32   GROUP_NAMES = list(GROUPS) + ["Other"]
L33   NOTES = ["Sirf GM (General Merit, All India) seats. KKR (Kalyana Karnataka) quota is list mein nahi.", "Closing rank = us round mein GM seat par allot hui aakhri rank. Khaali round = us round mein is seat par allotment nahi hua.", "Fee = 2026 ki saalana total fee (tuition + other), COMEDK seat matrix se."]
L36   SOURCES = [{"label": f"COMEDK 2026 Round {i} cut-off", "url": _D["sources"][f"r{i}"]} for i in range(1, 5)] + [ {"label": "COMEDK 2025 cut-off, all rounds", "url": _D["sources"]["y25"]}, {"label": "COMEDK 2026 seat matrix & fee", "url": _D["sources"]["fee"]}, ] + [{"label": c["label"], "url": c["url"]} for c in CURVES]
L40   OFFICIAL = "https://www.comedk.org/"
L81   SEATS = [Seat(code, cc, rnds, y25) for code, cc, cat, rnds, y25 in _D["rows"] if cat == "GM" and any(rnds)]
L83   BY_COLLEGE = {}
L94   INFO = {code: college_info(code) for code in _D["colleges"]}
L173  MIX = (("borderline", 20), ("likely", 15), ("safe", 15))
```

**What each part does** (the code's own notes):

- `marks_for` (L64): Fewest marks whose middle estimate reaches this rank.
- `ladder_line` (L240): Same rule as the app's round ladder: surely in once the worst estimate is inside, borderline if only the best is.
- `estimate` (L271): Rank predictor: COMEDK marks -> rank range (3 public analyses) and percentile, no colleges.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L19: `CS CR CN CE CIT CCC FSD SPE CBD CSD CG CB CM QC`
- L20: `AI AD CA CI CD CP DS AIF`
- L21: `CY CX IC CO CSB`
- L22: `IS IFS IST INT ITE IAR IDA`
- L23: `EC ED EES ELE ET EI MD VL VLS UE`
- L24: `EE EEC ECE`
- L25: `ME AU AVE MT AR RBE RA RI ROB IM IP MR`
- L26: `AE AS`
- L27: `CV BP IMP`
- L28: `CH BT BM CC TX AG AL`
- L29: `BD DC DF DI DL DE`
- L33: `Sirf GM (General Merit, All India) seats. KKR (Kalyana Karnataka) quota is list mein nahi.`
- L34: `Closing rank = us round mein GM seat par allot hui aakhri rank. Khaali round = us round mein is seat par allotment nahi hua.`
- L35: `Fee = 2026 ki saalana total fee (tuition + other), COMEDK seat matrix se.`
- L36: `COMEDK 2026 Round {i} cut-off`
- L37: `COMEDK 2025 cut-off, all rounds`
- L38: `COMEDK 2026 seat matrix & fee`
- L133: `Marks ya rank mein se koi ek daalo.`
- L155: `lagbhag +{max(1, marks_for(close) - self.f.marks)} marks aur`
- L156: `rank lagbhag {fmt(self.f.rank - close)} aur upar chahiye`
- L215: `GM · All India`
- L215: `Rank {fmt(f.rank)}`
- L215: `{f.marks} / {MAX_MARKS} marks`
- L217: `{f.marks} marks par 3 alag analysis rank {fmt(st.lo)} se {fmt(st.hi)} tak batate hain; beech ka andaaza {fmt(st.mid)}.`
- L219: `COMEDK marks-rank table publish nahi karta, isliye ye andaaza hai. Rank card aa gaya ho to Rank daalo.`
- L245: `{name}: aapki rank {sure} se andar aati hai.`
- L247: `{name}: {maybe} se borderline, aapki range ke andar par pakka nahi.`
- L248: `{name}: aapki rank kisi round ki closing rank tak nahi pahunchi.`
- L253: `College nahi mila.`
- L266: `Aapki rank is college ke kisi course ke kisi round mein andar nahi aayi.`
- L267: `COMEDK rank`
- L268: `2025 final`
- L280: `{marks} / {MAX_MARKS} marks · COMEDK 2026`
- L282: `COMEDK mein sabki ek hi merit list hai, isliye category aur paper type se rank nahi badalta.`
- L283: `COMEDK marks-rank table publish nahi karta; ye 3 public analyses ki range hai.`
- L284: `Percentile = lagbhag kitne % students aapse peeche rahe ({fmt(N)} ne paper diya).`

### `backend/rank_pdf.py`

565 lines · 14 fixed values · 5 notes · 147 texts

> JEELIVE.AI Rank: print-friendly PDFs (white A4) of the Rank tab's college lists.
>
> Every PDF is built from the same functions that answer the screen (rank_predictor, rank_comedk, rank_bitsat, rank_tools),
> so the paper and the app always show the same numbers. Made on the server, so the app itself does not grow at all;
> the two fonts are subset into each file (a 50-row list is ~40-70 KB).

**Fixed values** (as written in the code):

```
L34   RED, INK, MUTED = colors.HexColor("#A3122A"), colors.HexColor("#1B1B1F"), colors.HexColor("#5F6368")
L35   LINE, ZEBRA, HEAD, BOX = colors.HexColor("#DADADA"), colors.HexColor("#F7F7F8"), colors.HexColor("#F3ECEC"), colors.HexColor("#FBF6F6")
L36   TAGS = {"safe": ("Safe", "#1E7B34", "#E6F4EA"), "likely": ("Likely", "#1F5FAD", "#E7EFFA"), "borderline": ("Borderline", "#B8461B", "#FDECE4")}
L37   KIND = {"NIT": "NIT", "IIIT": "IIIT", "GFTI": "GFTI", "DELHI": "JAC Delhi"}
L38   SEGMENT = {"all": "Sab colleges", "NIT": "Sirf NIT", "IIIT": "Sirf IIIT", "GFTI": "Sirf GFTI", "DELHI": "Sirf Delhi (JAC)"}
L39   CATEGORY = {"GEN": "General", "EWS": "EWS", "OBC-NCL": "OBC-NCL", "SC": "SC", "ST": "ST"}
L40   AREA = {"all": "Sab shehar", "blr": "Sirf Bengaluru", "other": "Bengaluru ke bahar"}
L43   ESTIMATE = "2026 ke official data par estimate, guarantee nahi. Asli cutoff har saal badalta hai."
L44   IST = timezone(timedelta(hours=5, minutes=30))
L45   NUM = 6.8
L53   TITLE, SUB, H2 = _st(15, True, lead=19), _st(8.6, color=MUTED, after=6), _st(10.5, True, RED, after=4)
L54   CELL, CELL_C, SMALL, NOTE = _st(7.4), _st(NUM, align=1), _st(6.4, color=MUTED), _st(6.9, color=MUTED, after=1.5)
L55   BOX_BIG, BOX_TXT = _st(10, True, lead=13), _st(7.8, lead=10.4)
L424  EXAM = {"jee": "JEE Main", "comedk": "COMEDK", "bitsat": "BITSAT"}
```

**What each part does** (the code's own notes):

- `short_gap` (L78): 'lagbhag +6 marks aur' -> '+6 marks' (fits the narrow chance column).
- `_box` (L160): The student's score in a soft panel with a blood-red edge, like the top of the Rank Card.
- `_table` (L177): A clean list table: tinted header with a red rule, zebra rows, numbers centred. tags = (col, row, tag) tints.
- `_mine` (L191): The round whose closing decided the chance: bold blood red.
- `_jee_table` (L205): entries = [(prog, close, rnd, label, seat, tag or gap)], in the screen's order. JAC Delhi rows fill R1–R4 only (JAC has no R5 / CSAB, and its Upgrade / Spot ranks were never published).

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L37: `JAC Delhi`
- L38: `Sab colleges`
- L38: `Sirf Delhi (JAC)`
- L38: `Sirf GFTI`
- L38: `Sirf IIIT`
- L38: `Sirf NIT`
- L40: `Bengaluru ke bahar`
- L40: `Sab shehar`
- L40: `Sirf Bengaluru`
- L43: `2026 ke official data par estimate, guarantee nahi. Asli cutoff har saal badalta hai.`
- L71: `{rp.fmt(r[0])} – {rp.fmt(r[1])}`
- L75: `{r[0]:.2f} – {r[1]:.2f}`
- L80: `^lagbhag |\s+aur$`
- L87: `<font name="JLB" color="{ink}">{label}</font>`
- L91: `<font color="#B8461B">{e(short_gap(text))}</font>`
- L149: `JEELIVE.AI Rank`
- L149: `JEELIVE.AI · {title}`
- L153: `attachment; filename="{name}"`
- L172: `<font name="JLB" color="{TAGS[k][1]}">{TAGS[k][0]}</font> {d}`
- L173: `aaram se mil sakti hai`
- L173: `milne ke achhe chances`
- L173: `pakki nahi`
- L174: `·   {extra}`
- L211: `· CSAB = CRL`
- L211: `· JAC: sirf R1–R4`
- L212: `""<b>{e(inst['short'])}</b> <font size="6" color="#5F6368">{KIND[inst['type']]}</font><br/>{e(pr['name'])}{(' (' + e(pr['degree']) + ')' if pr['degree'] else '')}<br/><font size="6.1" color="#5F6368">{e(rp.path_label(s))} · {e(unit)}</font>""`
- L221: `College · Branch · Seat`
- L221: `Kitna door`
- L240: `Expected percentile <b>{pct_rng(res['percentile'])}</b>   ·   Expected rank (CRL) <b>{rng(res['crl'])}</b>`
- L241: `·   {e(res['cat_rank']['label'])} <b>{rng(res['cat_rank']['range'])}</b>`
- L242: `·   {e(res['pwd_rank']['label'])} <b>{rng(res['pwd_rank']['range'])}</b>`
- L244: `List: <b>{SEGMENT[body.segment]}</b> · Branch: <b>{e(', '.join(body.branches) or 'All branches')}</b> · Top {len(entries)} college-branch (Borderline {count['borderline']}, Likely {count['likely']}, Safe {count['safe']}) · aapki pahunch mein kul {sum((1 for prog in best if seg_ok(prog)))}`
- L247: `College world · JEE Main 2026`
- L247: `Har college-branch ki round-wise closing rank, 2025 ka final round, seats aur aapka chance.`
- L248: `<font name="JLB" color="#A3122A">Laal number</font> = jis round ki closing se chance nikala`
- L249: `Top {len(entries)} college-branch`
- L250: `Is filter mein 2026 ki koi seat aapki rank tak nahi gayi.`
- L252: `Bas thoda sa door`
- L253: `* Seats = JoSAA 2026 seat matrix: us branch ki saari seats (sab quota aur category). JAC Delhi: R1–R4 hi hote hain; Upgrade / Spot round ki rank JAC ne publish nahi ki.`
- L254: `Closing: JoSAA rounds mein seat ke apne rank type par (CRL / category rank / PwD rank), CSAB rounds hamesha CRL par.`
- L255: `Data: NTA JEE Main 2026, JoSAA 2026 Round 1–5, CSAB Special 2026 Round 1–2, JAC Delhi 2026 Round 1–4. Trend: JoSAA 2025 final round.`
- L271: `""<b>{e(c['short'])}</b> <font size="6" color="#5F6368">{e(c['city'])}</font><br/>{e(ck._D['courses'].get(s.cc, s.cc))}""`
- L279: `2025 final`
- L279: `College · Course`
- L279: `Fee / saal`
- L279: `GM seats`
- L289: `{('Expected rank' if res['from_marks'] else 'Rank')} (GM) <b>{rng(res['rank'])}</b>   ·   <b>{in_reach}</b> of {total} GM college-course pahunch mein`
- L291: `List: <b>{AREA[body.area]}</b> · Branch: <b>{e(', '.join(body.branches) or 'All branches')}</b> · Top {len(chosen)} college-course (Borderline {count['borderline']}, Likely {count['likely']}, Safe {count['safe']})`
- L293: `College world · COMEDK UGET 2026`
- L293: `Sirf GM (General Merit, All India) seats: round-wise closing rank, 2025 final, GM seats, fee aur chance.`
- L294: `<font name="JLB" color="#A3122A">Laal number</font> = final closing (sabse aakhri allotment)`
- L295: `Top {len(chosen)} college-course`
- L296: `Is filter mein 2026 ki koi GM seat aapki rank tak nahi gayi.`
- L299: `Fee = COMEDK 2026 seat matrix ki saalana fee (GM). — = us round mein allotment nahi.`
- L300: `Data: COMEDK 2026 Round 1–4 cut-off ranks, 2025 final cut-off, 2026 seat matrix & fee. Marks se rank: 3 public analyses (2024–2026).`
- L304: `College world · COMEDK 2026`
- L314: `+{-d} marks`
- L317: `Aapka score`
- L317: `Campus · Program`
- L325: `2026 cutoff se <b>{r['cleared_all']}</b> of {r['total_all']} BITS programs clear`
- L326: `Abhi koi program clear nahi.`
- L326: `Best: <b>{e(r['best']['college'])} · {e(r['best']['program'])}</b> (cutoff {r['best']['cutoff']})`
- L327: `Agla target: {e(r['target']['college'])} · {e(r['target']['program'])}, +{r['target']['gap']} marks aur (cutoff {r['target']['cutoff']})`
- L328: `List: <b>{('Sab campus' if body.campus == 'all' else body.campus)}</b> · Degree: <b>{('Sab' if body.degree == 'all' else body.degree)}</b>`
- L329: `College world · BITSAT 2026`
- L329: `Har BITS program ki official 2022–2026 final cutoff (score / 390) aur aapka chance.`
- L330: `Aapka score = aapka score minus 2026 cutoff`
- L330: `{r['score']} / {r['max']} · BITSAT 2026`
- L331: `Aapki pahunch mein`
- L331: `Is score par koi program 2026 cutoff ke paas nahi.`
- L335: `Baaki programs`
- L348: `Har branch ke liye: 2026 ki closing rank tak pahunchne ke liye lagbhag kitne marks (Tough / Normal / Easy paper).`
- L348: `Target marks · {c['short']}`
- L350: `Home state nahi chuna`
- L350: `Home state {body.state}`
- L351: `Aapki details: <b>{e(profile)}</b>`
- L351: `{e(c['city'])}, {e(c['state'])} · {KIND[c['type']]} · {len(d['rows'])} branches`
- L353: `Aapke category / state / gender ke liye is college mein 2026 ki koi seat nahi thi.`
- L356: `""<b>{i}. {e(r['branch'])}{(' (' + e(r['degree']) + ')' if r['degree'] else '')}</b>   <font size="6.6" color="#5F6368">{e(r['path'])} · {e(r['rank_type'])}{(' · ' + str(r['seats']) + ' seats' if r['seats'] else '')}</font>""`
- L358: `""Target ({e(f['label'])} closing {n(f['close'])}): <font name="JLB" color="#A3122A">Normal {f['marks']['normal']}+</font>  ·  Tough {f['marks']['tough']}+  ·  Easy {f['marks']['easy']}+  ·  {f['pct']:.2f} percentile""`
- L360: `·  2025 final closing {n(r['y25'])}`
- L375: `Closing: JoSAA rounds mein seat ke apne rank type par, CSAB rounds CRL par. —* = JAC ne Upgrade / Spot round ki rank publish nahi ki.`
- L385: `""{e(x['close'] and n(x['close']))}<br/><font size="6" color="#5F6368">{x['mid']} marks</font>""`
- L389: `""<font name="JLB" color="#A3122A">{f['mid']}+</font><br/><font size="6" color="#5F6368">{f['marks'][0]}–{f['marks'][1]}</font>""`
- L392: `Har course ke liye: 2026 ki GM closing rank tak pahunchne ke liye lagbhag kitne marks (out of 180).`
- L393: `{e(c['city'])} · Sirf GM (All India) seats · {len(d['rows'])} courses`
- L395: `Har round: closing rank aur neeche us rank ke liye lagbhag marks (3 analyses ka beech ka andaaza).`
- L408: `""<font name="JLB" color="#A3122A">{r['cutoff']}+</font>""`
- L409: `Safe target`
- L409: `Target 2026`
- L410: `Har BITS program ka target score (out of 390): official 2026 final cutoff, aur safe target = cutoff + 10.`
- L410: `Target marks · BITSAT 2026`
- L411: `BITS {body.campus}`
- L411: `Sab campus`
- L411: `{len(rows)} programs · score / {d['max']}`
- L424: `JEE Main`
- L428: `{e(x['label'])} <b>{n(x['close'])}</b>{(' CRL' if x.get('crl') and x['close'] else '')}`
- L440: `""<font size="6.3" color="#5F6368">{EXAM[c['exam']]}</font><br/><b>{e(c.get('title') or '—')}</b>""`
- L441: `Ye seat 2026 ke data mein nahi mili.`
- L442: `Branch / course`
- L444: `""<font name="JLB" size="9">{n(c['final']['close'])}</font>  <font size="6.2" color="#5F6368">{e(c['final']['label'])} · {e(c['rank_label'])}</font>""`
- L444: `Final cutoff`
- L446: `<br/><font name="JLB" color="#1E7B34" size="6.4">sabse aasaan</font>`
- L449: `Round-wise closing`
- L450: `""<font color="#5F6368">{e(c['rounds'][r]['label'])}</font>  <b>{n(c['rounds'][r]['close'])}</b>""`
- L451: `<font size="5.8" color="#5F6368">CRL</font>`
- L453: `""{n(c['prev']['close'])}  <font size="6" color="#5F6368">{e(c['prev']['label'])}</font>""`
- L453: `Pichhla saal`
- L454: `""<b>{c['seats']}</b>  <font size="6" color="#5F6368">{e(c.get('seats_label') or '')}</font>""`
- L455: `website par *`
- L456: `Aapka chance`
- L473: `Meri colleges · Compare + saved list`
- L473: `Saved colleges ki puri details: round-wise closing, final, pichhla saal, seats, fee aur aapka chance.`
- L474: `{EXAM[x]} {sum((1 for c in cols if c['exam'] == x))}`
- L475: `Side by side: {len(pick)} chune hue`
- L475: `{len(cols)} saved colleges`
- L477: `Side by side`
- L481: `Ye seat 2026 ke data mein nahi mili. App mein isko dobara save karo.`
- L483: `""<b>{e(c['title'])}</b> <font size="6" color="#5F6368">{e(c['place'])}</font><br/>{e(c['sub'])}<br/><font size="6.1" color="#5F6368">{e(c['path'])} · {e(c['rank_label'])}</font>""`
- L485: `""<b>{n(c['final']['close'])}</b> <font size="6" color="#5F6368">{e(c['final']['label'])}</font>""`
- L486: `""<br/><font size="6" color="#5F6368">{e(c['prev']['label'])}: {n(c['prev']['close'])}</font>""`
- L487: `<b>{c['seats']}</b> seats`
- L489: `Final · pichhla`
- L489: `Seats · fee`
- L491: `Saved colleges ({len(cols)})`
- L493: `* {x}`
- L493: `Closing rank: chhota number = mushkil seat. BITSAT mein ulta: zyada cutoff score = mushkil.`
- L494: `JEE seats = JoSAA 2026 seat matrix (us branch ki saari quota-category seats). COMEDK seats = sirf GM. CRL = CSAB round, CRL par band.`
- L495: `Aapka chance = jab save kiya tab ke score se.`
- L496: `Meri colleges`
- L513: `""<b>{e(r['branch'])}</b><br/><font size="6.1" color="#5F6368">{e(r['path'])}</font>""`
- L515: `""<b>{e(r['college'])}</b> <font size="6" color="#5F6368">{e(r.get('kind') or '')}</font><br/>{e(r['branch'])}<br/><font size="6.1" color="#5F6368">{e(r['place'])}</font>""`
- L520: `''<br/><font size="6" color="{tcol}">{arrow} {e(r['trend']['label'])}</font>''`
- L528: `College · Branch`
- L535: `closing rank`
- L535: `cutoff score`
- L536: `Cut off · {EXAM[data['exam']]} 2026 · {e(data['title'])}`
- L537: `, aur aapka chance`
- L537: `{e(data['sub'])} — har round ka 2026 {unit}`
- L540: `""<font name="JLB" color="#1E7B34">Safe {you['counts']['safe']}</font>   ·   <font name="JLB" color="#1F5FAD">Likely {you['counts']['likely']}</font>   ·   <font name="JLB" color="#B8461B">Borderline {you['counts']['borderline']}</font>""`
- L544: `{data['eligible']} / {data['total']} eligible`
- L547: `Eligible college-branch`
- L547: `Saare options`
- L547: `Top 100 college-branch`
- L548: `{heading} ({len(data['rows'])})`
- L549: `Is score par yahan 2026 mein koi option eligible nahi tha.`
- L554: `Cut off · {EXAM[data['exam']]}`

### `backend/dream.py`

148 lines · 1 fixed values · 5 notes · 3 texts

> Dream colleges (up to 5 per exam) and recent full-mock scores, kept with the student's account: every phone and
> the browser show the same list. A phone sends its list together with the account list it was edited from, so a
> change made on one device never wipes one made on another (or the account's own dreams).

**Fixed values** (as written in the code):

```
L14   MAX_DREAMS, MAX_MOCKS, MAX_DROPPED = 5, 30, 200
```

**What each part does** (the code's own notes):

- `merge` (L49): The phone's changes applied to the account's current list: dreams it removed (in `base`, not in `mine`) go, dreams it added (not in `base`) join while that exam has a free slot, dreams added elsewhere stay.
- `save_dreams` (L83): The phone's list after its changes, merged into the account's current list; returns the account's list.
- `add_mocks` (L112): Released full mocks seen on any device; the same mock again replaces its older copy. Newest 30 are kept.
- `drop_mock` (L125): Takes one paper out of the account's mocks: the app found it is not a full mock (a long chapter test that an older version of the app counted). Its id is remembered (up to 200 a student) and handed out with the list, so a phone that still holds the paper takes it out of its own copy as well.
- `cheered` (L138): Dreams whose "Dream Unlocked" celebration has played, so no device plays it again.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L88: `Ek college do baar hai.`
- L90: `Har exam ke {MAX_DREAMS} dream college hi ho sakte hain.`
- L109: `Abhi bahut badlav ek saath aa rahe hain. Thodi der mein phir try hoga.`

## Stories on JEELIVE's server

### `backend/stories.py`

644 lines · 17 fixed values · 13 notes · 36 texts

> Home's Stories row (6 Dec 2026, plan/plan_contacts_stories.md): which of the nine feature stories show, in what
> order, under what name, and which ones are "Jaldi aa raha" (soon).
>
> GET /api/app/stories is public and the same for every student (no sign-in, nothing personal). The owner changes it on
> /api/owner/stories (the same sign-in as the deletion panel and App Health). The app itself knows what every story id
> opens; this server only orders, names and switches them. So an id the app does not know is never accepted, and a story
> added to the app later shows in its default place until the owner moves it. A phone sees a change within a minute.

**Fixed values** (as written in the code):

```
L30   STORIES = (("friends", "Friends", "live"), ("pyq", "JEE PYQs", "live"), ("bitsat", "BITSAT", "live"), ("bloodline", "Bloodline", "live"), ("wingfire", "Wing Fire", "live"), ("chapters", "Chapter-wise", "live"), ("comedk", "COMEDK Mocks", "soon"), ("wb", "WB Mocks", "soon"), ("advanced", "JEE Advanced Mock", "soon"))
L33   IDS = tuple(s[0] for s in STORIES)
L34   NAME_MAX, KEEP_HISTORY, FRESH_S = 24, 50, 30
L37   EDITION_S, IST_S = 12 * 3600, 19800
L42   SOON_IDS = ("comedk", "wb", "advanced")
L43   DATE_DEFAULTS = {"advanced": {"date": "2027-05-23", "source": "https://jeeadv.ac.in"}}
L44   DATE_MIN, DATE_MAX = Day(2026, 1, 1), Day(2030, 12, 31)
L52   DESTS = ("story", "rank", "pyq", "bitsat", "bloodline", "wingfire", "chapters", "rapid", "gang", "tests", "mission")
L53   CARDS_MAX, TITLE_MAX, LINE_MAX, LABEL_MAX = 8, 40, 120, 22
L55   CARD_PUBLIC = ("id", "story", "title", "line", "label", "to", "when", "start", "end")
L197  ART_TYPES = ("image/webp", "image/png", "image/jpeg")
L198  ART_IN_MAX, ART_OUT_MAX, ART_SIZE, ART_MIN, ART_PIXELS_MAX = 3_000_000, 64_000, (800, 600), (400, 300), 40_000_000
L199  ART_APP = "jeelive-ai"
L255  TAP_BUTTONS = ("open", "main", "second", "card")
L256  TAPS_PER_MINUTE = 60
L257  IST_TZ = timezone(timedelta(seconds=IST_S))
L258  STORY_ORDER = [s[0] for s in STORIES]
```

**What each part does** (the code's own notes):

- `dates_of` (L104): Each coming-soon story's date and source: the owner's (a removed one stays removed), else what the app ships with.
- `owner_dates` (L114): dates_of plus who saved each one and when, for the owner page.
- `cards_of` (L187): The owner's saved cards (anything unreadable left out).
- `store_object` (L229): Puts the bytes in Emergent Object Storage at a new path; the path it was stored at.
- `taps_of` (L272): {day: {story: {open, main, second, card, cards: {card id: n}}}} for these India days.
- `merged` (L286): The owner's order, names and states for the ids the app knows; any other built-in story after them as it ships.
- `save_art` (L376): The owner's own picture for a coming-soon story (the body is the file itself).
- `previous_art` (L398): Back to the picture this story had before the current one (it becomes the current one again; nothing is lost).
- `picture` (L417): A coming-soon story's picture. Asked for with its version (?v=, from the row's answer) it is kept for a year.
- `save_date` (L464): Sets (or, with no date, removes) one coming-soon story's exam date. Every change is kept in date_history.
- `save_cards` (L475): The owner's story cards, all at once (a card left out is no longer shown). Every version stays in cards_history.
- `tap` (L488): One story open or button tap, counted (see TAP_BUTTONS).
- `owner_taps` (L507): Opens and taps of the last 14 India days, per story and per day, for the owner page.

**Texts** (messages, names and lines the server sends; some are shown to students, some are keys of the tables):

- L30: `JEE PYQs`
- L31: `Wing Fire`
- L32: `COMEDK Mocks`
- L32: `JEE Advanced Mock`
- L32: `WB Mocks`
- L91: `Write the date as YYYY-MM-DD.`
- L95: `That date does not exist.`
- L97: `Pick a date from 2026 to 2030.`
- L100: `The source must be an https:// link.`
- L152: `Write the card's {what}.`
- L160: `Write the card's {what} day as YYYY-MM-DD.`
- L164: `The card's {what} day does not exist.`
- L166: `Pick days from 2026 to 2030.`
- L174: `Pick one of the nine stories for every card.`
- L176: `Pick where every card's button goes.`
- L179: `A card's last day cannot be before its first day.`
- L183: `button words`
- L210: `That picture is too large; use one under 40 megapixels.`
- L215: `That file is not a picture we can read. Use a WebP, PNG or JPEG.`
- L218: `Use a picture at least {ART_MIN[0]} x {ART_MIN[1]}.`
- L226: `That picture has too much fine detail to fit in 64 KB. Try a simpler one.`
- L233: `Pictures cannot be saved right now.`
- L249: `The picture could not be saved. Please try again.`
- L307: `Send each of the nine stories once:`
- L312: `The name of '{s.id}' cannot be empty.`
- L340: `The picture is not available right now.`
- L380: `Only the three coming-soon stories have a picture.`
- L382: `Send a WebP, PNG or JPEG picture.`
- L383: `That picture is bigger than 3 MB.`
- L407: `This story has no earlier picture.`
- L422: `No picture for this story.`
- L424: `public, max-age=300`
- L424: `public, max-age=31536000, immutable`
- L438: `default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-{nonce}'; connect-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`
- L491: `Unknown story tap.`
- L530: `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"> ⏎ <meta name="robots" content="noindex"><title>Home stories — JEELIVE.AI</title><style> ⏎ :root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#08080a;color:#f8fafc;font:15px/1.5 system-ui,sans-serif} ⏎ main{max-width:720px;margin:auto;padding:28px 20px 64px}.brand{font-size:12px;letter-spacing:2px;color:#ff6974;font-weight:800} ⏎ h1{font-size:28px;line-height:1.2;margin:10px 0 4px}p{color:#b0b0bf;margin:6px 0}.muted{color:#8a8a9a;font-size:13px} ⏎ .card{border:1px solid #2a2a38;background:#111117;border-radius:16px;padding:18px;margin:16px 0} ⏎ label{display:block;font-weight:700;font-size:13px;margin:14px 0 6px}input,select{width:100%;min-height:48px;border-radius:12px;border:1px solid #3a3a4a;background:#0c0c12;color:#f8fafc;font:16px system-ui;padding:0 14px} ⏎ button{min-height:44px;border-radius:999px;border:0;padding:0 18px;font:700 14px system-ui;cursor:pointer}.primary{background:#ff3b4f;color:#fff}.ghost{background:transparent;color:#f8fafc;border:1px solid #3a3a4a} ⏎ button:disabled{opacity:.4;cursor:default}.err{color:#ff8b8b;font-weight:600}.ok{color:#4ade80;font-weight:600} ⏎ .bar{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between}.bar p{margin:0}.actions{display:flex;gap:10px;flex-wrap:wrap} ⏎ .story{display:grid;grid-template-columns:32px 1fr 150px 96px;gap:10px;align-items:center;border-bottom:1px solid #1c1c26;padding:10px 0} ⏎ .story input,.story select{min-height:44px}.n{color:#8a8a9a;font-weight:800;text-align:center}.moves{display:flex;gap:6px}.moves button{min-width:44px;padding:0} ⏎ .hidden-row input{color:#8a8a9a} ⏎ h2{font-size:18px;margin:0 0 4px}.date{display:grid;gap:8px;border-bottom:1px solid #1c1c26;padding:14px 0}.date label{margin:0}.date p{margin:0} ⏎ .two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px}.two input{min-width:0}@media(max-width:380px){.two{grid-template-columns:minmax(0,1fr)}} ⏎ .date img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:12px;background:#1c1c26}input[type=file]{min-height:48px;padding:10px} ⏎ .scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:right;padding:8px 6px;border-bottom:1px solid #1c1c26;white-space:nowrap}th:first-child,td:first-child{text-align:left;white-space:normal}.check{display:flex;gap:10px;align-items:center;font-weight:600}.check input{width:22px;min-height:22px;margin:0} ⏎ @media (max-width:520px){main{padding:20px 14px 48px}.story{grid-template-columns:28px 1fr 96px;}.story select{grid-column:2/3}.moves{grid-column:3/4;grid-row:1/3;flex-direction:column;align-items:flex-end}} ⏎ </style></head><body><main data-testid="stories-page"> ⏎ <div class="brand">JEELIVE.AI · OWNER PANEL</div> ⏎ <h1 data-testid="stories-title">Home stories</h1> ⏎ <p>The row of stories at the top of the app's Home. Change the order with the arrows, the name a student reads, and whether a story opens, says "Jaldi aa raha" or is hidden. Phones see a saved change within a minute; no new app build.</p> ⏎ <section id="login" class="card" data-testid="stories-login" hidden> ⏎ <p>Sign in with the website owner (or admin) email and password. They are checked by jeelive.ai and not stored here.</p> ⏎ <label for="email">Email</label><input id="email" data-testid="stories-email" type="email" autocomplete="username"> ⏎ <label for="password">Password</label><input id="password" data-testid="stories-password" type="password" autocomplete="current-password"> ⏎ <p id="login-error" class="err" data-testid="stories-login-error" role="alert"></p> ⏎ <button id="login-btn" class="primary" data-testid="stories-login-submit">Sign in</button></section> ⏎ <section id="panel" hidden> ⏎ <div class="bar"><p class="muted"><span id="who" data-testid="stories-who"></span><span id="updated" data-testid="stories-updated"></span></p> ⏎ <div class="actions"><button id="logout" class="ghost" data-testid="stories-logout">Sign out</button></div></div> ⏎ <div class="card"><div id="list" data-testid="stories-list"></div> ⏎ <p id="note" role="status" data-testid="stories-note"></p> ⏎ <p class="muted" data-testid="stories-mocks-note">COMEDK Mocks, WB Mocks and JEE Advanced Mock: "Opens" shows their full mocks as soon as the website has a mock for that exam (WB and JEE Advanced have no list on the website yet). Until then phones keep showing the coming-soon story.</p> ⏎ <div class="actions"><button id="save" class="primary" data-testid="stories-save">Save</button><button id="reset" class="ghost" data-testid="stories-reset">Back to the default</button></div></div> ⏎ <div class="card" data-testid="stories-dates"><h2>Exam dates</h2> ⏎ <p class="muted">Shown on the three coming-soon stories, counted by India's date: the days left, then "today", then "over". Write a date only once it is official. With no date a student reads "Tareekh abhi announce nahi hui".</p> ⏎ <div id="dates"></div></div> ⏎ <div class="card" data-testid="stories-art"><h2>Coming-soon pictures</h2> ⏎ <p class="muted">Your own picture for each coming-soon story. Send a WebP, PNG or JPEG (up to 3 MB, at least 400 × 300); it is cut from the middle to 800 × 600 and made small (64 KB at most). Phones show it within a minute. The earlier picture is always kept and can come back.</p> ⏎ <div id="arts"></div></div> ⏎ <div class="card" data-testid="stories-cards"><h2>Your own story cards</h2> ⏎ <p class="muted">A card goes into one story. In the editions you pick, it takes the place of that story's spotlight slide (a story still has at most four slides); several cards in one story take turns. Morning is the 00:00 edition and evening the 12:00 one, India time. Up to 8 cards. A card you remove is no longer shown (every saved version is kept).</p> ⏎ <div id="cards"></div><p id="cards-note" role="status" data-testid="stories-cards-note"></p> ⏎ <div class="actions"><button id="card-add" class="ghost" data-testid="stories-card-add">Add a card</button><button id="cards-save" class="primary" data-testid="stories-cards-save">Save cards</button></div></div> ⏎ <div class="card" data-testid="stories-taps"><h2>Opens and taps · last 14 days</h2> ⏎ <p class="muted">How often each story was opened and its buttons tapped (India's dates). Only the counts are kept: no student or name. A student who turned analytics off is not counted.</p> ⏎ <div id="taps" data-testid="stories-taps-table"></div><div class="actions"><button id="taps-refresh" class="ghost" data-testid="stories-taps-refresh">Refresh</button></div></div> ⏎ </section></main><script nonce="__NONCE__"> ⏎ const $=id=>document.getElementById(id);let items=[],defaults=[],dates={}; ⏎ const EXAMS=[["comedk","COMEDK"],["wb","WBJEE"],["advanced","JEE Advanced"]]; ⏎ const STATES=[["live","Opens"],["soon","Jaldi aa raha"],["hidden","Hidden"]]; ⏎ function el(tag,attrs,...kids){const n=document.createElement(tag);for(const[k,v]of Object.entries(attrs||{})){if(k==="text")n.textContent=v;else n.setAttribute(k,v)}kids.forEach(c=>c!=null&&n.append(c));return n} ⏎ async function call(path,opts={}){const r=await fetch("/api/owner/"+path,{credentials:"same-origin",headers:{"Content-Type":"application/json","X-Owner-Panel":"1"},...opts});const b=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(new Error(typeof b.detail==="string"?b.detail:"Something went wrong. Please try again."),{status:r.status});return b} ⏎ function show(signedIn){$("login").hidden=signedIn;$("panel").hidden=!signedIn} ⏎ function move(i,d){const j=i+d;if(j<0||j>=items.length)return;[items[i],items[j]]=[items[j],items[i]];draw()} ⏎ function draw(){$("list").replaceChildren(...items.map((s,i)=>{const name=el("input",{value:s.name,maxlength:"24","aria-label":"Name of "+s.id,"data-testid":"stories-name-"+s.id});name.addEventListener("input",()=>{s.name=name.value}); ⏎ const sel=el("select",{"aria-label":"State of "+s.id,"data-testid":"stories-state-"+s.id},...STATES.map(([v,t])=>{const o=el("option",{value:v,text:t});if(v===s.state)o.selected=true;return o}));sel.addEventListener("change",()=>{s.state=sel.value;draw()}); ⏎ const up=el("button",{class:"ghost","aria-label":"Move "+s.id+" up","data-testid":"stories-up-"+s.id,text:"↑"}),down=el("button",{class:"ghost","aria-label":"Move "+s.id+" down","data-testid":"stories-down-"+s.id,text:"↓"}); ⏎ up.disabled=i===0;down.disabled=i===items.length-1;up.addEventListener("click",()=>move(i,-1));down.addEventListener("click",()=>move(i,1)); ⏎ return el("div",{class:"story"+(s.state==="hidden"?" hidden-row":""),"data-testid":"stories-row-"+s.id},el("span",{class:"n",text:String(i+1)}),name,sel,el("div",{class:"moves"},up,down))}))} ⏎ function drawDates(){$("dates").replaceChildren(...EXAMS.map(([id,name])=>{const d=dates[id]||{}; ⏎ const day=el("input",{type:"date",value:d.date||"",min:"2026-01-01",max:"2030-12-31","aria-label":name+" exam date","data-testid":"stories-date-"+id}); ⏎ const src=el("input",{type:"url",value:d.source||"",maxlength:"300",placeholder:"Official source (https://…)","aria-label":name+" date source","data-testid":"stories-source-"+id}); ⏎ const note=el("p",{class:"muted",role:"status","data-testid":"stories-date-note-"+id,text:d.date?(d.by?"Saved by "+d.by+(d.at?" · "+new Date(d.at).toLocaleString():""):"Shipped with the app"):"Not announced"}); ⏎ const save=el("button",{class:"primary","data-testid":"stories-date-save-"+id,text:"Save date"}),rm=el("button",{class:"ghost","data-testid":"stories-date-remove-"+id,text:"Remove date"});rm.disabled=!d.date; ⏎ const put=async(body,done)=>{save.disabled=rm.disabled=true;note.className="muted";note.textContent="Saving…";try{const b=await call("stories/dates",{method:"PUT",body:JSON.stringify(body)});dates=b.dates;drawDates();const n=document.querySelector('[data-testid="stories-date-note-'+id+'"]');n.className="ok";n.textContent=done}catch(x){note.className="err";note.textContent=x.message;save.disabled=false;rm.disabled=!d.date}}; ⏎ save.addEventListener("click",()=>{if(!day.value){note.className="err";note.textContent="Pick the date first.";return}put({id,date:day.value,source:src.value.trim()||null},"Saved. Phones show it within a minute.")}); ⏎ rm.addEventListener("click",()=>put({id,date:null,source:null},"Removed. Students read: Tareekh abhi announce nahi hui.")); ⏎ return el("div",{class:"date","data-testid":"stories-daterow-"+id},el("label",{text:name}),day,src,el("div",{class:"actions"},save,rm),note)}))} ⏎ function render(b){items=b.items.map(s=>({...s}));defaults=b.defaults;$("who").textContent="Signed in as "+b.who;$("updated").textContent=b.updated_at?" · Last saved "+new Date(b.updated_at).toLocaleString()+(b.updated_by?" by "+b.updated_by:""):" · Showing the default";draw();if(b.dates){dates=b.dates;drawDates()}if(b.art){art=b.art;drawArt()}if(b.cards&&!cardsShown){cardsShown=true;cards=b.cards.map(c=>({...c}));drawCards()}} ⏎ let art={}; ⏎ const ART=[["comedk","COMEDK Mocks"],["wb","WB Mocks"],["advanced","JEE Advanced Mock"]]; ⏎ function drawArt(){$("arts").replaceChildren(...ART.map(([id,name])=>{const a=art[id]||{}; ⏎ const img=el("img",{alt:"The picture "+name+" shows now","data-testid":"stories-art-img-"+id,src:"/api/app/stories/art/"+id+"?v="+(a.sha||"none"),width:"800",height:"600"}); ⏎ const file=el("input",{type:"file",accept:"image/webp,image/png,image/jpeg","aria-label":"New picture for "+name,"data-testid":"stories-art-file-"+id}); ⏎ const up=el("button",{class:"primary","data-testid":"stories-art-upload-"+id,text:"Upload picture"}); ⏎ const back=el("button",{class:"ghost","data-testid":"stories-art-previous-"+id,text:"Use the earlier picture"});back.disabled=!a.earlier; ⏎ const note=el("p",{role:"status",id:"art-note-"+id,"data-testid":"stories-art-note-"+id,class:"muted",text:a.at?"Picture since "+new Date(a.at).toLocaleString()+(a.by?" by "+a.by:""):""}); ⏎ const send=async(btn,path,opts,busy)=>{btn.disabled=true;note.className="muted";note.textContent=busy;try{const r=await call(path,opts);art=r.art;drawArt();const n=$("art-note-"+id);n.className="ok";n.textContent="Saved. Phones show it within a minute."}catch(x){note.className="err";note.textContent=x.message;btn.disabled=false}}; ⏎ up.addEventListener("click",()=>{const f=file.files[0];if(!f){note.className="err";note.textContent="Pick a picture first.";return}if(!["image/webp","image/png","image/jpeg"].includes(f.type)){note.className="err";note.textContent="Use a WebP, PNG or JPEG picture.";return}if(f.size>3e6){note.className="err";note.textContent="That picture is bigger than 3 MB.";return}send(up,"stories/art/"+id,{method:"PUT",headers:{"X-Owner-Panel":"1","Content-Type":f.type},body:f},"Uploading…")}); ⏎ back.addEventListener("click",()=>send(back,"stories/art/"+id+"/previous",{method:"PUT"},"Bringing back the earlier picture…")); ⏎ return el("div",{class:"date","data-testid":"stories-artrow-"+id},el("label",{text:name}),img,file,el("div",{class:"actions"},up,back),note)}))} ⏎ let cards=[],cardsShown=false; ⏎ const DESTS=[["story","The story's own screen"],["rank","Rank tab"],["pyq","JEE PYQs"],["bitsat","BITSAT mocks"],["bloodline","Bloodline"],["wingfire","Wing Fire"],["chapters","Chapter-wise"],["rapid","Rapid Fire"],["gang","Rapid Fire · Gang"],["tests","My Tests"],["mission","Mission"]]; ⏎ const WHEN=[["all","Every edition"],["morning","Morning only (00:00)"],["evening","Evening only (12:00)"]]; ⏎ function pick(list,value,attrs,set){const s=el("select",attrs,...list.map(([v,t])=>{const o=el("option",{value:v,text:t});if(v===value)o.selected=true;return o}));s.addEventListener("change",()=>set(s.value));return s} ⏎ function drawCards(){$("cards").replaceChildren(...cards.map((c,i)=>{ ⏎ const box=(attrs,key)=>{const n=el("input",attrs);n.value=c[key]||"";n.addEventListener("input",()=>{c[key]=n.value});return n}; ⏎ const on=el("input",{type:"checkbox","data-testid":"stories-card-on-"+i});on.checked=c.on!==false;on.addEventListener("change",()=>{c.on=on.checked}); ⏎ const rm=el("button",{class:"ghost","data-testid":"stories-card-remove-"+i,text:"Remove"});rm.addEventListener("click",()=>{cards.splice(i,1);drawCards()}); ⏎ return el("div",{class:"date","data-testid":"stories-cardrow-"+i},el("label",{text:"Card "+(i+1)}), ⏎ pick(items.map(s=>[s.id,s.name]),c.story,{"aria-label":"Story of card "+(i+1),"data-testid":"stories-card-story-"+i},v=>{c.story=v}), ⏎ box({maxlength:"40",placeholder:"Title","aria-label":"Title of card "+(i+1),"data-testid":"stories-card-title-"+i},"title"), ⏎ box({maxlength:"120",placeholder:"One line (optional)","aria-label":"Line of card "+(i+1),"data-testid":"stories-card-line-"+i},"line"), ⏎ box({maxlength:"22",placeholder:"Button words","aria-label":"Button words of card "+(i+1),"data-testid":"stories-card-label-"+i},"label"), ⏎ pick(DESTS,c.to,{"aria-label":"Where the button of card "+(i+1)+" goes","data-testid":"stories-card-to-"+i},v=>{c.to=v}), ⏎ pick(WHEN,c.when,{"aria-label":"Editions of card "+(i+1),"data-testid":"stories-card-when-"+i},v=>{c.when=v}), ⏎ el("div",{class:"two"},el("div",{},el("span",{class:"muted",text:"First day (optional)"}),box({type:"date",min:"2026-01-01",max:"2030-12-31","aria-label":"First day of card "+(i+1),"data-testid":"stories-card-start-"+i},"start")),el("div",{},el("span",{class:"muted",text:"Last day (optional)"}),box({type:"date",min:"2026-01-01",max:"2030-12-31","aria-label":"Last day of card "+(i+1),"data-testid":"stories-card-end-"+i},"end"))), ⏎ el("label",{class:"check"},on,el("span",{text:"Show this card"})),el("p",{class:"muted","data-testid":"stories-card-taps-"+i,text:c.id?"Its button was tapped "+(cardTaps[c.id]||0)+" times in the last 14 days.":"Not saved yet."}),el("div",{class:"actions"},rm))}));$("card-add").disabled=cards.length>=8} ⏎ $("card-add").addEventListener("click",()=>{if(cards.length>=8)return;cards.push({story:(items[0]||{}).id||"friends",title:"",line:"",label:"",to:"story",when:"all",start:"",end:"",on:true});drawCards()}); ⏎ $("cards-save").addEventListener("click",async()=>{const b=$("cards-save"),n=$("cards-note");b.disabled=true;n.className="muted";n.textContent="Saving…";try{const r=await call("stories/cards",{method:"PUT",body:JSON.stringify({items:cards.map(c=>({id:c.id||null,story:c.story,title:(c.title||"").trim(),line:(c.line||"").trim(),label:(c.label||"").trim(),to:c.to,when:c.when,start:c.start||null,end:c.end||null,on:c.on!==false}))})});cards=r.cards.map(c=>({...c}));drawCards();n.className="ok";n.textContent="Saved. Phones show it within a minute."}catch(x){n.className="err";n.textContent=x.message}finally{b.disabled=false}}); ⏎ async function load(){try{render(await call("stories/data",{method:"GET",headers:{}}));show(true);loadTaps()}catch(x){if(x.status===401)show(false);else{show(true);$("note").className="err";$("note").textContent=x.message}}} ⏎ let cardTaps={}; ⏎ async function loadTaps(){const box=$("taps");try{const r=await call("stories/taps",{method:"GET",headers:{}});cardTaps=r.cards||{};const names=Object.fromEntries(items.map(s=>[s.id,s.name])); ⏎ const head=el("tr",{},...["Story","Opened","First button","Second button","Card button"].map(t=>el("th",{text:t}))); ⏎ const rows=r.stories.map(s=>el("tr",{"data-testid":"stories-taps-row-"+s.id},el("td",{text:names[s.id]||s.id}),...[s.open,s.main,s.second,s.card].map(v=>el("td",{text:String(v)})))); ⏎ box.replaceChildren(el("p",{class:"muted",text:r.from+" to "+r.to}),el("div",{class:"scroll"},el("table",{},el("thead",{},head),el("tbody",{},...rows))));if(cardsShown)drawCards()}catch(x){box.replaceChildren(el("p",{class:"err",text:x.message}))}} ⏎ $("taps-refresh").addEventListener("click",loadTaps); ⏎ $("save").addEventListener("click",async()=>{const b=$("save"),n=$("note");b.disabled=true;n.className="muted";n.textContent="Saving…";try{render(await call("stories/data",{method:"PUT",body:JSON.stringify({items:items.map(s=>({id:s.id,name:s.name.trim(),state:s.state}))})}));n.className="ok";n.textContent="Saved. Phones show it within a minute."}catch(x){n.className="err";n.textContent=x.message}finally{b.disabled=false}}); ⏎ $("reset").addEventListener("click",()=>{items=defaults.map(s=>({...s}));draw();$("note").className="muted";$("note").textContent="The default is shown. Press Save to use it."}); ⏎ $("logout").addEventListener("click",async()=>{await call("logout",{method:"POST",body:"{}"}).catch(()=>{});show(false)}); ⏎ async function login(){const b=$("login-btn");b.disabled=true;$("login-error").textContent="";try{await call("session",{method:"POST",body:JSON.stringify({email:$("email").value,password:$("password").value})});$("password").value="";await load()}catch(x){$("login-error").textContent=x.message}finally{b.disabled=false}} ⏎ $("login-btn").addEventListener("click",login);$("password").addEventListener("keydown",e=>{if(e.key==="Enter")login()});load(); ⏎ </script></body></html>`


# Appendix C — Every route of the three features on JEELIVE's server

Every route of the three features on JEELIVE's server, read from the running app itself: 146 routes. A partner builds its own; the paths and names are JEELIVE's and may be changed freely in the new app. `WS` is a WebSocket.

| Method | Path | Module | What it does (its own note) |
| --- | --- | --- | --- |
|  | `/api/arena` | `arena_web` |  |
| GET | `/api/arena` | `arena_web` |  |
|  | `/api/arena/{path:path}` | `arena_web` |  |
| GET | `/api/arena/{path:path}` | `arena_web` |  |
| GET | `/api/rf/catalog` | `card_bank` |  |
| GET | `/api/rf/cups` | `cups` | Your last 10 cups, newest first. |
| POST | `/api/rf/cups` | `cups` |  |
| GET | `/api/rf/cups/champions` | `cups` | Champions Wall: the last Cup Night's champions (real players only), shown until the next night's doors open. |
| GET | `/api/rf/cups/night` | `cups` | Tonight's Cup Night: the countdown, who has joined (your friends first), and after 8 pm the cups with their champions. |
| POST | `/api/rf/cups/night/join` | `cups` |  |
| POST | `/api/rf/cups/night/leave` | `cups` |  |
| POST | `/api/rf/cups/watch` | `cups` | Follow a cup with its watch code: its bracket and every live match. Up to 100 people per cup. |
| GET | `/api/rf/cups/{cid}` | `cups` |  |
| POST | `/api/rf/cups/{cid}/join` | `cups` |  |
| POST | `/api/rf/cups/{cid}/leave` | `cups` |  |
| POST | `/api/rf/cups/{cid}/start` | `cups` |  |
| GET | `/api/rf/daily` | `daily` | The lobby card and the pop-up: today's state, how many have played, the top three, and yesterday's champions. |
| POST | `/api/rf/daily/answer` | `daily` |  |
| GET | `/api/rf/daily/board` | `daily` |  |
| POST | `/api/rf/daily/finish` | `daily` | Leave early: the cards not answered count as skipped, and the score goes on the board. |
| GET | `/api/rf/daily/misses` | `daily` | The result screen's Misfires tab: the cards of the student's own finished run that were not answered right, |
| POST | `/api/rf/daily/start` | `daily` | One try a day. Opening it again carries on from the card on screen (its clock kept running). |
| GET | `/api/rf/dream` | `dream` |  |
| POST | `/api/rf/dream/cheered` | `dream` | Dreams whose "Dream Unlocked" celebration has played, so no device plays it again. |
| PUT | `/api/rf/dream/dreams` | `dream` | The phone's list after its changes, merged into the account's current list; returns the account's list. |
| POST | `/api/rf/dream/mocks` | `dream` | Released full mocks seen on any device; the same mock again replaces its older copy. Newest 30 are kept. |
| DELETE | `/api/rf/dream/mocks/{mock_id}` | `dream` | Takes one paper out of the account's mocks: the app found it is not a full mock (a long chapter test that an |
| POST | `/api/rf/duels` | `duels` |  |
| GET | `/api/rf/duels` | `duels` |  |
| POST | `/api/rf/duels/join` | `duels` |  |
| GET | `/api/rf/duels/live` | `duels` | Matches being played right now by your friends and gang mates, to watch. |
| GET | `/api/rf/duels/{did}` | `duels` |  |
| POST | `/api/rf/duels/{did}/answer` | `duels` |  |
| POST | `/api/rf/duels/{did}/bot` | `duels` |  |
| POST | `/api/rf/duels/{did}/cancel` | `duels` |  |
| POST | `/api/rf/duels/{did}/forfeit` | `duels` |  |
| GET | `/api/rf/duels/{did}/watch` | `duels` |  |
| WS | `/api/rf/duels/{did}/ws` | `duels` |  |
| GET | `/api/rf/cards` | `gamify` |  |
| GET | `/api/rf/leaderboard` | `gamify` |  |
| GET | `/api/rf/profile` | `gamify` |  |
| POST | `/api/rf/profile/avatar` | `gamify` |  |
| POST | `/api/rf/profile/name` | `gamify` |  |
| POST | `/api/rf/quests/claim` | `gamify` |  |
| POST | `/api/rf/rush/claim` | `gamify` |  |
| GET | `/api/rf/shop` | `gamify` |  |
| POST | `/api/rf/shop/buy` | `gamify` |  |
| POST | `/api/rf/shop/equip` | `gamify` |  |
| GET | `/api/rf/gangs` | `gangs` |  |
| POST | `/api/rf/gangs` | `gangs` |  |
| GET | `/api/rf/gangs/search` | `gangs` | Find a rival gang for a Gang Battle by its name or its gang code. |
| GET | `/api/rf/gangs/{gid}` | `gangs` |  |
| PATCH | `/api/rf/gangs/{gid}` | `gangs` |  |
| DELETE | `/api/rf/gangs/{gid}` | `gangs` |  |
| POST | `/api/rf/gangs/{gid}/join` | `gangs` | Join with the gang's invite link. |
| POST | `/api/rf/gangs/{gid}/leave` | `gangs` |  |
| POST | `/api/rf/gangs/{gid}/members` | `gangs` |  |
| DELETE | `/api/rf/gangs/{gid}/members/{pid}` | `gangs` |  |
| POST | `/api/rf/gangs/{gid}/report` | `gangs` |  |
| GET | `/api/rf/league/friends` | `leagues` |  |
| POST | `/api/rf/league/friends/claim` | `leagues` |  |
| GET | `/api/rf/league/gangwar` | `leagues` | Everyone who played Gang vs Gang, ranked by the points they scored for their gang. Top 100, all time. |
| POST | `/api/rank/bitsat` | `rank_bitsat` |  |
| POST | `/api/rank/comedk` | `rank_comedk` |  |
| POST | `/api/rank/comedk/college` | `rank_comedk` |  |
| POST | `/api/rank/cutoff` | `rank_cutoff` |  |
| GET | `/api/rank/cutoff/options` | `rank_cutoff` |  |
| POST | `/api/rank/pdf/bitsat` | `rank_pdf` |  |
| POST | `/api/rank/pdf/comedk` | `rank_pdf` |  |
| POST | `/api/rank/pdf/cutoff` | `rank_pdf` |  |
| POST | `/api/rank/pdf/jee` | `rank_pdf` |  |
| POST | `/api/rank/pdf/saved` | `rank_pdf` |  |
| POST | `/api/rank/pdf/target/bitsat` | `rank_pdf` |  |
| POST | `/api/rank/pdf/target/comedk` | `rank_pdf` |  |
| POST | `/api/rank/pdf/target/jee` | `rank_pdf` |  |
| POST | `/api/rank/college` | `rank_predictor` |  |
| POST | `/api/rank/estimate` | `rank_predictor` | Rank predictor: marks -> percentile and rank only (no colleges), with all three paper types side by side. |
| GET | `/api/rank/meta` | `rank_predictor` |  |
| POST | `/api/rank/predict` | `rank_predictor` |  |
| POST | `/api/rank/x/{exam}/branch` | `rank_seats` |  |
| POST | `/api/rank/x/{exam}/college` | `rank_seats` |  |
| POST | `/api/rank/x/{exam}/compare` | `rank_seats` |  |
| POST | `/api/rank/x/{exam}/estimate` | `rank_seats` | Rank predictor: marks -> every rank list the student is on (JEE Advanced) / GMR range with each analysis (WBJEE). |
| GET | `/api/rank/x/{exam}/meta` | `rank_seats` |  |
| POST | `/api/rank/x/{exam}/predict` | `rank_seats` |  |
| GET | `/api/rank/colleges` | `rank_tools` |  |
| POST | `/api/rank/compare` | `rank_tools` |  |
| POST | `/api/rank/compare/colleges` | `rank_tools` |  |
| POST | `/api/rank/percentile` | `rank_tools` |  |
| GET | `/api/rank/target/bitsat` | `rank_tools` |  |
| POST | `/api/rank/target/comedk` | `rank_tools` |  |
| POST | `/api/rank/target/jee` | `rank_tools` |  |
| POST | `/api/rf/access` | `rf_access` |  |
| POST | `/api/rf/access/revoke` | `rf_access` |  |
| GET | `/api/rf/bank` | `rf_bank` |  |
| GET | `/api/rf/bank/part` | `rf_bank` |  |
| POST | `/api/rf/guest` | `rf_guest` |  |
| GET | `/api/arena/website-connect` | `rf_website` |  |
| GET | `/api/arena/website-signin` | `rf_website` |  |
| GET | `/api/rf/web/session` | `rf_website` |  |
| POST | `/api/rf/web/signout` | `rf_website` |  |
| GET | `/api/rf/web/status` | `rf_website` |  |
| POST | `/api/rf/website-signout` | `rf_website` |  |
| GET | `/api/rf/c/{cid}` | `rooms` |  |
| POST | `/api/rf/challenges` | `rooms` |  |
| GET | `/api/rf/challenges/{cid}` | `rooms` |  |
| POST | `/api/rf/challenges/{cid}/accept` | `rooms` |  |
| POST | `/api/rf/challenges/{cid}/cancel` | `rooms` |  |
| POST | `/api/rf/challenges/{cid}/decline` | `rooms` |  |
| POST | `/api/rf/challenges/{cid}/leave` | `rooms` |  |
| POST | `/api/rf/challenges/{cid}/start` | `rooms` |  |
| GET | `/api/rf/g/{gid}/{code}` | `rooms` |  |
| GET | `/api/rf/inbox` | `rooms` |  |
| GET | `/api/rf/badla` | `social` | Friends you owe a Badla: your latest 1 v 1s against them were losses (ties skipped). It is gone once you win one |
| POST | `/api/rf/blocks` | `social` |  |
| DELETE | `/api/rf/blocks/{pid}` | `social` |  |
| GET | `/api/rf/feed` | `social` | What your friends did in the arena over the last 7 days: wins, win runs, rare diamonds, level-ups and trophies. |
| GET | `/api/rf/friends` | `social` |  |
| POST | `/api/rf/friends` | `social` | A Friend Code makes both players friends at once: whoever shares their code agrees to it. |
| GET | `/api/rf/friends/code` | `social` | Your own Friend Code, to share with the people you want as friends. |
| GET | `/api/rf/friends/code/{code}` | `social` | Who owns this Friend Code (shown before you add them). |
| DELETE | `/api/rf/friends/{pid}` | `social` |  |
| GET | `/api/rf/name` | `social` | The name the student wrote for themselves ("" = none yet), for the Account screen. |
| POST | `/api/rf/notices/{nid}/dismiss` | `social` |  |
| GET | `/api/rf/players/{pid}` | `social` |  |
| GET | `/api/rf/players/{pid}/h2h` | `social` | Every 1 v 1 match between you and this player, newest first. |
| GET | `/api/rf/history` | `sprints` |  |
| POST | `/api/rf/sessions` | `sprints` |  |
| POST | `/api/rf/sessions/offline` | `sprints` | A Solo Sprint the phone dealt from its own copy of the cards (rf_bank.py) and played without the server: it is |
| GET | `/api/rf/sessions/{sid}` | `sprints` |  |
| POST | `/api/rf/sessions/{sid}/complete` | `sprints` |  |
| GET | `/api/rf/art/{name}` | `squads` | Squad levels 2-4 are downloaded when first needed, so they never add to the app's size. So is the 30-second |
| GET | `/api/rf/squads` | `squads` |  |
| POST | `/api/rf/squads/buy` | `squads` |  |
| POST | `/api/rf/squads/equip` | `squads` |  |
| GET | `/api/app/stories` | `stories` |  |
| GET | `/api/app/stories/art/{sid}` | `stories` | A coming-soon story's picture. Asked for with its version (?v=, from the row's answer) it is kept for a year. |
| POST | `/api/app/stories/tap` | `stories` | One story open or button tap, counted (see TAP_BUTTONS). |
| GET | `/api/owner/stories` | `stories` |  |
| PUT | `/api/owner/stories/art/{sid}` | `stories` | The owner's own picture for a coming-soon story (the body is the file itself). |
| PUT | `/api/owner/stories/art/{sid}/previous` | `stories` | Back to the picture this story had before the current one (it becomes the current one again; nothing is lost). |
| PUT | `/api/owner/stories/cards` | `stories` | The owner's story cards, all at once (a card left out is no longer shown). Every version stays in cards_history. |
| GET | `/api/owner/stories/data` | `stories` |  |
| PUT | `/api/owner/stories/data` | `stories` |  |
| PUT | `/api/owner/stories/dates` | `stories` | Sets (or, with no date, removes) one coming-soon story's exam date. Every change is kept in date_history. |
| GET | `/api/owner/stories/taps` | `stories` | Opens and taps of the last 14 India days, per story and per day, for the owner page. |


# Appendix D — The datasets in full

## D.1 The six datasets

Counted from JEELIVE's live data when this book was built (the feed's first version will carry exactly these).

| dataset | about | items | retired |
| --- | --- | --- | --- |
| rf_cards | Rapid Fire question cards (JEE and NEET): subject, chapter, prompt, options, answer, explanation, diagram | 23743 | 498 |
| rf_chapters | Rapid Fire chapter lists per exam | 2 | 0 |
| rf_daily | All India Rapid daily sets (the cards of each exam and day) | 16 | 0 |
| rf_rules | Rapid Fire tables: store, gem store, avatars, quests, badges, diamond milestones, rush tiers, cups, leagues, duels, rooms, gangs, squads, bot names | 17 | 0 |
| rank_tables | Rank data files: JEE Main marks/percentile/rank, colleges, programs, seats and closing ranks; BITSAT; COMEDK; WBJEE; JEE Advanced | 9 | 0 |
| assets | Every icon, avatar, frame, gem, crown, badge, picture, sound and font of Rank and Rapid Fire | 173 | 0 |

## D.2 `rf_cards`: the question cards

Live cards by exam and subject:

| exam | subject | cards |
| --- | --- | --- |
| JEE | Chemistry | 4,492 |
| JEE | English | 1,416 |
| JEE | Logical Reasoning | 912 |
| JEE | Mathematics | 4,046 |
| JEE | Physics | 5,292 |
| NEET | Biology | 2,880 |
| NEET | Chemistry | 2,095 |
| NEET | Physics | 2,610 |

Every field a card can carry, and on how many cards it is filled:

| field | cards |
| --- | --- |
| `answer` | 24,241 |
| `chapter` | 24,241 |
| `exam` | 24,241 |
| `explain` | 24,241 |
| `formula` | 24,241 |
| `id` | 24,241 |
| `options` | 24,241 |
| `prompt` | 24,241 |
| `retired` | 24,241 |
| `review_status` | 24,241 |
| `subject` | 24,241 |
| `syllabus` | 24,241 |
| `topic` | 24,241 |
| `diagram` | 23,743 |
| `provenance` | 23,743 |
| `source_card_id` | 23,743 |
| `source_file` | 23,743 |

Diagrams drawn by the app from a card's numbers (`diagram`), by kind:

| kind | cards |
| --- | --- |
| `ydse` | 10 |
| `heart` | 6 |
| `nephron` | 6 |
| `flower` | 6 |
| `ellipse` | 3 |
| `charged_ring` | 1 |

## D.3 `rf_daily`: All India Rapid

16 days kept. Fields: `card_ids`, `day`, `exam`, `ts`.
The newest day of each exam is in `examples/rf_daily_sample.json`.

## D.4 `rf_chapters`: the chapter lists

- `chapters`: Chemistry 23; English 19; Logical Reasoning 12; Mathematics 26; Physics 30
- `neet_chapters`: Biology 32

## D.5 `rf_rules`: every Rapid Fire table in full

Each table exactly as JEELIVE's code holds it (`partner_feed.rules()`); the package carries each as JSON, and lists also as CSV.

### `store`

| id | slot | title | body | price | icon | consumable | color | colors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| streak_freeze | powerup | Streak Freeze | Protects your streak for one missed day. | 120 | snowflake | True |  |  |
| frame_gold | frame | Gold Frame | Shining gold ring around your avatar. | 250 | circle-outline |  | gold |  |
| frame_neon | frame | Neon Pulse | Cyan neon ring that pulses in duels. | 400 | circle-double |  | cyan |  |
| frame_fire | frame | Inferno Frame | Blazing orange fire ring. | 650 | fire-circle |  | fire |  |
| frame_diamond | frame | Diamond Crown | The rarest frame in the arena. | 1200 | diamond-stone |  | diamond |  |
| entry_spark | entry | Neon Spark | Free for every student. Burst in with neon sparks. | 0 | star-four-points |  |  |  |
| entry_rocket | entry | Rocket Launch | Blast into the duel on a rocket trail. | 300 | rocket-launch |  |  |  |
| entry_lightning | entry | Thunder Strike | Arrive with a lightning storm. | 500 | lightning-bolt |  |  |  |
| entry_supercar | entry | Supercar Drift | Drift in with speed lines and smoke. | 800 | car-sports |  |  |  |
| entry_crown | entry | Royal Parade | A golden crown descends with sparkles. | 1500 | crown |  |  |  |
| entry_tornado | entry | Cyclone Spin | Spin in on a roaring tornado. | 600 | weather-tornado |  |  |  |
| entry_meteor | entry | Meteor Crash | Smash down like a burning meteor. | 900 | meteor |  |  |  |
| entry_dragon | entry | Dragon Inferno | Ride in on dragon fire and embers. | 1800 | fire |  |  |  |
| entry_phoenix | entry | Phoenix Rise | Rise from flames on golden wings. | 2000 | bird |  |  |  |
| entry_galaxy | entry | Galaxy Warp | Warp in through a swirling galaxy. | 2500 | orbit |  |  |  |
| entry_blackhole | entry | Black Hole | Emerge from a black hole. Legendary. | 3000 | atom-variant |  |  |  |
| theme_inferno | theme | Inferno Arena | Red-orange battle arena. | 350 | fire |  |  | ["#3B0A0A", "#070B18"] |
| theme_ocean | theme | Deep Ocean | Calm teal depths. | 350 | waves |  |  | ["#032B3A", "#070B18"] |
| theme_gold | theme | Royal Gold | Champion’s gold arena. | 900 | trophy |  |  | ["#3A2A05", "#070B18"] |

### `gem_store`

| id | slot | title | body | price | gems | icon |
| --- | --- | --- | --- | --- | --- | --- |
| frame_ruby | frame | Ruby Blaze | A burning ruby ring around your avatar. | 0 | {"red": 6} | diamond-stone |
| frame_sapphire | frame | Sapphire Halo | A royal-blue halo that pulses in matches. | 0 | {"blue": 4} | diamond-stone |
| frame_emerald | frame | Emerald Aura | Deep green glow for long streaks. | 0 | {"emerald": 2} | diamond-stone |
| frame_kohinoor | frame | Kohinoor Crown | The rarest ring in the arena. | 0 | {"emerald": 3, "gold": 1} | crown |
| entry_ruby | entry | Ruby Storm | Arrive inside a storm of red diamonds. | 0 | {"red": 10} | diamond-stone |
| entry_sapphire | entry | Sapphire Comet | Streak in like a blue comet. | 0 | {"blue": 6} | diamond-stone |
| entry_emerald | entry | Emerald Surge | Rise on a wave of green light. | 0 | {"emerald": 3} | diamond-stone |
| entry_kohinoor | entry | Kohinoor Nova | A white-gold nova. Only for 20-streak legends. | 0 | {"kohinoor": 1} | diamond-stone |

### `free_entry`

```json
"entry_spark"
```

### `avatars`

| id | slot | title | rarity | price | gems |
| --- | --- | --- | --- | --- | --- |
| av_topper | avatar | Neon Topper | common | 0 |  |
| av_scholar | avatar | Cyber Scholar | common | 0 |  |
| av_robo | avatar | Robo Buddy | common | 0 |  |
| av_panda | avatar | Kung-Fu Panda | common | 0 |  |
| av_photon | avatar | Photon Girl | rare | 300 |  |
| av_atom | avatar | Atom Knight | rare | 300 |  |
| av_ninja | avatar | Quantum Ninja | rare | 400 |  |
| av_rocket | avatar | Rocket Ranger | rare | 400 |  |
| av_thunder | avatar | Thunder Prince | epic | 700 |  |
| av_crystal | avatar | Crystal Mage | epic | 700 |  |
| av_samurai | avatar | Code Samurai | epic | 800 |  |
| av_ice | avatar | Ice Titan | epic | 800 |  |
| av_phoenix | avatar | Phoenix Warrior | legendary | 1500 |  |
| av_dragon | avatar | Dragon Master | legendary | 1500 |  |
| av_galaxy | avatar | Galaxy Queen | legendary | 2000 |  |
| av_einstein | avatar | Professor Nova | legendary | 2000 |  |
| av_ruby | avatar | Ruby Striker | diamond | 0 | {"red": 8, "blue": 2} |
| av_emperor | avatar | Diamond Emperor | diamond | 0 | {"emerald": 2, "gold": 1} |

### `quests`

| id | title | goal | stat | coins |
| --- | --- | --- | --- | --- |
| q_sprint | Finish 1 Solo Sprint | 1 | sprints | 30 |
| q_correct | Get 25 cards correct | 25 | correct | 40 |
| q_duel | Win 1 duel | 1 | wins | 50 |

### `bot_names`

Aarav S., Aarav K., Aarav M., Aarav R., Aarav P., Aarav A., Aarav V., Aarav D., Aarav G., Aarav N., Vivaan S., Vivaan K., Vivaan M., Vivaan R., Vivaan P., Vivaan A., Vivaan V., Vivaan D., Vivaan G., Vivaan N., Aditya S., Aditya K., Aditya M., Aditya R., Aditya P., Aditya A., Aditya V., Aditya D., Aditya G., Aditya N., Arjun S., Arjun K., Arjun M., Arjun R., Arjun P., Arjun A., Arjun V., Arjun D., Arjun G., Arjun N., Sai S., Sai K., Sai M., Sai R., Sai P., Sai A., Sai V., Sai D., Sai G., Sai N., Reyansh S., Reyansh K., Reyansh M., Reyansh R., Reyansh P., Reyansh A., Reyansh V., Reyansh D., Reyansh G., Reyansh N., Krishna S., Krishna K., Krishna M., Krishna R., Krishna P., Krishna A., Krishna V., Krishna D., Krishna G., Krishna N., Ishaan S., Ishaan K., Ishaan M., Ishaan R., Ishaan P., Ishaan A., Ishaan V., Ishaan D., Ishaan G., Ishaan N., Shaurya S., Shaurya K., Shaurya M., Shaurya R., Shaurya P., Shaurya A., Shaurya V., Shaurya D., Shaurya G., Shaurya N., Atharv S., Atharv K., Atharv M., Atharv R., Atharv P., Atharv A., Atharv V., Atharv D., Atharv G., Atharv N., Kabir S., Kabir K., Kabir M., Kabir R., Kabir P., Kabir A., Kabir V., Kabir D., Kabir G., Kabir N., Rudra S., Rudra K., Rudra M., Rudra R., Rudra P., Rudra A., Rudra V., Rudra D., Rudra G., Rudra N., Ayaan S., Ayaan K., Ayaan M., Ayaan R., Ayaan P., Ayaan A., Ayaan V., Ayaan D., Ayaan G., Ayaan N., Dhruv S., Dhruv K., Dhruv M., Dhruv R., Dhruv P., Dhruv A., Dhruv V., Dhruv D., Dhruv G., Dhruv N., Kian S., Kian K., Kian M., Kian R., Kian P., Kian A., Kian V., Kian D., Kian G., Kian N., Advik S., Advik K., Advik M., Advik R., Advik P., Advik A., Advik V., Advik D., Advik G., Advik N., Arnav S., Arnav K., Arnav M., Arnav R., Arnav P., Arnav A., Arnav V., Arnav D., Arnav G., Arnav N., Vihaan S., Vihaan K., Vihaan M., Vihaan R., Vihaan P., Vihaan A., Vihaan V., Vihaan D., Vihaan G., Vihaan N., Yash S., Yash K., Yash M., Yash R., Yash P., Yash A., Yash V., Yash D., Yash G., Yash N., Rohan S., Rohan K., Rohan M., Rohan R., Rohan P., Rohan A., Rohan V., Rohan D., Rohan G., Rohan N., Ananya S., Ananya K., Ananya M., Ananya R., Ananya P., Ananya A., Ananya V., Ananya D., Ananya G., Ananya N., Diya S., Diya K., Diya M., Diya R., Diya P., Diya A., Diya V., Diya D., Diya G., Diya N., Aadhya S., Aadhya K., Aadhya M., Aadhya R., Aadhya P., Aadhya A., Aadhya V., Aadhya D., Aadhya G., Aadhya N., Saanvi S., Saanvi K., Saanvi M., Saanvi R., Saanvi P., Saanvi A., Saanvi V., Saanvi D., Saanvi G., Saanvi N., Myra S., Myra K., Myra M., Myra R., Myra P., Myra A., Myra V., Myra D., Myra G., Myra N., Ira S., Ira K., Ira M., Ira R., Ira P., Ira A., Ira V., Ira D., Ira G., Ira N., Anika S., Anika K., Anika M., Anika R., Anika P., Anika A., Anika V., Anika D., Anika G., Anika N., Navya S., Navya K., Navya M., Navya R., Navya P., Navya A., Navya V., Navya D., Navya G., Navya N., Pari S., Pari K., Pari M., Pari R., Pari P., Pari A., Pari V., Pari D., Pari G., Pari N., Riya S., Riya K., Riya M., Riya R., Riya P., Riya A., Riya V., Riya D., Riya G., Riya N., Kiara S., Kiara K., Kiara M., Kiara R., Kiara P., Kiara A., Kiara V., Kiara D., Kiara G., Kiara N., Sara S., Sara K., Sara M., Sara R., Sara P., Sara A., Sara V., Sara D., Sara G., Sara N., Aanya S., Aanya K., Aanya M., Aanya R., Aanya P., Aanya A., Aanya V., Aanya D., Aanya G., Aanya N., Meera S., Meera K., Meera M., Meera R., Meera P., Meera A., Meera V., Meera D., Meera G., Meera N., Tara S., Tara K., Tara M., Tara R., Tara P., Tara A., Tara V., Tara D., Tara G., Tara N., Nisha S., Nisha K., Nisha M., Nisha R., Nisha P., Nisha A., Nisha V., Nisha D., Nisha G., Nisha N., Kavya S., Kavya K., Kavya M., Kavya R., Kavya P., Kavya A., Kavya V., Kavya D., Kavya G., Kavya N., Siya S., Siya K., Siya M., Siya R., Siya P., Siya A., Siya V., Siya D., Siya G., Siya N., Avni S., Avni K., Avni M., Avni R., Avni P., Avni A., Avni V., Avni D., Avni G., Avni N., Ishita S., Ishita K., Ishita M., Ishita R., Ishita P., Ishita A., Ishita V., Ishita D., Ishita G., Ishita N., Rahul S., Rahul K., Rahul M., Rahul R., Rahul P., Rahul A., Rahul V., Rahul D., Rahul G., Rahul N., Karan S., Karan K., Karan M., Karan R., Karan P., Karan A., Karan V., Karan D., Karan G., Karan N., Nikhil S., Nikhil K., Nikhil M., Nikhil R., Nikhil P., Nikhil A., Nikhil V., Nikhil D., Nikhil G., Nikhil N., Varun S., Varun K., Varun M., Varun R., Varun P., Varun A., Varun V., Varun D., Varun G., Varun N., Aman S., Aman K., Aman M., Aman R., Aman P., Aman A., Aman V., Aman D., Aman G., Aman N., Harsh S., Harsh K., Harsh M., Harsh R., Harsh P., Harsh A., Harsh V., Harsh D., Harsh G., Harsh N., Dev S., Dev K., Dev M., Dev R., Dev P., Dev A., Dev V., Dev D., Dev G., Dev N., Parth S., Parth K., Parth M., Parth R., Parth P., Parth A., Parth V., Parth D., Parth G., Parth N., Om S., Om K., Om M., Om R., Om P., Om A., Om V., Om D., Om G., Om N., Laksh S., Laksh K., Laksh M., Laksh R., Laksh P., Laksh A., Laksh V., Laksh D., Laksh G., Laksh N., Neha S., Neha K., Neha M., Neha R., Neha P., Neha A., Neha V., Neha D., Neha G., Neha N., Pooja S., Pooja K., Pooja M., Pooja R., Pooja P., Pooja A., Pooja V., Pooja D., Pooja G., Pooja N., Sneha S., Sneha K., Sneha M., Sneha R., Sneha P., Sneha A., Sneha V., Sneha D., Sneha G., Sneha N., Shreya S., Shreya K., Shreya M., Shreya R., Shreya P., Shreya A., Shreya V., Shreya D., Shreya G., Shreya N., Tanvi S., Tanvi K., Tanvi M., Tanvi R., Tanvi P., Tanvi A., Tanvi V., Tanvi D., Tanvi G., Tanvi N., Isha S., Isha K., Isha M., Isha R., Isha P., Isha A., Isha V., Isha D., Isha G., Isha N., Mahi S., Mahi K., Mahi M., Mahi R., Mahi P., Mahi A., Mahi V., Mahi D., Mahi G., Mahi N., Zoya S., Zoya K., Zoya M., Zoya R., Zoya P., Zoya A., Zoya V., Zoya D., Zoya G., Zoya N., Aisha S., Aisha K., Aisha M., Aisha R., Aisha P., Aisha A., Aisha V., Aisha D., Aisha G., Aisha N., Fatima S., Fatima K., Fatima M., Fatima R., Fatima P., Fatima A., Fatima V., Fatima D., Fatima G., Fatima N., Imran S., Imran K., Imran M., Imran R., Imran P., Imran A., Imran V., Imran D., Imran G., Imran N., Zaid S., Zaid K., Zaid M., Zaid R., Zaid P., Zaid A., Zaid V., Zaid D., Zaid G., Zaid N., Arham S., Arham K., Arham M., Arham R., Arham P., Arham A., Arham V., Arham D., Arham G., Arham N., Rehan S., Rehan K., Rehan M., Rehan R., Rehan P., Rehan A., Rehan V., Rehan D., Rehan G., Rehan N., Faiz S., Faiz K., Faiz M., Faiz R., Faiz P., Faiz A., Faiz V., Faiz D., Faiz G., Faiz N., Simran S., Simran K., Simran M., Simran R., Simran P., Simran A., Simran V., Simran D., Simran G., Simran N., Harleen S., Harleen K., Harleen M., Harleen R., Harleen P., Harleen A., Harleen V., Harleen D., Harleen G., Harleen N., Jaspreet S., Jaspreet K., Jaspreet M., Jaspreet R., Jaspreet P., Jaspreet A., Jaspreet V., Jaspreet D., Jaspreet G., Jaspreet N., Gurleen S., Gurleen K., Gurleen M., Gurleen R., Gurleen P., Gurleen A., Gurleen V., Gurleen D., Gurleen G., Gurleen N., Manav S., Manav K., Manav M., Manav R., Manav P., Manav A., Manav V., Manav D., Manav G., Manav N., Tejas S., Tejas K., Tejas M., Tejas R., Tejas P., Tejas A., Tejas V., Tejas D., Tejas G., Tejas N., Pranav S., Pranav K., Pranav M., Pranav R., Pranav P., Pranav A., Pranav V., Pranav D., Pranav G., Pranav N., Shiv S., Shiv K., Shiv M., Shiv R., Shiv P., Shiv A., Shiv V., Shiv D., Shiv G., Shiv N., Aryan S., Aryan K., Aryan M., Aryan R., Aryan P., Aryan A., Aryan V., Aryan D., Aryan G., Aryan N., Ritvik S., Ritvik K., Ritvik M., Ritvik R., Ritvik P., Ritvik A., Ritvik V., Ritvik D., Ritvik G., Ritvik N., Lavanya S., Lavanya K., Lavanya M., Lavanya R., Lavanya P., Lavanya A., Lavanya V., Lavanya D., Lavanya G., Lavanya N., Pallavi S., Pallavi K., Pallavi M., Pallavi R., Pallavi P., Pallavi A., Pallavi V., Pallavi D., Pallavi G., Pallavi N., Trisha S., Trisha K., Trisha M., Trisha R., Trisha P., Trisha A., Trisha V., Trisha D., Trisha G., Trisha N., Ritika S., Ritika K., Ritika M., Ritika R., Ritika P., Ritika A., Ritika V., Ritika D., Ritika G., Ritika N., Bhavya S., Bhavya K., Bhavya M., Bhavya R., Bhavya P., Bhavya A., Bhavya V., Bhavya D., Bhavya G., Bhavya N., Ganesh S., Ganesh K., Ganesh M., Ganesh R., Ganesh P., Ganesh A., Ganesh V., Ganesh D., Ganesh G., Ganesh N., Murali S., Murali K., Murali M., Murali R., Murali P., Murali A., Murali V., Murali D., Murali G., Murali N., Karthik S., Karthik K., Karthik M., Karthik R., Karthik P., Karthik A., Karthik V., Karthik D., Karthik G., Karthik N., Vignesh S., Vignesh K., Vignesh M., Vignesh R., Vignesh P., Vignesh A., Vignesh V., Vignesh D., Vignesh G., Vignesh N., Lakshmi S., Lakshmi K., Lakshmi M., Lakshmi R., Lakshmi P., Lakshmi A., Lakshmi V., Lakshmi D., Lakshmi G., Lakshmi N., Divya S., Divya K., Divya M., Divya R., Divya P., Divya A., Divya V., Divya D., Divya G., Divya N., Keerthi S., Keerthi K., Keerthi M., Keerthi R., Keerthi P., Keerthi A., Keerthi V., Keerthi D., Keerthi G., Keerthi N., Abhinav S., Abhinav K., Abhinav M., Abhinav R., Abhinav P., Abhinav A., Abhinav V., Abhinav D., Abhinav G., Abhinav N., Siddharth S., Siddharth K., Siddharth M., Siddharth R., Siddharth P., Siddharth A., Siddharth V., Siddharth D., Siddharth G., Siddharth N., Anirudh S., Anirudh K., Anirudh M., Anirudh R., Anirudh P., Anirudh A., Anirudh V., Anirudh D., Anirudh G., Anirudh N. (900)

### `badges`

```json
{
 "first_sprint": {
  "title": "First Sprint",
  "body": "Finished your first Rapid Fire session"
 },
 "first_win": {
  "title": "First Blood",
  "body": "Won your first duel"
 },
 "streak_3": {
  "title": "On Fire",
  "body": "3-day Rapid Fire streak"
 },
 "streak_7": {
  "title": "Unstoppable",
  "body": "7-day Rapid Fire streak"
 },
 "streak_30": {
  "title": "Legend",
  "body": "30-day Rapid Fire streak"
 },
 "sharpshooter": {
  "title": "Sharpshooter",
  "body": "90%+ accuracy in a 30-card run"
 },
 "perfect": {
  "title": "Flawless",
  "body": "Every card correct in a session of 10+"
 },
 "duelist_10": {
  "title": "Duelist",
  "body": "Played 10 duels"
 },
 "champion_10": {
  "title": "Champion",
  "body": "Won 10 duels"
 },
 "cup_champion": {
  "title": "Cup Champion",
  "body": "Won a knockout cup"
 }
}
```

### `diamond_milestones`

| correct_in_a_row | diamond |
| --- | --- |
| 3 | red |
| 5 | blue |
| 10 | emerald |
| 15 | gold |
| 20 | kohinoor |

### `rush_tiers`

| diamonds_today | chest | coins | extra |
| --- | --- | --- | --- |
| 1 | Bronze | 25 |  |
| 3 | Silver | 50 |  |
| 6 | Gold | 80 | freeze |
| 10 | Royal | 120 | blue |
| 15 | Phoenix | 200 | gold |

### `cups`

```json
{
 "cards": 15,
 "lobby_seconds": {
  "open": 40,
  "private": 300
 },
 "break_seconds": 10,
 "round_names": {
  "1": "Final",
  "2": "Semi-finals",
  "4": "Quarter-finals",
  "8": "Round of 16"
 },
 "max_spectators": 100,
 "night_seats": 16,
 "night_lead_seconds": 30,
 "night_guard_seconds": 900,
 "night_remind_seconds": 300,
 "night_picks": [
  {
   "subject": "Physics",
   "chapter": null
  },
  {
   "subject": "Chemistry",
   "chapter": null
  },
  {
   "subject": "Mathematics",
   "chapter": null
  }
 ],
 "doors_seconds": 3600,
 "gems_by_size": {
  "4": {
   "winner": {
    "red": 3
   },
   "runner_up": {
    "red": 1
   }
  },
  "8": {
   "winner": {
    "red": 3,
    "blue": 2
   },
   "runner_up": {
    "red": 2
   }
  },
  "16": {
   "winner": {
    "blue": 3,
    "emerald": 1
   },
   "runner_up": {
    "blue": 1,
    "red": 2
   }
  }
 }
}
```

### `leagues`

```json
{
 "friend_prizes": [
  150,
  100,
  50
 ],
 "board_size": 100
}
```

### `duels`

```json
{
 "cards": 30,
 "wait_seconds": 120,
 "max_players": 5,
 "max_watchers": 100
}
```

### `daily`

```json
{
 "subjects": [
  "Physics",
  "Chemistry",
  "Mathematics"
 ],
 "per_subject": 15,
 "grace_seconds": 2.5,
 "start_in_seconds": 3.0,
 "reveal_seconds": {
  "correct": 1.0,
  "incorrect": 2.4,
  "timed_out": 2.4,
  "skipped": 0.3
 }
}
```

### `rooms`

```json
{
 "room_seconds": 180,
 "seats": 5,
 "max_invites": 25
}
```

### `gangs`

```json
{
 "emblems": [
  "lion",
  "eagle",
  "thunder",
  "crown",
  "shield",
  "dragon",
  "wolf",
  "rocket"
 ],
 "batch_members": 200
}
```

### `squads`

| id | level | title | body | wins | gems |
| --- | --- | --- | --- | --- | --- |
| squad_rookie | 1 | Rookie Squad | Crimson, royal blue and white-gold. They dance for your first crown. | 1 |  |
| squad_gold | 2 | Golden Glam | Gold sequins, rhinestones and a sky full of fireworks. | 3 | {"red": 8, "blue": 2} |
| squad_royal | 3 | Royal Sapphire | Crystal-studded purple and silver, capes and tiaras. | 8 | {"blue": 6, "emerald": 2} |
| squad_legend | 4 | Kohinoor Legends | Diamond-studded white and rose-gold with crystal crowns. The whole stage sparkles. | 15 | {"emerald": 3, "gold": 2} |

### `social`

```json
{
 "online_seconds": 60,
 "badla_max": 5,
 "titles": {
  "Physics": "Physics Ace",
  "Chemistry": "Chemistry Ace",
  "Mathematics": "Maths Ace"
 },
 "max_friends": 500,
 "friend_code_alphabet": "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
}
```

## D.6 `rank_tables`: the Rank files

Each file exactly as JEELIVE uses it (`.json.gz` is gzip of JSON). The tables inside each, with their columns and rows:

### `rank_data/bitsat_cutoffs.json` (2,830 bytes)

| table | rows | columns |
| --- | --- | --- |
| `source` |  | (a value) |
| `max` |  | (a value) |
| `years` | 5 | (a list) |
| `programs` | 19 | (a map: key → value) |
| `campus` | 3 | (a map: key → value) |

### `rank_data/comedk_2026.json` (110,633 bytes)

| table | rows | columns |
| --- | --- | --- |
| `year` |  | (a value) |
| `rounds` | 4 | (a list) |
| `marks_rank` | 3 | label, url, points |
| `candidates` |  | (a value) |
| `colleges` | 151 | (a map: key → value) |
| `courses` | 76 | (a map: key → value) |
| `rows` | 1197 | (a list) |
| `seats` | 1064 | (a map: key → value) |
| `sources` | 6 | (a map: key → value) |

- `rank_data/fonts/FreeSans.ttf`: 841,088 bytes (a font for the Rank PDFs)
- `rank_data/fonts/FreeSansBold.ttf`: 270,264 bytes (a font for the Rank PDFs)
### `rank_data/jee_adv_2026.json.gz` (64,000 bytes)

| table | rows | columns |
| --- | --- | --- |
| `exam` |  | (a value) |
| `name` |  | (a value) |
| `year` |  | (a value) |
| `max_marks` |  | (a value) |
| `rounds` | 5 | (a list) |
| `trend_label` |  | (a value) |
| `institutes` | 24 | name, short, city, state, kind |
| `programs` | 320 | inst, name, degree, group |
| `seats` | 3202 | (a list) |
| `lists` | 6 | (a map: key → value) |
| `sources` | 3 | label, url |

### `rank_data/jee_main_2025_close.json.gz` (47,375 bytes)

| table | rows | columns |
| --- | --- | --- |
| `round` |  | (a value) |
| `seats` | 8425 | (a list) |

### `rank_data/jee_main_2026.json.gz` (285,386 bytes)

| table | rows | columns |
| --- | --- | --- |
| `meta` | 5 | (a map: key → value) |
| `marks` | 3 | (a map: key → value) |
| `institutes` | 115 | name, short, city, state, type, body |
| `programs` | 750 | inst, name, degree, group, demand |
| `seats` | 10733 | (a list) |

### `rank_data/jee_main_2026_seat_matrix.json` (7,760 bytes)

| table | rows | columns |
| --- | --- | --- |
| `source` |  | (a value) |
| `year` |  | (a value) |
| `seats` | 694 | (a map: key → value) |

### `rank_data/wbjee_2026.json.gz` (45,927 bytes)

| table | rows | columns |
| --- | --- | --- |
| `exam` |  | (a value) |
| `name` |  | (a value) |
| `year` |  | (a value) |
| `max_marks` |  | (a value) |
| `rounds` | 3 | (a list) |
| `trend_label` |  | (a value) |
| `institutes` | 87 | name, short, city, state, kind |
| `programs` | 535 | inst, name, degree, group |
| `seats` | 1876 | (a list) |
| `last_gmr` |  | (a value) |
| `curves` | 3 | label, url, points |
| `sources` | 5 | label, url |


# Appendix E — Every picture, sound and font

Every picture, sound and font of Rank, Rapid Fire and Stories: 173 files (1 .json, 26 .m4a, 6 .png, 7 .ttf, 2 .txt, 131 .webp). `app/…` is `frontend/assets/…`; `rf_art/…` is `backend/rf_art/…`. The full checksum of each is in the package's `manifest.json`. "Used in" lists the code that names the file (a file named by its folder, such as an avatar picked by number, shows the folder rule in Part 6).

| file | bytes | sha256 (first 16) | used in |
| --- | --- | --- | --- |
| `app/arena/battleground.webp` | 16,742 | e4eb767ae68dbab0 | src/rapid/DailyScenes.tsx, src/rapid/DailyShare.tsx |
| `app/arena/bg_colosseum.webp` | 87,928 | f086680cde743e56 | src/components/Entry.tsx, src/dream/DreamCheer.tsx, src/rapid/CheerSquad.tsx, src/rapid/CrownShare.tsx |
| `app/arena/bg_colosseum_stands.webp` | 68,858 | 9f8a70b3b81b6d22 | src/rapid/CupNight.tsx |
| `app/arena/daily_trophy.webp` | 131,494 | cd5674ab1fee1a8f | src/matched/looks.tsx, src/rapid/AllIndiaCard.tsx, src/rapid/BattleVictory.tsx, src/rapid/DailyScenes.tsx … |
| `app/arena/em_crown.webp` | 18,108 | 40ce0fc482b38f57 | src/rapid/Art.tsx |
| `app/arena/em_dragon.webp` | 15,162 | 9df4e40939f8749a | src/rapid/Art.tsx |
| `app/arena/em_eagle.webp` | 18,230 | 5842a29cd51b8c5b | src/rapid/Art.tsx |
| `app/arena/em_lion.webp` | 15,918 | 62d3ac736887afe3 | src/rapid/Art.tsx |
| `app/arena/em_rocket.webp` | 13,484 | 1ff35b823e7cae68 | src/rapid/Art.tsx, src/rapid/GetTheApp.tsx |
| `app/arena/em_shield.webp` | 17,752 | 5fdacbcc8dfca692 | src/rapid/Art.tsx |
| `app/arena/em_thunder.webp` | 14,374 | 09113dca24cf7a6a | src/rapid/Art.tsx |
| `app/arena/em_wolf.webp` | 16,662 | 2cde7558894327f8 | src/rapid/Art.tsx |
| `app/arena/gem_blue.webp` | 14,742 | 7392c9836fa861e4 | src/rapid/Art.tsx |
| `app/arena/gem_emerald.webp` | 14,440 | 5a87a33768246d20 | src/rapid/Art.tsx |
| `app/arena/gem_gold.webp` | 13,088 | 60e12970a5631965 | src/rapid/Art.tsx |
| `app/arena/gem_kohinoor.webp` | 15,270 | 7d2ddc237a1f5f13 | src/rapid/Art.tsx |
| `app/arena/gem_red.webp` | 14,100 | acb599f915ca65c3 | src/rapid/Art.tsx |
| `app/arena/ic_back.webp` | 8,138 | 2810ff476b2a35b2 | src/rapid/Art.tsx |
| `app/arena/ic_bolt.webp` | 16,882 | c3f19d73a38a8184 | src/rapid/Art.tsx |
| `app/arena/ic_chest.webp` | 14,828 | 0a35894dbe8f3dda | src/rapid/Art.tsx |
| `app/arena/ic_coin.webp` | 13,588 | dc0a0eb5396cd5d0 | src/rapid/Art.tsx |
| `app/arena/ic_flame.webp` | 16,128 | 8fef85da1e8840b1 | src/rapid/Art.tsx |
| `app/arena/ic_friends.webp` | 17,328 | 51cd506bf84604d1 | src/rapid/Art.tsx |
| `app/arena/ic_gang.webp` | 15,986 | 584b74d168720336 | src/rapid/Art.tsx |
| `app/arena/ic_history.webp` | 13,774 | 136c081b458896ab | src/rapid/Art.tsx |
| `app/arena/ic_home.webp` | 15,454 | f9124f8db459c29e | src/rapid/Art.tsx |
| `app/arena/ic_rival.webp` | 10,022 | df427172f79b9d70 | src/rapid/Art.tsx |
| `app/arena/ic_store.webp` | 15,142 | 2907d005975494f6 | src/rapid/Art.tsx |
| `app/arena/ic_swords.webp` | 18,934 | d45e148e2250d79e | src/rapid/Art.tsx |
| `app/arena/ic_target.webp` | 18,160 | 49e726aff1f510d7 | src/rapid/Art.tsx |
| `app/arena/ic_trophy.webp` | 17,276 | 94bf96c77b5400cf | src/rapid/Art.tsx |
| `app/arena/pgem_blue.webp` | 11,268 | fa70c0ac6acc8eac | src/rapid/Art.tsx |
| `app/arena/pgem_emerald.webp` | 11,454 | c362e8f6b7ca56fb | src/rapid/Art.tsx |
| `app/arena/pgem_gold.webp` | 10,998 | 57f6d07b74451f2e | src/rapid/Art.tsx |
| `app/arena/pgem_kohinoor.webp` | 8,650 | 7aae3b339774c7f7 | src/rapid/Art.tsx |
| `app/arena/pgem_red.webp` | 12,074 | a0c3db1788b63167 | src/rapid/Art.tsx |
| `app/arena/phoenix_wing.webp` | 35,730 | 0aa21597bf8c1927 | src/rapid/Art.tsx |
| `app/arena/pwing_blue.webp` | 32,384 | a22217af22d141e5 | src/rapid/Art.tsx |
| `app/arena/pwing_emerald.webp` | 31,406 | 783e8ceb4641f182 | src/rapid/Art.tsx |
| `app/arena/pwing_gold.webp` | 31,386 | c863b56b235fdbab | src/rapid/Art.tsx |
| `app/arena/pwing_kohinoor.webp` | 26,678 | 98eb77a9f3d10bde | src/rapid/Art.tsx |
| `app/arena/sil_archer.webp` | 14,886 | 451bbb502fa6e29a | src/rapid/DailyScenes.tsx |
| `app/arena/sil_lion.webp` | 10,206 | 0aa8b70494323291 | src/rapid/DailyScenes.tsx |
| `app/arena/sil_rider1.webp` | 24,194 | 2b75f7888cbdbbc1 | src/rapid/BattleVictory.tsx, src/rapid/DailyScenes.tsx |
| `app/arena/sil_rider2.webp` | 11,212 | 8238785c4e746390 | src/rapid/BattleVictory.tsx, src/rapid/DailyScenes.tsx |
| `app/arena/sil_rider3.webp` | 15,996 | a991c271f59925eb | src/rapid/BattleVictory.tsx, src/rapid/DailyScenes.tsx |
| `app/arena/sil_ship.webp` | 7,162 | f96fe2de1991cb03 | src/rapid/DailyScenes.tsx |
| `app/arena/th_fire_bg.webp` | 27,450 | e5113b0142e32bed | src/rapid/DailyScenes.tsx, src/rapid/DailyShare.tsx |
| `app/arena/th_horse.webp` | 28,278 | ddf99fdcc0d15c0c | (by folder: see Part 6) |
| `app/arena/th_horse2.webp` | 37,814 | 943e030b499e1b95 | (by folder: see Part 6) |
| `app/arena/th_horse3.webp` | 34,752 | b08e156db83ff8a2 | (by folder: see Part 6) |
| `app/arena/th_lion.webp` | 35,390 | 588d4db310aa496b | (by folder: see Part 6) |
| `app/arena/th_lion_bg.webp` | 58,178 | 422f24f04e9c4d66 | (by folder: see Part 6) |
| `app/arena/th_race_bg.webp` | 72,678 | d4f88f219f94013a | (by folder: see Part 6) |
| `app/arena/th_range_bg.webp` | 55,352 | c7a0066f58ffdc87 | (by folder: see Part 6) |
| `app/arena/th_space_bg.webp` | 86,868 | f1289298fab89fd9 | (by folder: see Part 6) |
| `app/arena/th_spaceship.webp` | 55,984 | 13b4e2fdf7c0f880 | (by folder: see Part 6) |
| `app/arena/th_stadium.webp` | 102,958 | e509c8da6ea077a1 | (by folder: see Part 6) |
| `app/arena/th_target.webp` | 83,776 | 617a4a7726ea8553 | (by folder: see Part 6) |
| `app/avatars/av_atom.webp` | 15,192 | 7a1edeba0d38396e | shop.py, src/avatars.ts |
| `app/avatars/av_crystal.webp` | 18,432 | ed4f4a4e3dafa6ed | shop.py, src/avatars.ts |
| `app/avatars/av_dragon.webp` | 20,984 | 34880ba535ab1980 | shop.py, src/avatars.ts |
| `app/avatars/av_einstein.webp` | 24,174 | e732e44a2111fde7 | shop.py, src/avatars.ts |
| `app/avatars/av_emperor.webp` | 17,638 | f92b8cd2efa9d492 | shop.py, src/avatars.ts |
| `app/avatars/av_galaxy.webp` | 18,524 | 1ce7a6ef95c32e94 | shop.py, src/avatars.ts |
| `app/avatars/av_ice.webp` | 23,038 | 2d18240ca4f26317 | shop.py, src/avatars.ts |
| `app/avatars/av_ninja.webp` | 18,496 | f8b4315265e35e01 | shop.py, src/avatars.ts |
| `app/avatars/av_panda.webp` | 18,850 | 066d880e44b9765d | shop.py, src/avatars.ts |
| `app/avatars/av_phoenix.webp` | 27,454 | 34fd9d609c9fc3d2 | shop.py, src/avatars.ts |
| `app/avatars/av_photon.webp` | 14,716 | 4a3d4e5a7b55fca7 | shop.py, src/avatars.ts |
| `app/avatars/av_robo.webp` | 17,790 | 081da7662bcc38d2 | shop.py, src/avatars.ts |
| `app/avatars/av_rocket.webp` | 13,172 | 89e1de6246675ecd | shop.py, src/avatars.ts |
| `app/avatars/av_ruby.webp` | 23,112 | a3260cc130ff144b | shop.py, src/avatars.ts |
| `app/avatars/av_samurai.webp` | 20,346 | ad60822c3c207884 | shop.py, src/avatars.ts |
| `app/avatars/av_scholar.webp` | 15,038 | 1b67f904457a1397 | shop.py, src/avatars.ts |
| `app/avatars/av_thunder.webp` | 23,264 | d8aabd444f40fc61 | shop.py, src/avatars.ts |
| `app/avatars/av_topper.webp` | 15,576 | abafa6169625e6a7 | shop.py, src/avatars.ts |
| `app/images/jeelive-adaptive.png` | 47,597 | 8ca04d82ebe8ad52 | (by folder: see Part 6) |
| `app/images/jeelive-favicon.png` | 2,392 | 4c7508f1233289f3 | (by folder: see Part 6) |
| `app/images/jeelive-icon.png` | 43,122 | 9f1391a6893029cd | (by folder: see Part 6) |
| `app/images/jeelive-monochrome.png` | 35,530 | 7b73b819f63c784b | (by folder: see Part 6) |
| `app/images/jeelive-notification.png` | 21,772 | f09e9dac7b337cdd | (by folder: see Part 6) |
| `app/images/jeelive-splash.png` | 67,737 | 06387dcca812e408 | (by folder: see Part 6) |
| `app/images/pcm-tile.webp` | 37,170 | 52074c1c91d966fd | src/rapid/LobbyTab.tsx |
| `app/images/rapid-gem-flicker.webp` | 15,126 | fafd59f94e0fc764 | src/components/RapidGem.tsx |
| `app/images/rapid-gem.webp` | 15,298 | 8462518f2a0e3363 | src/components/RapidGem.tsx |
| `app/sfx/coin.m4a` | 5,859 | 1745a3233cb8193d | app/rapid/cup/index.tsx, app/rapid/squads.tsx, src/components/game.tsx, src/dream/DreamCheer.tsx … |
| `app/sfx/combo.m4a` | 8,469 | d439c6c03daddc34 | src/dream/DreamCheer.tsx, src/rapid/CheerSquad.tsx, src/rapid/StreakGem.tsx, src/sfx.ts |
| `app/sfx/correct.m4a` | 5,614 | 543d2d66100c3efe | app/offline/result.tsx, app/rapid/daily.tsx, app/rapid/duel.tsx, app/rapid/session.tsx … |
| `app/sfx/entry_blackhole.m4a` | 19,182 | a19fa9a6e5eb62c7 | shop.py, src/components/Entry.tsx, src/sfx.ts |
| `app/sfx/entry_crown.m4a` | 14,410 | 6f2bc8f43e41ca63 | shop.py, src/components/Entry.tsx, src/sfx.ts |
| `app/sfx/entry_dragon.m4a` | 16,313 | 53157aa2c567941c | shop.py, src/components/Entry.tsx, src/sfx.ts |
| `app/sfx/entry_galaxy.m4a` | 16,535 | 426d26735ade3ff3 | shop.py, src/components/Entry.tsx, src/sfx.ts |
| `app/sfx/entry_lightning.m4a` | 19,331 | 77484223eaa01c11 | shop.py, src/components/Entry.tsx, src/sfx.ts |
| `app/sfx/entry_meteor.m4a` | 18,230 | 04bd631713679a68 | shop.py, src/components/Entry.tsx, src/sfx.ts |
| `app/sfx/entry_phoenix.m4a` | 16,496 | d3c8c29b8abecb8a | shop.py, src/components/Entry.tsx, src/sfx.ts |
| `app/sfx/entry_rocket.m4a` | 14,542 | 373a1d4f02d82945 | shop.py, src/components/Entry.tsx, src/sfx.ts |
| `app/sfx/entry_supercar.m4a` | 12,357 | 1daa1fe0b99d72ea | shop.py, src/components/Entry.tsx, src/sfx.ts |
| `app/sfx/entry_tornado.m4a` | 18,308 | 11d56b7def74e402 | shop.py, src/components/Entry.tsx, src/sfx.ts |
| `app/sfx/go.m4a` | 6,577 | 3009e993074377f7 | app/rapid/duel.tsx, cups.py, rooms.py, src/components/Entry.tsx … |
| `app/sfx/levelup.m4a` | 17,031 | 1f694ae0b7143e7f | src/components/game.tsx, src/dream/DreamCheer.tsx, src/rapid/CheerSquad.tsx, src/rapid/CrownCelebration.tsx … |
| `app/sfx/lose.m4a` | 9,256 | 8297da22266e2e0f | app/rapid/duel.tsx, src/sfx.ts |
| `app/sfx/scene_arrow.m4a` | 19,764 | 5de4eb7a6882f37a | src/rapid/DailyScenes.tsx, src/sfx.ts |
| `app/sfx/scene_cup.m4a` | 38,696 | 67dbe4cb4964d34e | src/rapid/BattleVictory.tsx, src/rapid/DailyScenes.tsx, src/sfx.ts |
| `app/sfx/scene_lion.m4a` | 32,931 | 341b7b9f4d78ab9b | src/rapid/DailyScenes.tsx, src/sfx.ts |
| `app/sfx/scene_race.m4a` | 36,277 | bea53068e2b11f84 | src/rapid/BattleVictory.tsx, src/rapid/DailyScenes.tsx, src/sfx.ts |
| `app/sfx/scene_space.m4a` | 34,095 | c9d4625edbefd6b4 | src/rapid/DailyScenes.tsx, src/sfx.ts |
| `app/sfx/tick.m4a` | 1,696 | 9ad2ca1e0cad6414 | src/dream/DreamCheer.tsx, src/rapid/CardClock.tsx, src/sfx.ts |
| `app/sfx/vs.m4a` | 9,908 | 0ff2faba6c95a99d | duels.py, rooms.py, src/components/Entry.tsx, src/sfx.ts |
| `app/sfx/win.m4a` | 16,391 | 0a976784a93df0c2 | account_deletion.py, app/rapid/duel.tsx, duels.py, gamify.py … |
| `app/sfx/wrong.m4a` | 5,052 | 812162f4438d9ae6 | app/rapid/daily.tsx, app/rapid/duel.tsx, app/rapid/session.tsx, choice.py … |
| `app/squad/squad1_a1.webp` | 29,074 | 67f4133ae421c788 | src/rapid/squadArt.ts |
| `app/squad/squad1_a2.webp` | 30,012 | 539e33ec0fd4cece | src/rapid/squadArt.ts |
| `app/squad/squad1_a3.webp` | 27,474 | 018f7439ae8d59a9 | src/rapid/squadArt.ts |
| `app/squad/squad1_a4.webp` | 29,550 | c5c58121cb06228e | src/rapid/squadArt.ts |
| `app/squad/squad1_b1.webp` | 29,166 | bdac783fcab6d7f0 | src/rapid/squadArt.ts |
| `app/squad/squad1_b2.webp` | 30,718 | dda23f9cca6f405a | src/rapid/squadArt.ts |
| `app/squad/squad1_b3.webp` | 25,196 | e376b7e48f3d332a | src/rapid/squadArt.ts |
| `app/squad/squad1_b4.webp` | 29,480 | 5acd061e1ea12155 | src/rapid/squadArt.ts |
| `app/squad/squad1_c1.webp` | 39,952 | 0a11edbbf06f3795 | src/rapid/squadArt.ts |
| `app/squad/squad1_c2.webp` | 34,482 | 51ae2452069945d4 | src/rapid/squadArt.ts |
| `app/squad/squad1_c3.webp` | 23,678 | 0934caf43eb6ac13 | src/rapid/squadArt.ts |
| `app/squad/squad1_c4.webp` | 32,838 | f74e565a7188f8ef | src/rapid/squadArt.ts |
| `app/stories/adv.webp` | 31,442 | 6fdf6dbd4d156580 | app/(tabs)/rank.tsx, rank_seats.py, src/dream/store.ts, src/rank/XLists.tsx … |
| `app/stories/comedk.webp` | 47,936 | ce70d4a42a2cfef7 | app/(tabs)/index.tsx, app/(tabs)/rank.tsx, branding.py, dream.py … |
| `app/stories/wb.webp` | 35,346 | 8f84f000048c750a | app/(tabs)/rank.tsx, rank_seats.py, src/rank/xApi.ts, src/stories/config.ts … |
| `app/website-2026-10-26/design-tokens.json` | 152,362 | 382dfcd0eed1f678 | src/websiteDesign.ts |
| `app/website-2026-10-26/figtree-LICENSE.txt` | 4,498 | ee23e6c840001266 | (by folder: see Part 6) |
| `app/website-2026-10-26/figtree-latin-400-normal.ttf` | 24,160 | 8c17464a90eba414 | app/_layout.tsx |
| `app/website-2026-10-26/figtree-latin-500-normal.ttf` | 24,184 | 311df75edf4dbb50 | app/_layout.tsx |
| `app/website-2026-10-26/figtree-latin-600-normal.ttf` | 24,424 | eceb488f854ba926 | app/_layout.tsx |
| `app/website-2026-10-26/figtree-latin-700-normal.ttf` | 24,340 | 38317c52d682bd3c | app/_layout.tsx |
| `app/website-2026-10-26/figtree-latin-800-normal.ttf` | 24,416 | ece5e22a58ed8a36 | app/_layout.tsx |
| `app/website-2026-10-26/icons-LICENSE.txt` | 880 | 1e7290b35280a048 | (by folder: see Part 6) |
| `app/website-2026-10-26/roboto-mono-latin-400-normal.ttf` | 23,160 | 91f06d16aec18bc0 | app/_layout.tsx |
| `app/website-2026-10-26/roboto-mono-latin-700-normal.ttf` | 23,164 | ffcf30014d618e1b | app/_layout.tsx |
| `rf_art/sound/dream_cheer.m4a` | 325,642 | 19fd44379bd212db | squads.py, src/dream/DreamCheer.tsx, src/dream/routine.ts |
| `rf_art/squad/squad2_a1.webp` | 33,740 | 4fcd637b9ff06f51 | (by folder: see Part 6) |
| `rf_art/squad/squad2_a2.webp` | 35,088 | e2e7d3956d7d94df | (by folder: see Part 6) |
| `rf_art/squad/squad2_a3.webp` | 31,696 | be6853786e52ee04 | (by folder: see Part 6) |
| `rf_art/squad/squad2_a4.webp` | 35,040 | 712a594c833a0992 | (by folder: see Part 6) |
| `rf_art/squad/squad2_b1.webp` | 31,980 | 87a5826bc110ffac | (by folder: see Part 6) |
| `rf_art/squad/squad2_b2.webp` | 33,598 | 920e20e233077297 | (by folder: see Part 6) |
| `rf_art/squad/squad2_b3.webp` | 27,092 | 317f72cd94cada44 | (by folder: see Part 6) |
| `rf_art/squad/squad2_b4.webp` | 32,142 | 722d33d73e0dba1b | (by folder: see Part 6) |
| `rf_art/squad/squad2_c1.webp` | 47,274 | 5ef877cbb4c46aae | (by folder: see Part 6) |
| `rf_art/squad/squad2_c2.webp` | 40,092 | 80340c01f5483bf0 | (by folder: see Part 6) |
| `rf_art/squad/squad2_c3.webp` | 28,380 | 0243ba8159c09256 | (by folder: see Part 6) |
| `rf_art/squad/squad2_c4.webp` | 37,930 | 0ea3781f358bb12d | (by folder: see Part 6) |
| `rf_art/squad/squad3_a1.webp` | 35,166 | cbf7049be8a8958d | (by folder: see Part 6) |
| `rf_art/squad/squad3_a2.webp` | 37,068 | 8cb5df6842ded627 | (by folder: see Part 6) |
| `rf_art/squad/squad3_a3.webp` | 33,218 | 0b366640ad6debbd | (by folder: see Part 6) |
| `rf_art/squad/squad3_a4.webp` | 35,414 | 60fde7f3bc5ae154 | (by folder: see Part 6) |
| `rf_art/squad/squad3_b1.webp` | 37,330 | 6fc7b65e85066026 | (by folder: see Part 6) |
| `rf_art/squad/squad3_b2.webp` | 39,512 | f9e3d7e3f93a0cf5 | (by folder: see Part 6) |
| `rf_art/squad/squad3_b3.webp` | 31,646 | 7833f9f01d20bc84 | (by folder: see Part 6) |
| `rf_art/squad/squad3_b4.webp` | 35,344 | cca2ae8bf7a976f1 | (by folder: see Part 6) |
| `rf_art/squad/squad3_c1.webp` | 50,804 | a8f64a9b586c0856 | (by folder: see Part 6) |
| `rf_art/squad/squad3_c2.webp` | 41,494 | 9bf721f9e06e8fa1 | (by folder: see Part 6) |
| `rf_art/squad/squad3_c3.webp` | 30,938 | 854e99ca4f4d0e68 | (by folder: see Part 6) |
| `rf_art/squad/squad3_c4.webp` | 39,656 | c8765872b3c35d06 | (by folder: see Part 6) |
| `rf_art/squad/squad4_a1.webp` | 32,560 | 132c1d69cde2e038 | (by folder: see Part 6) |
| `rf_art/squad/squad4_a2.webp` | 33,722 | 9c0ac121ecd876f1 | (by folder: see Part 6) |
| `rf_art/squad/squad4_a3.webp` | 30,544 | 72c29838164c608b | (by folder: see Part 6) |
| `rf_art/squad/squad4_a4.webp` | 33,504 | f6804b6ccbb5bb47 | (by folder: see Part 6) |
| `rf_art/squad/squad4_b1.webp` | 32,178 | e1ef95c0cd0b33b1 | (by folder: see Part 6) |
| `rf_art/squad/squad4_b2.webp` | 33,304 | 2cf984d8bb224798 | (by folder: see Part 6) |
| `rf_art/squad/squad4_b3.webp` | 27,504 | 78d5aad4112a571a | (by folder: see Part 6) |
| `rf_art/squad/squad4_b4.webp` | 32,376 | cf3924a4a6ff5a79 | (by folder: see Part 6) |
| `rf_art/squad/squad4_c1.webp` | 43,750 | da5bcc3c8962d400 | (by folder: see Part 6) |
| `rf_art/squad/squad4_c2.webp` | 37,808 | 5155cff15f818476 | (by folder: see Part 6) |
| `rf_art/squad/squad4_c3.webp` | 26,598 | 3b69f6b2d54b50a2 | (by folder: see Part 6) |
| `rf_art/squad/squad4_c4.webp` | 35,966 | aa0725b4a8b3822c | (by folder: see Part 6) |
