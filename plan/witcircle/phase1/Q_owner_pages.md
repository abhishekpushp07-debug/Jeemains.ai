# Q. Every owner page and switch (10 Dec 2026)

## Owner pages: 7

| Page | Module | Its note |
| --- | --- | --- |
| `/api/owner/deletions` | `owner_panel` | `panel` |
| `/api/owner/health` | `health_panel` | `page` |
| `/api/owner/notify` | `push_panel` | `page` |
| `/api/owner/partner` | `partner_panel` | `page` |
| `/api/owner/rapid` | `rf_numbers` | `page` |
| `/api/owner/score200` | `score200` | `page` |
| `/api/owner/stories` | `stories` | `page` |

## Owner actions (buttons and switches on those pages): 21

| Method | Path | Module | Its note |
| --- | --- | --- | --- |
| POST | `/api/owner/deletion-requests/{rid}/{action}` | `owner_panel` | decide |
| POST | `/api/owner/health/alerts/test` | `health_alerts` | test |
| POST | `/api/owner/logout` | `owner_panel` | sign_out |
| POST | `/api/owner/notify/check` | `push_panel` | check |
| POST | `/api/owner/notify/send` | `push_panel` | send |
| POST | `/api/owner/notify/test` | `push_panel` | test |
| POST | `/api/owner/partner/key` | `partner_panel` | key |
| POST | `/api/owner/partner/link` | `partner_panel` | link |
| POST | `/api/owner/partner/package` | `partner_panel` | package |
| POST | `/api/owner/partner/secret` | `partner_panel` | secret |
| POST | `/api/owner/partner/send-now` | `partner_panel` | send_now |
| POST | `/api/owner/partner/settings` | `partner_panel` | save |
| POST | `/api/owner/partner/share` | `partner_panel` | share |
| POST | `/api/owner/partner/share/key` | `partner_panel` | share_key |
| POST | `/api/owner/score200/check` | `score200` | check_paper |
| POST | `/api/owner/session` | `owner_panel` | sign_in |
| PUT | `/api/owner/stories/art/{sid}` | `stories` | The owner's own picture for a coming-soon story (the body is the file itself). |
| PUT | `/api/owner/stories/art/{sid}/previous` | `stories` | Back to the picture this story had before the current one (it becomes the current one again; nothing is lost). |
| PUT | `/api/owner/stories/cards` | `stories` | The owner's story cards, all at once (a card left out is no longer shown). Every version stays in cards_history. |
| PUT | `/api/owner/stories/data` | `stories` | save |
| PUT | `/api/owner/stories/dates` | `stories` | Sets (or, with no date, removes) one coming-soon story's exam date. Every change is kept in date_history. |

## App switches (`backend/app_switches.py`, sent by `GET /api/app/switches`; changed by publishing): 6

| Line | Switch | Value today | Its note |
| ---: | --- | --- | --- |
| 22 | `PICTURES_STEP` | `5` | How much of the website's new picture way the app uses, in the order of the website's note (memory/WEBSITE_PICTURES_REPLY_2.md, section 6; the whole story: memory/PICTURES_APP.md). Each step includes the ones before it, and every step is used only for a paper whose rows carry the website's asset_revision: against a website that gives its old answers nothing changes, whatever this number is. 0  off |
| 32 | `MATCHED_CARD` | `"auto"` | Home's "Matched" card (the JEE Main questions that matched ours) in place of the All India series card, and the same offer on the sign-in screen (the whole story: memory/MATCHED_CONTRACT.md): "auto"  from the first published Matched shift (the day of JEE Main's first shift: the All India series then keeps a bar under the card for its remaining days), and in any case from the day after the series'  |
| 40 | `KEEP_RESULTS` | `10` | Finished papers a phone keeps for itself, so a result opens at once on a weak line and without one (frontend src/offline/papers.ts): the result with its questions, answers and solutions, and its pictures in the website's parts of 12 (never the one-picture route, so only while PICTURES_STEP is 4 or more). The number is how many papers a phone may fetch in one run (a run: the app opened or brought b |
| 46 | `KEEP_BACKGROUND` | `1` | The phone's own background run while the app is closed (frontend src/offline/background.ts, a real app build only): the same keeping as above (Rapid Fire's cards, rounds played without a line, finished papers), started by the phone itself now and then, on Wi-Fi or mobile data. 1 = on. 0 = every phone stops it at its next run (and does not start it again); what is kept stays, and the app keeps thin |
| 51 | `STORES` | `{"android": "https://play.google.com/store/apps/details?id=c` | Where the browser copy of Rapid Fire (/api/arena: for a friend who opened a match link without the app) sends that friend at the end of a result (frontend src/rapid/GetTheApp.tsx): the store of their own phone. "" = no button for that store yet (the iPhone app is not in the App Store yet: put its https address here when it is; no new build). |
| 57 | `CONTACTS` | `{"android": "everyone", "ios": "everyone"}` | "Dost dhundo" on the Mission tab (contacts.py), per phone: "everyone" · "test" (TEST students only) · "off". Off hides the card for students who never said yes; those who did still see their friends and "Contacts band karo", and nothing new is sent. Owner, 8 Dec 2026: on for everyone on both phones; if Apple or Google Play object, set that phone to "off" (no new build needed). |
