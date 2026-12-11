# L. Every server route and who calls it (10 Dec 2026)

Read from the running server itself (`server.app.routes`): 246 routes. "App: every build" means today's app code calls it; no Witcircle build exists yet, so the builds in use (pocket M) are JEELIVE builds calling these routes or fewer (an older build may not call the newest ones). The website (jeelive.ai) does not call this server: the app reaches the website through `/api/jl/*` (pocket U).

## CEO dashboard (CEO key): 15

| Method | Path | Module | What it does (its own note) |
| --- | --- | --- | --- |
| GET | `/api/ceo/contacts` | `contacts_ceo` | Contacts kept through "Dost dhundo" (see this file's top). |
| GET | `/api/ceo/contacts/list` | `contacts_ceo` | The full list of shared contacts for the owner (see shared_list), in the CEO contract's envelope. |
| GET | `/api/ceo/dream` | `ceo_api` | Students with at least one dream college, and the colleges chosen by the most students. |
| GET | `/api/ceo/economy/daily` | `ceo_api` | Coins, diamonds and XP paid for Rapid Fire matches per IST day (rf_awards), and every wallet today. |
| GET | `/api/ceo/mission` | `ceo_api` | Mission links: how many students made one, friends helped in all, and per IST day the browsers that first |
| GET | `/api/ceo/mission/links` | `ceo_api` | Every Mission link, newest first (same moment: by code, so a page never repeats or skips one). |
| GET | `/api/ceo/overview` | `ceo_api` | overview |
| GET | `/api/ceo/rapid/daily` | `ceo_api` | Rapid Fire per IST day, from the paid-match ledger (rf_awards). players = students who finished a match; |
| GET | `/api/ceo/rapid/guests` | `rf_numbers` | Rapid Fire guests beside the students (see this file's top). |
| GET | `/api/ceo/signups` | `ceo_api` | One row per student this server has seen (student_numbers.py), newest first (same moment: by uid, so a page |
| GET | `/api/ceo/signups/daily` | `ceo_api` | Per IST day: students the app saw for the first time (first_seen) and accounts made through the app |
| GET | `/api/ceo/stories/daily` | `ceo_api` | Per IST day and story: how often it was opened and its buttons tapped (main = the slide's first button, |
| GET | `/api/ceo/users` | `ceo_api` | users |
| GET | `/api/ceo/v2/rapid-fire/compare` | `ceo_rf_v2` | Per day, the current /api/ceo/rapid/daily players and games beside the new summary's, and why they differ. |
| GET | `/api/ceo/v2/rapid-fire/summary` | `ceo_rf_v2` | Rapid Fire players, games, guest identities, daily rows and modes (this file's top says how each is counted). |

## app: every build: 95

| Method | Path | Module | What it does (its own note) |
| --- | --- | --- | --- |
| POST | `/api/account/delete-request` | `account_deletion` | request_deletion |
| POST | `/api/account/forgot-pin` | `pin_reset` | forgot_pin |
| GET | `/api/app/classes` | `class_levels` | classes |
| GET | `/api/app/stories` | `stories` | public |
| GET | `/api/app/stories/art/{sid}` | `stories` | A coming-soon story's picture. Asked for with its version (?v=, from the row's answer) it is kept for a year. |
| POST | `/api/app/stories/tap` | `stories` | One story open or button tap, counted (see TAP_BUTTONS). |
| GET | `/api/app/switches` | `app_switches` | switches |
| GET | `/api/j/{code}` | `mission_links` | open_link |
| GET | `/api/rf/art/{name}` | `squads` | Squad levels 2-4 are downloaded when first needed, so they never add to the app's size. So is the 30-second |
| GET | `/api/rf/badla` | `social` | Friends you owe a Badla: your latest 1 v 1s against them were losses (ties skipped). It is gone once you win one |
| GET | `/api/rf/bank` | `rf_bank` | bank |
| GET | `/api/rf/bank/part` | `rf_bank` | bank_part |
| POST | `/api/rf/blocks` | `social` | block |
| DELETE | `/api/rf/blocks/{pid}` | `social` | unblock |
| GET | `/api/rf/c/{cid}` | `rooms` | challenge_page |
| GET | `/api/rf/catalog` | `card_bank` | rf_catalog |
| POST | `/api/rf/challenges` | `rooms` | create |
| GET | `/api/rf/challenges/{cid}` | `rooms` | get |
| GET | `/api/rf/contacts` | `contacts` | state |
| POST | `/api/rf/contacts/batch` | `contacts` | batch |
| POST | `/api/rf/contacts/consent` | `contacts` | consent |
| POST | `/api/rf/contacts/friend` | `contacts` | friend |
| POST | `/api/rf/contacts/stop` | `contacts` | stop |
| GET | `/api/rf/cups` | `cups` | Your last 10 cups, newest first. |
| POST | `/api/rf/cups` | `cups` | create |
| GET | `/api/rf/cups/champions` | `cups` | Champions Wall: the last Cup Night's champions (real players only), shown until the next night's doors open. |
| GET | `/api/rf/cups/night` | `cups` | Tonight's Cup Night: the countdown, who has joined (your friends first), and after 8 pm the cups with their champions. |
| POST | `/api/rf/cups/watch` | `cups` | Follow a cup with its watch code: its bracket and every live match. Up to 100 people per cup. |
| GET | `/api/rf/cups/{cid}` | `cups` | get |
| POST | `/api/rf/cups/{cid}/join` | `cups` | join |
| GET | `/api/rf/daily` | `daily` | The lobby card and the pop-up: today's state, how many have played, the top three, and yesterday's champions. |
| POST | `/api/rf/daily/answer` | `daily` | answer |
| GET | `/api/rf/daily/board` | `daily` | leaderboard |
| POST | `/api/rf/daily/finish` | `daily` | Leave early: the cards not answered count as skipped, and the score goes on the board. |
| GET | `/api/rf/daily/misses` | `daily` | The result screen's Misfires tab: the cards of the student's own finished run that were not answered right, |
| POST | `/api/rf/daily/start` | `daily` | One try a day. Opening it again carries on from the card on screen (its clock kept running). |
| GET | `/api/rf/dream` | `dream` | read |
| POST | `/api/rf/dream/cheered` | `dream` | Dreams whose "Dream Unlocked" celebration has played, so no device plays it again. |
| PUT | `/api/rf/dream/dreams` | `dream` | The phone's list after its changes, merged into the account's current list; returns the account's list. |
| POST | `/api/rf/dream/mocks` | `dream` | Released full mocks seen on any device; the same mock again replaces its older copy. Newest 30 are kept. |
| DELETE | `/api/rf/dream/mocks/{mock_id}` | `dream` | Takes one paper out of the account's mocks: the app found it is not a full mock (a long chapter test that an |
| GET | `/api/rf/duels` | `duels` | mine |
| POST | `/api/rf/duels` | `duels` | create |
| GET | `/api/rf/duels/live` | `duels` | Matches being played right now by your friends and gang mates, to watch. |
| GET | `/api/rf/duels/{did}` | `duels` | get |
| POST | `/api/rf/duels/{did}/answer` | `duels` | answer |
| POST | `/api/rf/duels/{did}/bot` | `duels` | vs_bot |
| POST | `/api/rf/duels/{did}/cancel` | `duels` | cancel |
| POST | `/api/rf/duels/{did}/forfeit` | `duels` | forfeit |
| GET | `/api/rf/duels/{did}/watch` | `duels` | watch |
| GET | `/api/rf/feed` | `social` | What your friends did in the arena over the last 7 days: wins, win runs, rare diamonds, level-ups and trophies. |
| GET | `/api/rf/friends` | `social` | friends |
| POST | `/api/rf/friends` | `social` | A Friend Code makes both players friends at once: whoever shares their code agrees to it. |
| GET | `/api/rf/friends/code` | `social` | Your own Friend Code, to share with the people you want as friends. |
| GET | `/api/rf/friends/code/{code}` | `social` | Who owns this Friend Code (shown before you add them). |
| DELETE | `/api/rf/friends/{pid}` | `social` | remove_friend |
| GET | `/api/rf/g/{gid}/{code}` | `rooms` | gang_page |
| GET | `/api/rf/gangs` | `gangs` | mine |
| POST | `/api/rf/gangs` | `gangs` | create |
| GET | `/api/rf/gangs/search` | `gangs` | Find a rival gang for a Gang Battle by its name or its gang code. |
| DELETE | `/api/rf/gangs/{gid}` | `gangs` | close |
| GET | `/api/rf/gangs/{gid}` | `gangs` | detail |
| PATCH | `/api/rf/gangs/{gid}` | `gangs` | edit |
| POST | `/api/rf/gangs/{gid}/leave` | `gangs` | leave |
| POST | `/api/rf/gangs/{gid}/members` | `gangs` | add_members |
| DELETE | `/api/rf/gangs/{gid}/members/{pid}` | `gangs` | remove_member |
| POST | `/api/rf/gangs/{gid}/report` | `gangs` | report |
| GET | `/api/rf/history` | `sprints` | rf_history |
| GET | `/api/rf/inbox` | `rooms` | inbox |
| GET | `/api/rf/leaderboard` | `gamify` | leaderboard |
| GET | `/api/rf/league/friends` | `leagues` | friends_league |
| POST | `/api/rf/league/friends/claim` | `leagues` | claim_friends |
| GET | `/api/rf/league/gangwar` | `leagues` | Everyone who played Gang vs Gang, ranked by the points they scored for their gang. Top 100, all time. |
| GET | `/api/rf/mission/me` | `mission_links` | mine |
| GET | `/api/rf/name` | `social` | The name the student wrote for themselves ("" = none yet), for the Account screen. |
| POST | `/api/rf/notices/{nid}/dismiss` | `social` | dismiss |
| GET | `/api/rf/players/{pid}` | `social` | player_profile |
| GET | `/api/rf/players/{pid}/h2h` | `social` | Every 1 v 1 match between you and this player, newest first. |
| GET | `/api/rf/profile` | `gamify` | profile |
| POST | `/api/rf/push/device` | `push_devices` | device |
| POST | `/api/rf/push/device/off` | `push_devices` | device_off |
| POST | `/api/rf/quests/claim` | `gamify` | claim |
| GET | `/api/rf/revision` | `revision` | revision |
| POST | `/api/rf/rush/claim` | `gamify` | rush_claim |
| POST | `/api/rf/sessions` | `sprints` | rf_create |
| POST | `/api/rf/sessions/offline` | `sprints` | A Solo Sprint the phone dealt from its own copy of the cards (rf_bank.py) and played without the server: it is |
| GET | `/api/rf/sessions/{sid}` | `sprints` | rf_get |
| POST | `/api/rf/sessions/{sid}/complete` | `sprints` | rf_complete |
| GET | `/api/rf/shop` | `gamify` | shop |
| GET | `/api/rf/squads` | `squads` | squads |
| GET | `/api/rf/weak-topics` | `revision` | weak_topic_list |
| GET | `/api/score200/{track}` | `score200` | track_mocks |
| GET | `/api/shift/home` | `shift_papers` | home |
| GET | `/api/shift/paper/{set_id}` | `shift_papers` | Public: which shift a paper belongs to, for its result's Rank Card. 404 = not a shift paper (no card). |
| GET | `/api/tags/paper/{set_id}` | `question_tags` | Public, as the website's door is: a paper's tags are the same for everyone. |

## app: every build (relay to jeelive.ai): 1

| Method | Path | Module | What it does (its own note) |
| --- | --- | --- | --- |
| DELETE GET PATCH POST PUT | `/api/jl/{path:path}` | `jl_proxy` | jeelive_proxy |

## browser arena (jeelive.ai's Rapid Fire): 10

| Method | Path | Module | What it does (its own note) |
| --- | --- | --- | --- |
|  | `/api/arena` | `arena_web` | arena_root |
| GET | `/api/arena` | `arena_web` | arena_root |
| GET | `/api/arena/website-connect` | `rf_website` | connect |
| GET | `/api/arena/website-signin` | `rf_website` | signin |
|  | `/api/arena/{path:path}` | `arena_web` | arena_file |
| GET | `/api/arena/{path:path}` | `arena_web` | arena_file |
| GET | `/api/rf/web/session` | `rf_website` | session |
| POST | `/api/rf/web/signout` | `rf_website` | signout |
| GET | `/api/rf/web/status` | `rf_website` | status |
| POST | `/api/rf/website-signout` | `rf_website` | website_signout |

## not found in today's app code (server-side, a link, or a test): 68

| Method | Path | Module | What it does (its own note) |
| --- | --- | --- | --- |
| GET | `/api/account/delete-request/{rid}` | `account_deletion` | request_status |
| GET | `/api/choice/bank` | `choice` | bank |
| GET | `/api/choice/chapters/{chapter_id}` | `choice` | chapter |
| GET | `/api/high-chance/bank` | `high_chance` | bank |
| GET | `/api/high-chance/questions/{subject}` | `high_chance` | questions |
| GET | `/api/marketing/downloads` | `marketing_media` | Standalone file-delivery document, outside the Expo app/router; no login. |
| GET | `/api/marketing/launch/{name}` | `marketing_media` | campaign_asset |
| GET | `/api/marketing/videos.zip` | `marketing_media` | Short, copyable URL with the same verified byte/range delivery contract. |
| GET | `/api/matched` | `matched` | index |
| GET | `/api/matched/paper/{paper_id}` | `matched` | For the test player and the result of a Matched paper: the JEE question each of its questions matched. |
| GET | `/api/matched/{shift_id}` | `matched` | shift |
| POST | `/api/rank/bitsat` | `rank_bitsat` | predict |
| POST | `/api/rank/college` | `rank_predictor` | college |
| GET | `/api/rank/colleges` | `rank_tools` | colleges |
| POST | `/api/rank/comedk` | `rank_comedk` | predict |
| POST | `/api/rank/comedk/college` | `rank_comedk` | college |
| POST | `/api/rank/compare` | `rank_tools` | compare |
| POST | `/api/rank/compare/colleges` | `rank_tools` | compare_colleges |
| POST | `/api/rank/cutoff` | `rank_cutoff` | cutoff |
| GET | `/api/rank/cutoff/options` | `rank_cutoff` | options |
| POST | `/api/rank/estimate` | `rank_predictor` | Rank predictor: marks -> percentile and rank only (no colleges), with all three paper types side by side. |
| GET | `/api/rank/meta` | `rank_predictor` | meta |
| POST | `/api/rank/pdf/bitsat` | `rank_pdf` | bitsat |
| POST | `/api/rank/pdf/comedk` | `rank_pdf` | comedk |
| POST | `/api/rank/pdf/cutoff` | `rank_pdf` | cutoff |
| POST | `/api/rank/pdf/jee` | `rank_pdf` | jee |
| POST | `/api/rank/pdf/saved` | `rank_pdf` | saved |
| POST | `/api/rank/pdf/target/bitsat` | `rank_pdf` | target_bitsat |
| POST | `/api/rank/pdf/target/comedk` | `rank_pdf` | target_comedk |
| POST | `/api/rank/pdf/target/jee` | `rank_pdf` | target_jee |
| POST | `/api/rank/percentile` | `rank_tools` | percentile |
| POST | `/api/rank/predict` | `rank_predictor` | predict |
| GET | `/api/rank/target/bitsat` | `rank_tools` | target_bitsat |
| POST | `/api/rank/target/comedk` | `rank_tools` | target_comedk |
| POST | `/api/rank/target/jee` | `rank_tools` | target_jee |
| POST | `/api/rank/x/{exam}/branch` | `rank_seats` | branch |
| POST | `/api/rank/x/{exam}/college` | `rank_seats` | college |
| POST | `/api/rank/x/{exam}/compare` | `rank_seats` | compare |
| POST | `/api/rank/x/{exam}/estimate` | `rank_seats` | Rank predictor: marks -> every rank list the student is on (JEE Advanced) / GMR range with each analysis (WBJEE). |
| GET | `/api/rank/x/{exam}/meta` | `rank_seats` | _meta |
| POST | `/api/rank/x/{exam}/predict` | `rank_seats` | predict |
| POST | `/api/rf/access` | `rf_access` | access |
| POST | `/api/rf/access/revoke` | `rf_access` | revoke |
| GET | `/api/rf/cards` | `gamify` | cards |
| POST | `/api/rf/challenges/{cid}/accept` | `rooms` | accept |
| POST | `/api/rf/challenges/{cid}/cancel` | `rooms` | cancel |
| POST | `/api/rf/challenges/{cid}/decline` | `rooms` | decline |
| POST | `/api/rf/challenges/{cid}/leave` | `rooms` | leave |
| POST | `/api/rf/challenges/{cid}/start` | `rooms` | start_now |
| POST | `/api/rf/cups/night/join` | `cups` | night_join |
| POST | `/api/rf/cups/night/leave` | `cups` | night_leave |
| POST | `/api/rf/cups/{cid}/leave` | `cups` | leave |
| POST | `/api/rf/cups/{cid}/start` | `cups` | start |
| POST | `/api/rf/duels/join` | `duels` | join |
| WS | `/api/rf/duels/{did}/ws` | `duels` | live |
| POST | `/api/rf/gangs/{gid}/join` | `gangs` | Join with the gang's invite link. |
| POST | `/api/rf/guest` | `rf_guest` | guest |
| POST | `/api/rf/profile/avatar` | `gamify` | avatar |
| POST | `/api/rf/profile/name` | `gamify` | set_name |
| POST | `/api/rf/shop/buy` | `gamify` | buy |
| POST | `/api/rf/shop/equip` | `gamify` | equip |
| POST | `/api/rf/squads/buy` | `squads` | buy |
| POST | `/api/rf/squads/equip` | `squads` | equip |
| GET | `/api/shift/session` | `shift_papers` | session_view |
| GET | `/docs` | `fastapi.applications` | swagger_ui_html |
| GET | `/docs/oauth2-redirect` | `fastapi.applications` | swagger_ui_redirect |
| GET | `/openapi.json` | `fastapi.applications` | openapi |
| GET | `/redoc` | `fastapi.applications` | redoc_html |

## owner (owner sign-in): 38

| Method | Path | Module | What it does (its own note) |
| --- | --- | --- | --- |
| GET | `/api/owner-downloads/{token}` | `owner_downloads` | download |
| GET | `/api/owner/deletion-requests` | `owner_panel` | requests_list |
| POST | `/api/owner/deletion-requests/{rid}/{action}` | `owner_panel` | decide |
| GET | `/api/owner/deletions` | `owner_panel` | panel |
| GET | `/api/owner/health` | `health_panel` | page |
| GET | `/api/owner/health/alerts` | `health_alerts` | status |
| POST | `/api/owner/health/alerts/test` | `health_alerts` | test |
| GET | `/api/owner/health/data` | `health_panel` | data |
| POST | `/api/owner/logout` | `owner_panel` | sign_out |
| GET | `/api/owner/notify` | `push_panel` | page |
| POST | `/api/owner/notify/check` | `push_panel` | check |
| GET | `/api/owner/notify/data` | `push_panel` | data |
| POST | `/api/owner/notify/send` | `push_panel` | send |
| POST | `/api/owner/notify/test` | `push_panel` | test |
| GET | `/api/owner/partner` | `partner_panel` | page |
| GET | `/api/owner/partner/data` | `partner_panel` | data |
| POST | `/api/owner/partner/key` | `partner_panel` | key |
| POST | `/api/owner/partner/link` | `partner_panel` | link |
| POST | `/api/owner/partner/package` | `partner_panel` | package |
| POST | `/api/owner/partner/secret` | `partner_panel` | secret |
| POST | `/api/owner/partner/send-now` | `partner_panel` | send_now |
| POST | `/api/owner/partner/settings` | `partner_panel` | save |
| POST | `/api/owner/partner/share` | `partner_panel` | share |
| POST | `/api/owner/partner/share/key` | `partner_panel` | share_key |
| GET | `/api/owner/rapid` | `rf_numbers` | page |
| GET | `/api/owner/rapid/data` | `rf_numbers` | owner_data |
| GET | `/api/owner/score200` | `score200` | page |
| POST | `/api/owner/score200/check` | `score200` | check_paper |
| GET | `/api/owner/score200/data` | `score200` | data |
| POST | `/api/owner/session` | `owner_panel` | sign_in |
| GET | `/api/owner/stories` | `stories` | page |
| PUT | `/api/owner/stories/art/{sid}` | `stories` | The owner's own picture for a coming-soon story (the body is the file itself). |
| PUT | `/api/owner/stories/art/{sid}/previous` | `stories` | Back to the picture this story had before the current one (it becomes the current one again; nothing is lost). |
| PUT | `/api/owner/stories/cards` | `stories` | The owner's story cards, all at once (a card left out is no longer shown). Every version stays in cards_history. |
| GET | `/api/owner/stories/data` | `stories` | read |
| PUT | `/api/owner/stories/data` | `stories` | save |
| PUT | `/api/owner/stories/dates` | `stories` | Sets (or, with no date, removes) one coming-soon story's exam date. Every change is kept in date_history. |
| GET | `/api/owner/stories/taps` | `stories` | Opens and taps of the last 14 India days, per story and per day, for the owner page. |

## owner's preview only: 2

| Method | Path | Module | What it does (its own note) |
| --- | --- | --- | --- |
| GET | `/api/preview/shots` | `preview_shots` | shots_page |
| GET | `/api/preview/shots/{name}` | `preview_shots` | shot |

## partner app (switched off): 7

| Method | Path | Module | What it does (its own note) |
| --- | --- | --- | --- |
| POST | `/api/partner/v1/feed/applied` | `partner_feed` | applied |
| POST | `/api/partner/v1/feed/failed` | `partner_feed` | failed |
| GET | `/api/partner/v1/feed/log` | `partner_feed` | log |
| GET | `/api/partner/v1/feed/versions` | `partner_feed` | versions |
| GET | `/api/partner/v1/feed/{dataset}/changes` | `partner_feed` | changes |
| GET | `/api/partner/v1/feed/{dataset}/file` | `partner_feed` | file |
| POST | `/api/partner/v1/students/verify` | `partner_share` | verify |

## public web, link previews, health checks: 10

| Method | Path | Module | What it does (its own note) |
| --- | --- | --- | --- |
| GET | `/api/brand/cards/{kind}.jpg` | `branding` | original_card |
| GET | `/api/brand/launch/{kind}.png` | `branding` | native_launch_image |
| GET | `/api/brand/logo.svg` | `branding` | original_logo |
| GET | `/api/brand/rapid/{kind}.webp` | `branding` | rapid_art |
| GET | `/api/health/load` | `server` | This process's load (no player data): event-loop delay, requests in flight, live sockets, whether new matches wait. |
| GET | `/api/legal/delete-account` | `legal_pages` | deletion_page |
| GET | `/api/legal/information` | `legal_pages` | information |
| GET | `/api/legal/privacy` | `legal_pages` | privacy |
|  | `/health` | `server` | health |
| GET | `/health` | `server` | health |
