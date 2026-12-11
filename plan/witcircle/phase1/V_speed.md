# V. Speed today on a slow phone (10 Dec 2026 19:03)

The slow-phone profile is Lighthouse's mobile profile: the processor 4 times slower (Chrome's own throttling) and every
call to the servers 150 ms later (added in the browser). Three runs, each in a fresh browser; the JS bundle comes from the
browser's cache after the first run's first load, as an installed app has it on the phone.
  start-up     the sign-in screen drawn after opening the app (signed out)
  Home ready   Home drawn after "Sign in", and its Stories row drawn
  arena open   the Quiz lobby drawn after tapping the Quiz key
  Rank answer  the Rank card drawn after "Show" with 187 marks
The web preview runs a development build, slower than a store build: compare only with this same script's later runs.
TEST account only; writes other than signing in are answered in the browser (as in tools/shots.py).

| Moment | Median | Fastest | Slowest | Runs (s) |
| --- | ---: | ---: | ---: | --- |
| start-up | 2.03 s | 2.00 s | 2.15 s | 2.00, 2.03, 2.15 |
| Home ready | 2.36 s | 2.35 s | 3.04 s | 3.04, 2.36, 2.35 |
| Home's Stories row | 2.52 s | 2.49 s | 3.18 s | 3.18, 2.52, 2.49 |
| arena open | 5.07 s | 4.75 s | 5.45 s | 4.75, 5.45, 5.07 |
| Rank answer | 1.21 s | 1.11 s | 1.23 s | 1.11, 1.23, 1.21 |

Measured on 10 Dec 2026 with Witcircle part 1 loaded (its only change on these moments: two short headers on our own calls), the same code students see today otherwise.
