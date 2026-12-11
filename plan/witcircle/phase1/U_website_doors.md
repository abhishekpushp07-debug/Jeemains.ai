# U. Every door used on jeelive.ai (10 Dec 2026)

## From the app: 55 paths

The app asks `/api/jl<path>` on this server, which passes it to the website with the student's own session (`backend/jl_proxy.py`). Paths written in full in the code; a path built from a variable is not listed (its file is in pocket E).

| Website path | Files |
| --- | --- |
| `/attempts/` | `src/useAttempt.ts` |
| `/attempts/{…}/ai-solutions` | `app/result/[id].tsx`, `src/offline/papers.ts` |
| `/attempts/{…}/analysis` | `src/analysis/useAnalysis.ts` |
| `/attempts/{…}/analysis/report.pdf{…}` | `src/analysis/report.ts` |
| `/attempts/{…}/analysis/share.png` | `src/analysis/report.ts` |
| `/attempts/{…}/answers/{…}` | `src/useAttempt.ts` |
| `/attempts/{…}/begin` | `src/useAttempt.ts` |
| `/attempts/{…}/bonus` | `src/useAttempt.ts` |
| `/attempts/{…}/leaderboard` | `src/components/series/RankJourney.tsx` |
| `/attempts/{…}/learnings` | `src/analysis/Learnings.tsx` |
| `/attempts/{…}/questions/{…}/report-wrong` | `app/result/[id].tsx` |
| `/attempts/{…}/questions/{…}/solution-open` | `app/result/[id].tsx` |
| `/attempts/{…}/results` | `app/misfire/[id].tsx`, `src/misfire/mock/build.ts`, `src/offline/papers.ts` |
| `/attempts/{…}/retry` | `app/result/[id].tsx` |
| `/attempts/{…}/reviews/{…}` | `app/result/[id].tsx` |
| `/attempts/{…}/solution` | `src/solution/useSolution.ts`, `src/useAttempt.ts` |
| `/attempts/{…}/solution/close` | `src/solution/useSolution.ts` |
| `/attempts/{…}/solution/open` | `src/solution/useSolution.ts` |
| `/attempts/{…}/solution/{…}` | `src/solution/useSolution.ts` |
| `/attempts/{…}/status` | `src/useAttempt.ts` |
| `/attempts/{…}/submit` | `src/useAttempt.ts` |
| `/attempts/{…}/timeline` | `src/analysis/timeCapture.ts` |
| `/attempts/{…}/visit` | `src/useAttempt.ts` |
| `/auth/logout` | `src/auth.tsx` |
| `/auth/me` | `src/auth.tsx` |
| `/auth/pin` | `src/auth.tsx` |
| `/auth/session` | `src/auth.tsx`, `src/choice/api.ts`, `src/highchance/api.ts`, `src/offline/background.ts`, `src/score200/data.ts`, `src/shift/api.ts` |
| `/choice/papers` | `src/choice/api.ts` |
| `/exam-navigation/{…}/history` | `src/misfire/api.ts` |
| `/high-chance/chapters` | `src/highchance/cw/api.ts` |
| `/high-chance/chapterwise/open` | `src/highchance/cw/api.ts` |
| `/high-chance/chapterwise/papers` | `src/highchance/cw/api.ts` |
| `/high-chance/chapterwise/review` | `src/highchance/cw/api.ts` |
| `/high-chance/coverage` | `src/highchance/cw/api.ts` |
| `/high-chance/my-mocks` | `src/highchance/cw/api.ts` |
| `/high-chance/papers` | `src/highchance/api.ts` |
| `/jobs/` | `app/result/[id].tsx` |
| `/jobs/{…}/retry` | `app/result/[id].tsx` |
| `/my/chapters` | `src/misfire/api.ts` |
| `/my/misfire` | `src/misfire/api.ts` |
| `/my/misfire/mocks` | `src/misfire/web.ts` |
| `/my/misfire/summary` | `src/misfire/api.ts` |
| `/my/sets/{…}` | `src/dream/store.ts` |
| `/my/tests` | `app/(tabs)/index.tsx`, `app/(tabs)/tests.tsx`, `app/set/[id].tsx`, `src/dream/store.ts`, `src/offline/papers.ts` |
| `/my/tests/compare` | `app/(tabs)/tests.tsx` |
| `/my/tests/saved/` | `app/(tabs)/tests.tsx` |
| `/my/tests/saved/{…}` | `app/set/[id].tsx` |
| `/profile/display-name` | `src/components/series/NameSheet.tsx` |
| `/score200/{…}/weightage` | `src/score200/data.ts` |
| `/series/all-india-jee` | `src/series.ts` |
| `/series/all-india-jee/history` | `src/misfire/api.ts`, `src/series.ts` |
| `/series/all-india-jee/streak` | `src/series.ts` |
| `/sets/{…}/start` | `app/set/[id].tsx` |
| `/test-pass/aits` | `src/testpass/data.ts` |
| `/test-pass/aits/{…}` | `src/testpass/data.ts` |

## From this server: 8 paths

Calls this server makes to the website itself (relay key, `backend/jl_transport.py`).

| Website path | Modules |
| --- | --- |
| `/admin/students` | `owner_panel.py` |
| `/app-relay/phone-status` | `partner_share.py` |
| `/auth/login` | `owner_panel.py`, `pin_reset.py` |
| `/auth/logout` | `account_deletion.py` |
| `/auth/phone` | `account_deletion.py`, `partner_share.py` |
| `/auth/phone/signup` | `partner_share.py` |
| `/profile/display-name` | `partner_share.py` |
| `/{…}` | `account_deletion.py`, `choice.py`, `high_chance.py`, `matched.py`, `pin_reset.py`, `question_tags.py`, `score200.py`, `shift_papers.py` |
