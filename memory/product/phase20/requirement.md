# Phase 20: Store, Diamond Vault, Diamond Rush, daily quests, avatars, frames, entry effects, player profiles

Version: phase-20. Builds on Phases 13–19. Product rules: `../overview.md` (F-19).

Source of truth: JEELIVE reference `backend/shop.py`, `gamify.py` (`/shop`, `/shop/buy`, `/shop/equip`, `/profile/avatar`, `/profile/name`, `vault_of`, `vault_total`, Diamond Rush, `/rush/claim`, `/quests/claim`), `social.py` (`/players/{pid}`, names), `frontend/src/rapid/StoreTab.tsx`, `StoreParts.tsx`, `src/components/Entry.tsx` (frames, entry effects), `src/avatars.ts`, `app/rapid/vault.tsx`, `app/rapid/player/[pid].tsx`. Copy rules and copy text; visuals in Wit Cards glass + `src/kit/` (cover-flow carousel for avatars/frames). **No real money anywhere.**

Placement: the arena's Store tab opens the Store. Diamond Vault opens from the Store's diamonds panel and from profiles. Daily quests and Diamond Rush show on the arena home (they move into the Trophy Room in Phase 21). Any name or avatar in the app opens that player's profile.

## Functional requirements

### Store
- REQ-450 [state] While the Store is open, the system shall show the coin wallet ("Your coins · N streak freezes", "Earn"), "YOUR DIAMONDS" with "Diamond specials wait in Avatars, Entry Effects and Frames.", the Cheer Squads banner, sub-tabs Avatars, Entry Effects, Frames, Arenas, Power-ups, and a 2-column grid.
- REQ-451 [always] The system shall sell JEELIVE's catalog at JEELIVE's prices: Streak Freeze 120; frames Gold 250, Neon Pulse 400, Inferno 650, Diamond Crown 1200; entry effects Spark free, Rocket 300, Lightning 500, Tornado 600, Supercar 800, Meteor 900, Crown 1500, Dragon 1800, Phoenix 2000, Galaxy 2500, Black Hole 3000; arenas Inferno 350, Ocean 350, Gold 900; diamond-only frames Ruby Blaze 6 red, Sapphire Halo 4 blue, Emerald Aura 2 emerald, Kohinoor Crown 3 emerald + 1 gold; diamond-only entries Ruby Storm 10 red, Sapphire Comet 6 blue, Emerald Surge 3 emerald, Kohinoor Nova 1 kohinoor.
- REQ-452 [always] The system shall offer 18 avatars: 4 free common, 4 rare (300/300/400/400), 4 epic (700/700/800/800), 4 legendary (1500/1500/2000/2000), 2 diamond (8 red + 2 blue; 2 emerald + 1 gold), with rarity chips COMMON, RARE, EPIC, LEGENDARY, DIAMOND.
- REQ-453 [always] The system shall use only our own original avatar characters and names, never existing film or cartoon characters (interpreted: e.g. no "Kung-Fu Panda").
- REQ-454 [event] When the student taps an item, the system shall show "Make it yours?" with "Uses coins earned in the game. No real money is charged." (or the diamond line), "Buy · N coins" / "Buy with diamonds" and "Keep browsing".
- REQ-455 [event] When the student buys, the system shall deduct exactly once and add ownership (freeze: +1 freeze, stackable).
- REQ-456 [unwanted] If coins or diamonds are short, then the system shall show "Not enough coins — you need {price}. Earn more in sprints and duels." / "Not enough diamonds. You need {n Colour, …}. Win them with Phoenix streaks." and, on cards, "NEED n more".
- REQ-457 [unwanted] If already owned, then the system shall show "You already own this." (free: "You already own this. It is free for everyone.").
- REQ-458 [event] When the student equips a frame, entry effect, arena theme or avatar, the system shall apply it everywhere it appears (profile, matches, entry show, boards, watch) and show "Equipped ✓" / "Selected ✓".
- REQ-459 [unwanted] If equipping an unowned item, then the system shall show "Buy this item first." / "Buy this avatar first.".
- REQ-460 [event] When the student taps "Earn", the system shall show "How do I earn coins?" with JEELIVE's five lines ending "Coins are only earned by playing. No real money." and "Got it".

### Diamond Vault, Diamond Rush, daily quests
- REQ-465 [event] When the student opens Diamond Vault, the system shall show "Diamond Vault" / "Won with Phoenix streaks", the total collected "DIAMONDS", "Longest Phoenix streak: N", one row per colour "{Label} Diamond / N correct in a row" with held counts, and JEELIVE's note.
- REQ-466 [state] While on the arena, the system shall show today's Diamond Rush track with chests at 1 / 3 / 6 / 10 / 15 diamonds won today: Bronze 25 coins, Silver 50, Gold 80 + 1 freeze, Royal 120 + 1 blue, Phoenix 200 + 1 gold, resetting at midnight IST.
- REQ-467 [event] When the student claims a reached chest, the system shall pay it once per day.
- REQ-468 [state] While on the arena, the system shall show 3 daily quests (finish 1 Solo Sprint 30, get 25 cards correct 40, win 1 duel 50), claimable once each per IST day.

### Player profiles and names
- REQ-470 [event] When the student taps a player's name or avatar, the system shall open their profile: avatar with frame, name with crown, "{title} · Level N", tiles MATCHES, WINS, WIN %, BEST WIN RUN, ACCURACY, head-to-head, Diamond Vault total and longest Phoenix streak, "Watch entry · {label}", "Trophies (n)" (empty "No trophies yet."), "Last matches" (empty "No matches yet.").
- REQ-471 [event] When the student opens their own profile, the system shall title it "Your profile" with "Avatar & frame", "Entry effect", "Send my Friend Code".
- REQ-472 [state] While viewing a non-friend, the system shall show "Enter code" and "Friends are made with a Friend Code. Ask {name} for theirs, enter it, and you can challenge each other.", with Challenge disabled; a friend shows "Friends ✓", "Challenge", "Add to gang", "Remove or block".
- REQ-473 [unwanted] If the viewer is blocked, then the system shall show "Player not found.".
- REQ-474 [event] When the student changes their name in Me, the system shall trim, collapse spaces, cap at 24 characters and reject empty ("Name required.") and abusive names with the Phase 16 filter ("Please pick a different name.") (interpreted: filter added).

## Quality requirements
```
Q-120 Tag: Wallet.Correctness (money-like)
      Scale: double charges, negative balances, items granted without payment, chests/quests paid twice
      Meter: 40 scripted buys/claims incl. 5-way parallel buys and claims, every price checked vs catalog
      Must: 0   Plan: 0
Q-121 Tag: Equip.Consistency
      Scale: places still showing the old avatar/frame/entry 5 s after equipping (profile, match, entry show, boards, watch, friends)
      Meter: 2 browsers
      Must: 0   Plan: 0
Q-122 Tag: Privacy
      Scale: profiles leaking phone numbers, PIN data or friend codes of others, or visible to blocked players
      Meter: API probes
      Must: 0   Plan: 0
Q-123 Tag: Lightness
      Scale: KB added to the app install by store art; Store first-open time
      Meter: bundle report; 10 opens
      Must: ≤ 1500 KB and ≤ 1200 ms   Plan: ≤ 600 KB and ≤ 500 ms (art lazy-loaded from our server)
Q-124 Tag: Look
      Scale: owner-facing judgement: avatars original and premium, frames and entries elegant not loud
      Meter: screenshots both themes
      Must: pass  Plan: pass
Q-125 Tag: Layout
      Scale: cut or overlapping text on Store (all sub-tabs), purchase sheet, Vault, Rush, quests, profiles at 390×844 and 340×720, both themes
      Meter: automated + visual
      Must: 0   Plan: 0
```
