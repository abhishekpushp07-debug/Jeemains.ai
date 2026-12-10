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
