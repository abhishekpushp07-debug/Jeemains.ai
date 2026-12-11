# E. Where each screen's data comes from (10 Dec 2026)

Read from the calls in each screen's own files (followed through its imports, stopping at shared pieces). jeelive.ai = `api()`/`post()`/... in `src/api/client.ts`, which go to this server's `/api/jl/*` and on to the website with the student's own session. This server = `rf()` (`/api/rf/*`) and `${BACKEND}/api/...`. Phone = the screen's files use the phone's storage (`src/utils/storage`, AsyncStorage, files, SecureStore). `{…}` is a value filled in (an id).

## `/` (`app/(tabs)/index.tsx`)

- Files of its own: 85; phone storage: yes
- jeelive.ai (17): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/auth/session`, `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/summary`, `/my/misfire?`, `/my/sets/{…}`, `/my/tests?`, `/my/tests?tab=progress&page=1`, `/score200/{…}/weightage`, `/series/all-india-jee`, `/series/all-india-jee/history?page=1`, `/series/all-india-jee/history?page={…}`, `/series/all-india-jee/streak`, `/test-pass/aits`, `/test-pass/aits/{…}`
- This server (32): `/api/app/classes?v={…}`, `/api/app/stories`, `/api/app/stories/art/{…}?v={…}`, `/api/j/{…}`, `/api/matched{…}`, `/api/rank{…}`, `/api/rf/art/dream_cheer.m4a`, `/api/rf/art/squad{…}_{…}{…}.webp`, `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/catalog?exam=JEE`, `/api/rf/challenges`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/dream`, `/api/rf/dream/cheered`, `/api/rf/dream/dreams`, `/api/rf/dream/mocks`, `/api/rf/dream/mocks/{…}`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/mission/me`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`, `/api/score200/{…}`, `/api/shift/home`, `/api/shift{…}`, `/api/tags/paper/{…}`

## `/mission` (`app/(tabs)/mission.tsx`)

- Files of its own: 21; phone storage: yes
- jeelive.ai (0): none
- This server (21): `/api/j/{…}`, `/api/rank{…}`, `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/contacts/batch`, `/api/rf/contacts/consent`, `/api/rf/contacts/friend`, `/api/rf/contacts/stop`, `/api/rf/contacts?platform={…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/mission/me`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rank` (`app/(tabs)/rank.tsx`)

- Files of its own: 61; phone storage: yes
- jeelive.ai (4): `/my/sets/{…}`, `/my/tests?`, `/test-pass/aits`, `/test-pass/aits/{…}`
- This server (22): `/api/j/{…}`, `/api/rank/pdf{…}`, `/api/rank{…}`, `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/dream`, `/api/rf/dream/cheered`, `/api/rf/dream/dreams`, `/api/rf/dream/mocks`, `/api/rf/dream/mocks/{…}`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/mission/me`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rapid` (`app/(tabs)/rapid.tsx`)

- Files of its own: 46; phone storage: yes
- jeelive.ai (0): none
- This server (36): `/api/app/classes?v={…}`, `/api/rf/art/squad{…}_{…}{…}.webp`, `/api/rf/badla`, `/api/rf/bank/part?exam={…}&subject={…}&h={…}`, `/api/rf/bank?exam={…}`, `/api/rf/c/{…}`, `/api/rf/catalog?exam=JEE`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/daily/board?exam=JEE`, `/api/rf/daily/misses?exam=JEE&day={…}`, `/api/rf/daily?exam=JEE`, `/api/rf/duels/live`, `/api/rf/duels?exam=JEE`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/friends/code/{…}`, `/api/rf/gangs`, `/api/rf/gangs/{…}/leave`, `/api/rf/history?exam=JEE`, `/api/rf/inbox`, `/api/rf/leaderboard?exam=JEE`, `/api/rf/league/friends`, `/api/rf/league/friends/claim`, `/api/rf/league/gangwar`, `/api/rf/notices/{…}/dismiss`, `/api/rf/players/{…}/h2h`, `/api/rf/quests/claim`, `/api/rf/revision?exam=JEE`, `/api/rf/rush/claim`, `/api/rf/shop`, `/api/rf/squads`, `/api/rf/weak-topics?exam=JEE`

## `/tests` (`app/(tabs)/tests.tsx`)

- Files of its own: 21; phone storage: yes
- jeelive.ai (13): `/auth/session`, `/choice/papers`, `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/summary`, `/my/misfire?`, `/my/tests/compare`, `/my/tests/saved/`, `/my/tests?`, `/series/all-india-jee`, `/series/all-india-jee/history?page=1`, `/series/all-india-jee/history?page={…}`, `/series/all-india-jee/streak`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/+not-found` (`app/+not-found.tsx`)

- Files of its own: 1; phone storage: no
- jeelive.ai (0): none
- This server (0): none

## `/_sitemap` (`app/_sitemap.tsx`)

- Files of its own: 1; phone storage: no
- jeelive.ai (0): none
- This server (0): none

## `/account` (`app/account.tsx`)

- Files of its own: 22; phone storage: yes
- jeelive.ai (3): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/my/tests?`
- This server (3): `/api/rf/bank/part?exam={…}&subject={…}&h={…}`, `/api/rf/bank?exam={…}`, `/api/rf/name`

## `/attempt/[id]` (`app/attempt/[id].tsx`)

- Files of its own: 35; phone storage: yes
- jeelive.ai (17): `/attempts/`, `/attempts/{…}/ai-solutions`, `/attempts/{…}/answers/{…}`, `/attempts/{…}/begin`, `/attempts/{…}/bonus`, `/attempts/{…}/results?score_version=original`, `/attempts/{…}/solution`, `/attempts/{…}/solution/close`, `/attempts/{…}/solution/open`, `/attempts/{…}/solution/{…}`, `/attempts/{…}/status`, `/attempts/{…}/submit`, `/attempts/{…}/timeline`, `/attempts/{…}/visit`, `/my/tests?`, `/test-pass/aits`, `/test-pass/aits/{…}`
- This server (1): `/api/matched{…}`

## `/catalogue` (`app/catalogue.tsx`)

- Files of its own: 6; phone storage: yes
- jeelive.ai (0): none
- This server (1): `/api/app/classes?v={…}`

## `/change-pin` (`app/change-pin.tsx`)

- Files of its own: 2; phone storage: no
- jeelive.ai (0): none
- This server (0): none

## `/choice` (`app/choice/index.tsx`)

- Files of its own: 13; phone storage: yes
- jeelive.ai (2): `/auth/session`, `/choice/papers`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/choice/pick` (`app/choice/pick.tsx`)

- Files of its own: 16; phone storage: yes
- jeelive.ai (2): `/auth/session`, `/choice/papers`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/choice/questions` (`app/choice/questions.tsx`)

- Files of its own: 21; phone storage: yes
- jeelive.ai (7): `/auth/session`, `/choice/papers`, `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/summary`, `/my/misfire?`, `/series/all-india-jee/history?page={…}`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/choice/shuffle` (`app/choice/shuffle.tsx`)

- Files of its own: 16; phone storage: yes
- jeelive.ai (2): `/auth/session`, `/choice/papers`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/choice/tests` (`app/choice/tests.tsx`)

- Files of its own: 13; phone storage: yes
- jeelive.ai (2): `/auth/session`, `/choice/papers`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/delete-account` (`app/delete-account.tsx`)

- Files of its own: 5; phone storage: no
- jeelive.ai (0): none
- This server (0): none

## `/entry` (`app/entry.tsx`)

- Files of its own: 44; phone storage: yes
- jeelive.ai (10): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/auth/session`, `/choice/papers`, `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/summary`, `/my/misfire?`, `/my/tests?`, `/series/all-india-jee/history?page={…}`
- This server (20): `/api/app/classes?v={…}`, `/api/choice{…}`, `/api/matched{…}`, `/api/rf/badla`, `/api/rf/bank/part?exam={…}&subject={…}&h={…}`, `/api/rf/bank?exam={…}`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/sessions/offline`, `/api/rf/sessions/{…}/complete`, `/api/rf/squads`

## `/exam/[slug]` (`app/exam/[slug].tsx`)

- Files of its own: 39; phone storage: yes
- jeelive.ai (12): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/auth/session`, `/choice/papers`, `/high-chance/chapters?exam={…}`, `/high-chance/chapterwise/open?exam={…}`, `/high-chance/chapterwise/papers`, `/high-chance/chapterwise/review`, `/high-chance/coverage?exam={…}`, `/high-chance/my-mocks?exam={…}&page={…}&per_page=12`, `/high-chance/papers`, `/my/tests?`
- This server (3): `/api/app/classes?v={…}`, `/api/choice{…}`, `/api/high-chance{…}`

## `/forgot-pin` (`app/forgot-pin.tsx`)

- Files of its own: 2; phone storage: no
- jeelive.ai (0): none
- This server (0): none

## `/high-chance/[subject]` (`app/high-chance/[subject].tsx`)

- Files of its own: 10; phone storage: yes
- jeelive.ai (3): `/auth/session`, `/choice/papers`, `/high-chance/papers`
- This server (3): `/api/app/classes?v={…}`, `/api/choice{…}`, `/api/high-chance{…}`

## `/high-chance/chapterwise-make` (`app/high-chance/chapterwise-make.tsx`)

- Files of its own: 16; phone storage: yes
- jeelive.ai (9): `/auth/session`, `/choice/papers`, `/high-chance/chapters?exam={…}`, `/high-chance/chapterwise/open?exam={…}`, `/high-chance/chapterwise/papers`, `/high-chance/chapterwise/review`, `/high-chance/coverage?exam={…}`, `/high-chance/my-mocks?exam={…}&page={…}&per_page=12`, `/high-chance/papers`
- This server (3): `/api/app/classes?v={…}`, `/api/choice{…}`, `/api/high-chance{…}`

## `/high-chance/chapterwise` (`app/high-chance/chapterwise.tsx`)

- Files of its own: 10; phone storage: yes
- jeelive.ai (8): `/auth/session`, `/choice/papers`, `/high-chance/chapters?exam={…}`, `/high-chance/chapterwise/open?exam={…}`, `/high-chance/chapterwise/papers`, `/high-chance/chapterwise/review`, `/high-chance/coverage?exam={…}`, `/high-chance/my-mocks?exam={…}&page={…}&per_page=12`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/high-chance/mine` (`app/high-chance/mine.tsx`)

- Files of its own: 10; phone storage: yes
- jeelive.ai (8): `/auth/session`, `/choice/papers`, `/high-chance/chapters?exam={…}`, `/high-chance/chapterwise/open?exam={…}`, `/high-chance/chapterwise/papers`, `/high-chance/chapterwise/review`, `/high-chance/coverage?exam={…}`, `/high-chance/my-mocks?exam={…}&page={…}&per_page=12`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/ (start: sends to Home, the Quiz lobby or sign-in)` (`app/index.tsx`)

- Files of its own: 1; phone storage: no
- jeelive.ai (0): none
- This server (0): none

## `/live` (`app/live.tsx`)

- Files of its own: 4; phone storage: yes
- jeelive.ai (4): `/series/all-india-jee`, `/series/all-india-jee/history?page=1`, `/series/all-india-jee/history?page={…}`, `/series/all-india-jee/streak`
- This server (0): none

## `/matched/[id]` (`app/matched/[id].tsx`)

- Files of its own: 24; phone storage: yes
- jeelive.ai (5): `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/summary`, `/my/misfire?`, `/series/all-india-jee/history?page={…}`
- This server (1): `/api/matched{…}`

## `/matched` (`app/matched/index.tsx`)

- Files of its own: 21; phone storage: yes
- jeelive.ai (5): `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/summary`, `/my/misfire?`, `/series/all-india-jee/history?page={…}`
- This server (1): `/api/matched{…}`

## `/misfire/[id]` (`app/misfire/[id].tsx`)

- Files of its own: 15; phone storage: yes
- jeelive.ai (6): `/attempts/{…}/results?score_version=original`, `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/summary`, `/my/misfire?`, `/series/all-india-jee/history?page={…}`
- This server (0): none

## `/misfire` (`app/misfire/index.tsx`)

- Files of its own: 44; phone storage: yes
- jeelive.ai (11): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/auth/session`, `/choice/papers`, `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/mocks?page={…}`, `/my/misfire/summary`, `/my/misfire?`, `/my/tests?`, `/series/all-india-jee/history?page={…}`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/misfire/mock/[id]` (`app/misfire/mock/[id].tsx`)

- Files of its own: 42; phone storage: yes
- jeelive.ai (10): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/auth/session`, `/choice/papers`, `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/summary`, `/my/misfire?`, `/my/tests?`, `/series/all-india-jee/history?page={…}`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/misfire/mock/new` (`app/misfire/mock/new.tsx`)

- Files of its own: 37; phone storage: yes
- jeelive.ai (11): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/auth/session`, `/choice/papers`, `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/mocks?page={…}`, `/my/misfire/summary`, `/my/misfire?`, `/my/tests?`, `/series/all-india-jee/history?page={…}`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/misfire/solve` (`app/misfire/solve.tsx`)

- Files of its own: 17; phone storage: yes
- jeelive.ai (5): `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/summary`, `/my/misfire?`, `/series/all-india-jee/history?page={…}`
- This server (0): none

## `/offline` (`app/offline/index.tsx`)

- Files of its own: 21; phone storage: yes
- jeelive.ai (0): none
- This server (19): `/api/app/classes?v={…}`, `/api/rf/badla`, `/api/rf/bank/part?exam={…}&subject={…}&h={…}`, `/api/rf/bank?exam={…}`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/sessions/offline`, `/api/rf/sessions/{…}/complete`, `/api/rf/squads`

## `/offline/misfire/[id]` (`app/offline/misfire/[id].tsx`)

- Files of its own: 1; phone storage: no
- jeelive.ai (0): none
- This server (0): none

## `/offline/misfire` (`app/offline/misfire/index.tsx`)

- Files of its own: 36; phone storage: yes
- jeelive.ai (10): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/auth/session`, `/choice/papers`, `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/summary`, `/my/misfire?`, `/my/tests?`, `/series/all-india-jee/history?page={…}`
- This server (2): `/api/app/classes?v={…}`, `/api/choice{…}`

## `/offline/misfire/new` (`app/offline/misfire/new.tsx`)

- Files of its own: 1; phone storage: no
- jeelive.ai (0): none
- This server (0): none

## `/offline/rapid` (`app/offline/rapid.tsx`)

- Files of its own: 24; phone storage: yes
- jeelive.ai (0): none
- This server (18): `/api/rf/badla`, `/api/rf/bank/part?exam={…}&subject={…}&h={…}`, `/api/rf/bank?exam={…}`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/sessions/offline`, `/api/rf/sessions/{…}/complete`, `/api/rf/squads`

## `/offline/result` (`app/offline/result.tsx`)

- Files of its own: 17; phone storage: yes
- jeelive.ai (3): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/my/tests?`
- This server (0): none

## `/offline/results` (`app/offline/results.tsx`)

- Files of its own: 16; phone storage: yes
- jeelive.ai (3): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/my/tests?`
- This server (0): none

## `/performance` (`app/performance.tsx`)

- Files of its own: 2; phone storage: no
- jeelive.ai (0): none
- This server (0): none

## `/privacy` (`app/privacy.tsx`)

- Files of its own: 4; phone storage: yes
- jeelive.ai (0): none
- This server (0): none

## `/pyq` (`app/pyq.tsx`)

- Files of its own: 20; phone storage: yes
- jeelive.ai (3): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/my/tests?`
- This server (0): none

## `/rapid/challenge` (`app/rapid/challenge.tsx`)

- Files of its own: 16; phone storage: yes
- jeelive.ai (0): none
- This server (16): `/api/app/classes?v={…}`, `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/catalog?exam=JEE`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rapid/cup/[cid]` (`app/rapid/cup/[cid].tsx`)

- Files of its own: 19; phone storage: yes
- jeelive.ai (0): none
- This server (16): `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/cups/{…}`, `/api/rf/cups/{…}/{…}`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rapid/cup` (`app/rapid/cup/index.tsx`)

- Files of its own: 18; phone storage: yes
- jeelive.ai (0): none
- This server (19): `/api/app/classes?v={…}`, `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/catalog?exam=JEE`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/cups/watch`, `/api/rf/cups/{…}/join`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rapid/cup/night` (`app/rapid/cup/night.tsx`)

- Files of its own: 14; phone storage: yes
- jeelive.ai (0): none
- This server (16): `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/cups/night/{…}`, `/api/rf/cups/watch`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rapid/daily-styles` (`app/rapid/daily-styles.tsx`)

- Files of its own: 17; phone storage: yes
- jeelive.ai (0): none
- This server (17): `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/daily/board?exam=JEE`, `/api/rf/daily/misses?exam=JEE&day={…}`, `/api/rf/daily?exam=JEE`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rapid/daily` (`app/rapid/daily.tsx`)

- Files of its own: 28; phone storage: yes
- jeelive.ai (0): none
- This server (20): `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/daily/answer`, `/api/rf/daily/board?exam=JEE`, `/api/rf/daily/finish`, `/api/rf/daily/misses?exam=JEE&day={…}`, `/api/rf/daily/start`, `/api/rf/daily?exam=JEE`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rapid/duel` (`app/rapid/duel.tsx`)

- Files of its own: 29; phone storage: yes
- jeelive.ai (0): none
- This server (23): `/api/app/classes?v={…}`, `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/catalog?exam=JEE`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels`, `/api/rf/duels/live`, `/api/rf/duels/{…}`, `/api/rf/duels/{…}/answer`, `/api/rf/duels/{…}/bot`, `/api/rf/duels/{…}/cancel`, `/api/rf/duels/{…}/forfeit`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/players/{…}/h2h`, `/api/rf/squads`

## `/rapid/gang/[gid]` (`app/rapid/gang/[gid].tsx`)

- Files of its own: 13; phone storage: yes
- jeelive.ai (0): none
- This server (21): `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/g/{…}/{…}`, `/api/rf/gangs`, `/api/rf/gangs/search?q={…}`, `/api/rf/gangs/{…}`, `/api/rf/gangs/{…}/leave`, `/api/rf/gangs/{…}/members`, `/api/rf/gangs/{…}/members/{…}`, `/api/rf/gangs/{…}/report`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rapid/gang/new` (`app/rapid/gang/new.tsx`)

- Files of its own: 13; phone storage: yes
- jeelive.ai (0): none
- This server (15): `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/gangs/{…}`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rapid/player/[pid]` (`app/rapid/player/[pid].tsx`)

- Files of its own: 26; phone storage: yes
- jeelive.ai (0): none
- This server (23): `/api/app/classes?v={…}`, `/api/rf/art/squad{…}_{…}{…}.webp`, `/api/rf/badla`, `/api/rf/blocks`, `/api/rf/blocks/{…}`, `/api/rf/c/{…}`, `/api/rf/catalog?exam=JEE`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/friends/{…}`, `/api/rf/gangs`, `/api/rf/gangs/{…}/members`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/players/{…}`, `/api/rf/players/{…}/h2h`, `/api/rf/squads`

## `/rapid/room/[cid]` (`app/rapid/room/[cid].tsx`)

- Files of its own: 13; phone storage: yes
- jeelive.ai (0): none
- This server (15): `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rapid/session` (`app/rapid/session.tsx`)

- Files of its own: 24; phone storage: yes
- jeelive.ai (0): none
- This server (20): `/api/rf/badla`, `/api/rf/bank/part?exam={…}&subject={…}&h={…}`, `/api/rf/bank?exam={…}`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/sessions`, `/api/rf/sessions/offline`, `/api/rf/sessions/{…}`, `/api/rf/sessions/{…}/complete`, `/api/rf/squads`

## `/rapid/squads` (`app/rapid/squads.tsx`)

- Files of its own: 19; phone storage: yes
- jeelive.ai (0): none
- This server (16): `/api/rf/art/squad{…}_{…}{…}.webp`, `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`, `/api/rf/squads/{…}`

## `/rapid/vault` (`app/rapid/vault.tsx`)

- Files of its own: 13; phone storage: yes
- jeelive.ai (0): none
- This server (14): `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/rapid/watch/[did]` (`app/rapid/watch/[did].tsx`)

- Files of its own: 14; phone storage: yes
- jeelive.ai (0): none
- This server (15): `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/challenges/{…}/{…}`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/duels/{…}/watch`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/result/[id]` (`app/result/[id].tsx`)

- Files of its own: 104; phone storage: yes
- jeelive.ai (25): `/attempts/{…}/ai-solutions`, `/attempts/{…}/analysis/report.pdf{…}`, `/attempts/{…}/analysis/share.png`, `/attempts/{…}/analysis?{…}`, `/attempts/{…}/learnings`, `/attempts/{…}/questions/{…}/report-wrong`, `/attempts/{…}/questions/{…}/solution-open`, `/attempts/{…}/results?score_version=original`, `/attempts/{…}/retry`, `/attempts/{…}/reviews/{…}`, `/attempts/{…}/timeline`, `/auth/session`, `/choice/papers`, `/exam-navigation/{…}/history?kind={…}&page={…}`, `/jobs/`, `/jobs/{…}/retry`, `/my/chapters`, `/my/misfire/mocks?page={…}`, `/my/misfire/summary`, `/my/misfire?`, `/my/sets/{…}`, `/my/tests?`, `/series/all-india-jee/history?page={…}`, `/test-pass/aits`, `/test-pass/aits/{…}`
- This server (31): `/api/app/classes?v={…}`, `/api/choice{…}`, `/api/j/{…}`, `/api/matched{…}`, `/api/rank{…}`, `/api/rf/art/dream_cheer.m4a`, `/api/rf/art/squad{…}_{…}{…}.webp`, `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/dream`, `/api/rf/dream/cheered`, `/api/rf/dream/dreams`, `/api/rf/dream/mocks`, `/api/rf/dream/mocks/{…}`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/mission/me`, `/api/rf/name`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`, `/api/shift/home`, `/api/shift/paper/{…}`, `/api/shift{…}`, `/api/tags/paper/{…}`

## `/score200/[track]` (`app/score200/[track].tsx`)

- Files of its own: 25; phone storage: yes
- jeelive.ai (5): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/auth/session`, `/my/tests?`, `/score200/{…}/weightage`
- This server (1): `/api/score200/{…}`

## `/score200` (`app/score200/index.tsx`)

- Files of its own: 12; phone storage: yes
- jeelive.ai (2): `/auth/session`, `/score200/{…}/weightage`
- This server (2): `/api/app/classes?v={…}`, `/api/score200/{…}`

## `/series-analysis` (`app/series-analysis.tsx`)

- Files of its own: 4; phone storage: yes
- jeelive.ai (4): `/series/all-india-jee`, `/series/all-india-jee/history?page=1`, `/series/all-india-jee/history?page={…}`, `/series/all-india-jee/streak`
- This server (0): none

## `/series-leaderboard` (`app/series-leaderboard.tsx`)

- Files of its own: 10; phone storage: yes
- jeelive.ai (4): `/series/all-india-jee`, `/series/all-india-jee/history?page=1`, `/series/all-india-jee/history?page={…}`, `/series/all-india-jee/streak`
- This server (1): `/api/rf/name`

## `/series-share` (`app/series-share.tsx`)

- Files of its own: 14; phone storage: yes
- jeelive.ai (4): `/series/all-india-jee`, `/series/all-india-jee/history?page=1`, `/series/all-india-jee/history?page={…}`, `/series/all-india-jee/streak`
- This server (16): `/api/j/{…}`, `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/mission/me`, `/api/rf/name`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`

## `/set/[id]` (`app/set/[id].tsx`)

- Files of its own: 20; phone storage: yes
- jeelive.ai (8): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/my/tests/saved/{…}`, `/my/tests?`, `/my/tests?tab=progress&page=1&per_page=100`, `/sets/{…}/start`, `/test-pass/aits`, `/test-pass/aits/{…}`
- This server (0): none

## `/shift` (`app/shift/index.tsx`)

- Files of its own: 30; phone storage: yes
- jeelive.ai (9): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/auth/session`, `/exam-navigation/{…}/history?kind={…}&page={…}`, `/my/chapters`, `/my/misfire/summary`, `/my/misfire?`, `/my/tests?`, `/series/all-india-jee/history?page={…}`
- This server (4): `/api/matched{…}`, `/api/shift/home`, `/api/shift{…}`, `/api/tags/paper/{…}`

## `/stories/[id]` (`app/stories/[id].tsx`)

- Files of its own: 46; phone storage: yes
- jeelive.ai (5): `/attempts/{…}/ai-solutions`, `/attempts/{…}/results?score_version=original`, `/auth/session`, `/my/tests?`, `/score200/{…}/weightage`
- This server (18): `/api/app/classes?v={…}`, `/api/app/stories`, `/api/app/stories/art/{…}?v={…}`, `/api/app/stories/tap`, `/api/rf/badla`, `/api/rf/c/{…}`, `/api/rf/challenges`, `/api/rf/cups/champions`, `/api/rf/cups/night`, `/api/rf/duels/live`, `/api/rf/feed`, `/api/rf/friends`, `/api/rf/friends/code`, `/api/rf/gangs`, `/api/rf/inbox`, `/api/rf/notices/{…}/dismiss`, `/api/rf/squads`, `/api/score200/{…}`

## `/test-pass` (`app/test-pass.tsx`)

- Files of its own: 4; phone storage: yes
- jeelive.ai (2): `/test-pass/aits`, `/test-pass/aits/{…}`
- This server (0): none
