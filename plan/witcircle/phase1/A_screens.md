# A. Every screen (10 Dec 2026)

71 files under `frontend/app` (expo-router: the file is the route) and 7 owner pages served by this server. Who sees it follows the app's own lists: `PUBLIC_ROUTES` in `app/_layout.tsx` (open signed out), `GUEST_ROUTES` / `STUDENT_PARTS` in `src/guestMode.ts` (a Quiz guest), `ARENA_ROUTES` in `src/arenaMode.ts` (the browser arena). Everything else needs a signed-in student.
"JEE words" counts the texts on the screen and in its own parts (not the shared buttons and theme) that name JEE, PCM, Maths, an IIT/NIT, a JEE-side exam or a year (pocket C lists them). "Class" says whether its code already uses a class (pocket D).

| Route | File | Signed out | Quiz guest | Browser arena | JEE words | Class | Data from |
| --- | --- | :-: | :-: | :-: | ---: | :-: | --- |
| `/` | `app/(tabs)/index.tsx` |  |  |  | 75 | ✓ | jeelive.ai, this server, phone |
| `/mission` | `app/(tabs)/mission.tsx` |  |  |  | 24 |  | this server, phone |
| `/rank` | `app/(tabs)/rank.tsx` |  |  |  | 144 |  | jeelive.ai, this server, phone |
| `/rapid` | `app/(tabs)/rapid.tsx` |  | ✓ | ✓ | 45 | ✓ | this server, phone |
| `/tests` | `app/(tabs)/tests.tsx` |  |  |  | 15 | ✓ | jeelive.ai, this server, phone |
| `/+not-found` | `app/+not-found.tsx` | ✓ |  |  | 0 |  | none of its own |
| `/_sitemap` | `app/_sitemap.tsx` | ✓ |  |  | 0 |  | none of its own |
| `/account` | `app/account.tsx` |  |  | ✓ | 7 |  | jeelive.ai, this server, phone |
| `/attempt/[id]` | `app/attempt/[id].tsx` |  |  |  | 9 |  | jeelive.ai, this server, phone |
| `/catalogue` | `app/catalogue.tsx` |  |  |  | 2 | ✓ | this server, phone |
| `/change-pin` | `app/change-pin.tsx` |  |  | ✓ | 1 |  | none of its own |
| `/choice` | `app/choice/index.tsx` |  |  |  | 14 | ✓ | jeelive.ai, this server, phone |
| `/choice/pick` | `app/choice/pick.tsx` |  |  |  | 4 | ✓ | jeelive.ai, this server, phone |
| `/choice/questions` | `app/choice/questions.tsx` |  |  |  | 16 | ✓ | jeelive.ai, this server, phone |
| `/choice/shuffle` | `app/choice/shuffle.tsx` |  |  |  | 7 | ✓ | jeelive.ai, this server, phone |
| `/choice/tests` | `app/choice/tests.tsx` |  |  |  | 4 | ✓ | jeelive.ai, this server, phone |
| `/delete-account` | `app/delete-account.tsx` | ✓ |  | ✓ | 1 |  | none of its own |
| `/entry` | `app/entry.tsx` | ✓ | ✓ | ✓ | 34 | ✓ | jeelive.ai, this server, phone |
| `/exam/[slug]` | `app/exam/[slug].tsx` |  |  |  | 13 | ✓ | jeelive.ai, this server, phone |
| `/forgot-pin` | `app/forgot-pin.tsx` | ✓ | ✓ | ✓ | 1 |  | none of its own |
| `/high-chance/[subject]` | `app/high-chance/[subject].tsx` |  |  |  | 6 | ✓ | jeelive.ai, this server, phone |
| `/high-chance/chapterwise-make` | `app/high-chance/chapterwise-make.tsx` |  |  |  | 7 | ✓ | jeelive.ai, this server, phone |
| `/high-chance/chapterwise` | `app/high-chance/chapterwise.tsx` |  |  |  | 6 | ✓ | jeelive.ai, this server, phone |
| `/high-chance/mine` | `app/high-chance/mine.tsx` |  |  |  | 7 | ✓ | jeelive.ai, this server, phone |
| `/ (start: sends to Home, the Quiz lobby or sign-in)` | `app/index.tsx` |  |  |  | 0 |  | none of its own |
| `/live` | `app/live.tsx` |  |  |  | 0 |  | jeelive.ai, phone |
| `/matched/[id]` | `app/matched/[id].tsx` | ✓ |  |  | 23 |  | jeelive.ai, this server, phone |
| `/matched` | `app/matched/index.tsx` | ✓ |  |  | 24 |  | jeelive.ai, this server, phone |
| `/misfire/[id]` | `app/misfire/[id].tsx` |  |  |  | 11 |  | jeelive.ai, phone |
| `/misfire` | `app/misfire/index.tsx` |  |  |  | 20 | ✓ | jeelive.ai, this server, phone |
| `/misfire/mock/[id]` | `app/misfire/mock/[id].tsx` |  |  |  | 24 | ✓ | jeelive.ai, this server, phone |
| `/misfire/mock/new` | `app/misfire/mock/new.tsx` |  |  |  | 23 | ✓ | jeelive.ai, this server, phone |
| `/misfire/solve` | `app/misfire/solve.tsx` |  |  |  | 11 |  | jeelive.ai, phone |
| `/offline` | `app/offline/index.tsx` | ✓ | ✓ | ✓ | 22 | ✓ | this server, phone |
| `/offline/misfire/[id]` | `app/offline/misfire/[id].tsx` | ✓ | ✓ | ✓ | 0 |  | none of its own |
| `/offline/misfire` | `app/offline/misfire/index.tsx` | ✓ | ✓ | ✓ | 17 | ✓ | jeelive.ai, this server, phone |
| `/offline/misfire/new` | `app/offline/misfire/new.tsx` | ✓ | ✓ | ✓ | 0 |  | none of its own |
| `/offline/rapid` | `app/offline/rapid.tsx` | ✓ | ✓ | ✓ | 14 |  | this server, phone |
| `/offline/result` | `app/offline/result.tsx` | ✓ | ✓ | ✓ | 0 |  | jeelive.ai, phone |
| `/offline/results` | `app/offline/results.tsx` | ✓ | ✓ | ✓ | 0 |  | jeelive.ai, phone |
| `/performance` | `app/performance.tsx` |  |  |  | 1 |  | none of its own |
| `/privacy` | `app/privacy.tsx` | ✓ | ✓ | ✓ | 0 |  | phone |
| `/pyq` | `app/pyq.tsx` |  |  |  | 1 |  | jeelive.ai, phone |
| `/rapid/challenge` | `app/rapid/challenge.tsx` |  |  | ✓ | 19 | ✓ | this server, phone |
| `/rapid/cup/[cid]` | `app/rapid/cup/[cid].tsx` |  | ✓ | ✓ | 11 |  | this server, phone |
| `/rapid/cup` | `app/rapid/cup/index.tsx` |  | ✓ | ✓ | 19 | ✓ | this server, phone |
| `/rapid/cup/night` | `app/rapid/cup/night.tsx` |  | ✓ | ✓ | 12 |  | this server, phone |
| `/rapid/daily-styles` | `app/rapid/daily-styles.tsx` |  | ✓ | ✓ | 19 |  | this server, phone |
| `/rapid/daily` | `app/rapid/daily.tsx` |  | ✓ | ✓ | 27 |  | this server, phone |
| `/rapid/duel` | `app/rapid/duel.tsx` |  | ✓ | ✓ | 22 | ✓ | this server, phone |
| `/rapid/gang/[gid]` | `app/rapid/gang/[gid].tsx` |  |  | ✓ | 11 |  | this server, phone |
| `/rapid/gang/new` | `app/rapid/gang/new.tsx` |  |  | ✓ | 11 |  | this server, phone |
| `/rapid/player/[pid]` | `app/rapid/player/[pid].tsx` |  | ✓ | ✓ | 24 | ✓ | this server, phone |
| `/rapid/room/[cid]` | `app/rapid/room/[cid].tsx` |  |  | ✓ | 11 |  | this server, phone |
| `/rapid/session` | `app/rapid/session.tsx` |  | ✓ | ✓ | 17 |  | this server, phone |
| `/rapid/squads` | `app/rapid/squads.tsx` |  | ✓ | ✓ | 16 |  | this server, phone |
| `/rapid/vault` | `app/rapid/vault.tsx` |  | ✓ | ✓ | 11 |  | this server, phone |
| `/rapid/watch/[did]` | `app/rapid/watch/[did].tsx` |  | ✓ | ✓ | 11 |  | this server, phone |
| `/result/[id]` | `app/result/[id].tsx` |  |  |  | 75 | ✓ | jeelive.ai, this server, phone |
| `/score200/[track]` | `app/score200/[track].tsx` |  |  |  | 3 |  | jeelive.ai, this server, phone |
| `/score200` | `app/score200/index.tsx` |  |  |  | 7 | ✓ | jeelive.ai, this server, phone |
| `/series-analysis` | `app/series-analysis.tsx` |  |  |  | 0 |  | jeelive.ai, phone |
| `/series-leaderboard` | `app/series-leaderboard.tsx` |  |  |  | 2 |  | jeelive.ai, this server, phone |
| `/series-share` | `app/series-share.tsx` |  |  |  | 13 |  | jeelive.ai, this server, phone |
| `/set/[id]` | `app/set/[id].tsx` |  |  |  | 2 |  | jeelive.ai, phone |
| `/shift` | `app/shift/index.tsx` |  |  |  | 12 |  | jeelive.ai, this server, phone |
| `/stories/[id]` | `app/stories/[id].tsx` |  |  |  | 30 | ✓ | jeelive.ai, this server, phone |
| `/test-pass` | `app/test-pass.tsx` |  |  |  | 2 |  | jeelive.ai, phone |

## Owner pages (this server's own web pages, owner sign-in)

| Page | Module | Its note |
| --- | --- | --- |
| `/api/owner/deletions` | `owner_panel` | `panel` |
| `/api/owner/health` | `health_panel` | `page` |
| `/api/owner/notify` | `push_panel` | `page` |
| `/api/owner/partner` | `partner_panel` | `page` |
| `/api/owner/rapid` | `rf_numbers` | `page` |
| `/api/owner/score200` | `score200` | `page` |
| `/api/owner/stories` | `stories` | `page` |
