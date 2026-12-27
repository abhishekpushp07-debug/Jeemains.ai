# Phase 108 · L2 Colleges show names only — evidence (26 Dec 2026)

Flag: `COLLEGE_PHOTOS = false` in `frontend/src/colleges/parts.tsx`. All cover, monogram and photo code is kept behind it (set it to `true` to bring it back).

| REQ | Surface | Change |
|---|---|---|
| 10801 | Colleges list rows | Cover thumb removed. The row is name-first (name up to 2 lines, city · state, type tag). `minHeight 96` and `getItemLayout` are unchanged, so there are no jumps or blanks |
| 10801 | Top cards | The 156-pt photo box is replaced by a typographic glass panel: NIRF badge, big name (2 lines), place + type below. Card height is unchanged |
| 10801 | Dream card | No cover and no dark scrim. Text uses theme colours on the glass ring frame |
| 10802 | Engineering + Medical college page hero | Typographic hero: type eyebrow, large name, city · state, on the theme surface. No Cover, no gradient, no white-on-photo text |
| 10801 | College stories list thumbs | Photo thumbs replaced by the existing icon tile |
| 10804 | Home Dream bubble | With a chosen college: the 3D target art (BubbleFace) + label `Mera Dream / <short name>`. Fixes the plain-disc bug. Shot: `shots/home_dream_*.png` |
| 10801 | Compare, search, shortlist, Rank result cards, share cards | grep confirms no `<Cover>`/`<Photo>`/monogram on these, so nothing to remove |
| 10805 | Payload | `GET /api/colleges/index?v=2` drops `hero`, `hero_thumb`, `preview` from rows. It is a versioned flag with its own cache key; old builds keep `v=1`. The client asks for `v=2` while `COLLEGE_PHOTOS` is false |
| 10806 | Requests | **0 college image requests** (Playwright: list + 6 flings + college page, light/dark). The only images are the brand splash webp/png |
| 10807 | Perf | Fling (p105_fling): **0 blanks, ≥ 57.5 fps** at 4× CPU. Speed Score below |

## Payload before → after (preview DB)
| Endpoint | v1 raw / gzip | v2 raw / gzip |
|---|---|---|
| index engineering | 115.1 KB / 17.2 KB | 115.1 KB / 17.2 KB |
| index medical | 28.3 KB / 4.8 KB | 28.3 KB / 4.8 KB |

The preview DB has **0 of 424 rows** with hero fields (no college covers were ever released into this DB), so the saving here is 0 KB. In a production DB that has heroes, `v=2` strips about 120–200 B per row. **What actually saves bandwidth is 0 image downloads** (before: one cover per visible row/top card/hero).

## Pixel compare outside college surfaces (P106 final export vs this build, same guest, 412×915, reduce-motion)
- match 0/0, rank 0/0, subject/physics 0/0 (light/dark).
- quiz: 345 / 500 px, all inside the bbox (288–363, 286–314). That is the live-event countdown text (time-varying), not P108.

## Speed Score (p106_score.mjs, median of 3, 4× CPU, Fast 4G; same host and same hour)
| Build | Score | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 |
|---|---|---|---|---|---|---|---|---|---|
| P106 final (web_e10), re-measured today | **65** | 3556 | 2021 | 64 | 1211 | 52.8 | 245 | 17.0 | 88 |
| P108 only (web_g1) | 65 | 3545 | 2013 | 64 | 1236 | 52.4 | 241 | 16.9 | 88 |
| **P107 + P108 (web_g3)** | **67** | 3660 | 1813 | 72 | 1082 | 52.6 | 249 | 16.4 | 88 |
| points (g3) | | 67 | 67 | 91 | 55 | 72 | 60 | 22 | 100 |

The score did not drop (65 → 67 against the same-day baseline). Today's host is slower than on the day P106 recorded 75: the identical P106 build now scores 65.
Note: exports for scoring must be built with `EXPO_PUBLIC_BACKEND_URL=http://localhost:8215` (the harness origin). A build pointed at the remote preview (web_g2) also gave 65–68 but is not comparable.

## Shots (412×915)
`shots/colleges_{light,dark}.png`, `shots/college_page_{light,dark}.png`, `shots/home_dream_{light,dark}.png`

## Suites
Same run as Phase 107: 231 passed. The 1 failure is the known order flake (passes alone). Goldens pass. `tests/test_phase107.py` checks that v2 rows carry no hero fields.
