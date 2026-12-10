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
