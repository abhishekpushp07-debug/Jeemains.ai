# Phase 94a report: Match setup flow (UI only, behind a flag)

## What was built (REQ-9401–9414)

### Routes and gate
- **Routes:**
  - `app/match/index.tsx` (setup).
  - `app/match/play.tsx`, a placeholder showing the received params and the lab's empty 5×5 board. The board is the read-only `Board` from `src/match/ui/Board`.
- **Gate (REQ-9401):** `src/match/ui/setup/gate.tsx`.
  - The routes open when `DEV_ROUTES` is on. That is the `/design-lab` gate: `__DEV__ && EXPO_PUBLIC_DEV_ROUTES === "1"`, never true in a production build.
  - They also open when the stored flag `match.enabled` is true or "1". It is off by default.
  - Anything else gets `<Redirect href="/" />`.
  - The flag is a local storage key for now. A remote flag can feed the same key later.

### Setup (`src/match/ui/setup/MatchSetup.tsx`)
- **Look:** Home's opaque luminous backdrop (`Screen opaque`), a display title and a lead line.
- **Subject chips (REQ-9403):** glass chips that are small Home tiles (`SubjectChips.tsx`).
  - Each has its LiquidOrb (living while chosen, still and dimmed otherwise), the name and a check. Several can be on at once.
  - JEE: Physics, Chemistry, Maths. NEET: Physics, Chemistry, Botany, Zoology.
  - Botany and Zoology are the syllabus's own Biology groups (`subjectChapters`, the same as SubjectScreen).
- **`?subject=` (REQ-9402):** preselects the subjects it names, comma-separated. `mathematics` means Maths, and `biology` means Botany + Zoology. Without it, the exam's first subject is selected.
- **Chapters (REQ-9404):** `ChapterList.tsx`.
  - Grouped by subject, then CLASS 11 / CLASS 12. Each class is **one** glass card with light rows inside, not a card per row, and nothing blurs.
  - Each row has a check, the name and the remembered level badge: "L 37", or "New".
- **Select all / Clear (REQ-9405):** per subject (`match-select-all-<id>`, `match-clear-<id>`) and overall (`match-select-all`, `match-clear-all`). A count shows above, e.g. "3 of 50 chapters".
  - Deselecting a subject also drops its chapters from the selection.
- **Level dock (REQ-9406–9409):** `LevelDock.tsx` + `LevelSlider.tsx`.
  - It is the screen's one live-blur glass surface, floating like the tab bar.
  - It shows "LEVEL", the number, the tier pill and −/+ steps of 44 pt.
  - The droplet slider runs 1–100, with a glass groove, a liquid fill in the quiet accent and a DropletLens thumb. You drag or tap, on the UI thread; the value reaches JS only when it changes.
  - Tick marks sit at the tier edges, with the five tier names under their own fifth of the groove: Basics 1–20, Core 21–40, Exam 41–60, Advanced 61–80, Elite 81–100.
- **Default level:**
  - One chapter: its remembered level, or 1 if new.
  - Several: the lowest of them (a new chapter counts as 1), with one line, "Starting from your lowest level: L 12 in Units and Measurement".
- **Play:** disabled until a chapter is picked ("Pick a chapter to play"). Then "Play N chapters" opens `/match/play?exam&subjects&chapter_ids&level`, with chapters in syllabus order.

### Levels (`src/match/state/levels.ts`, REQ-9411)
- **Storage:** `match.levels.v1` = `{ [chapter_id]: { level, at } }`.
- **API:** `getLevel`, `setLevel`, `loadLevels`, `useLevels` (an external store), `clampLevel`.
- **Server seam:** `setLevelSync({ pull, push })`. Every `setLevel` pushes, and `syncLevels()` merges both sides (the newer `at` wins per chapter). No server is called today.

### Other requirements
- **testIDs (REQ-9413):** `match-setup`, `match-subject-<id>`, `match-chapter-<id>`, `match-select-all`, `match-level`, `match-play`. Also `match-level-value`/`-tier`/`-note`/`-minus`/`-plus`, `match-section-<id>[-count]`, `match-clear-*`, and on the play screen `match-play-screen`/`-exam`/`-subjects`/`-chapters`/`-level`.
- **A11y (Q-9403):**
  - Chips and rows: `checkbox` with `aria-checked`. Rows are labelled "Laws of Motion, level 37" or "…, new".
  - Slider: an adjustable control (web: `role=slider`, `aria-valuenow=65`, `aria-valuetext="65, Advanced"`, label "Level"), with increment/decrement actions.
  - Every button is labelled, Play included (`aria-disabled` while off).

## Journeys (`tools/setup_shots.mjs` → `setup_checks_*.json`, dev preview, 390×844)
- **JRN-9401:** `/match?subject=physics` opens with Physics checked and Chemistry not. Class 11 and Class 12 groups show, with badges "L 12 / New / L 58 / L 37" from the seed, and the rest "New". Play is disabled.
- **JRN-9402:** with Chemistry on, Physics → Select all, then Chemistry → Clear: "29 of 29" and "0 of 21", and Play is enabled.
- **JRN-9403:** Laws of Motion (seeded 37) → level 37, "Your level in Laws of Motion". Adding Units and Measurement (12) → level 12, "Starting from your lowest level: L 12 in Units and Measurement".
- **JRN-9404:** a mouse drag on the slider lands on 63, then + twice gives **65, "Advanced"**.
- **JRN-9405:** Play opens `/match/play?exam=JEE&subjects=physics,chemistry&chapter_ids=…&level=65`. It shows JEE, "Physics, Chemistry", "65 · Advanced", the 3 chapter names and the board.
- **JRN-9406:** NEET shows Physics, Chemistry, Botany, Zoology.
  - Botany: 17 chapters (The Living World, Biological Classification, Plant Kingdom…).
  - Zoology: 15 chapters (Animal Kingdom, Structural Organisation in Animals, Biomolecules…).
  - These are the syllabus's own groups.
- **JRN-9407 (production build, `expo export`, served locally):**
  - `/match`, `/match?subject=physics`, `/match/play?…` and `/design-lab` all end on `/home`, with Home rendered and no Match screen (`prod_checks.json`, `shots/prod_match_unreachable.png`).
  - Nothing outside `app/match/*`, `src/match/ui/setup/*` and `src/match/state/levels.ts` was changed.
- **Layout:** nothing overflows the screen at 340, 390 or 430 in either look.

## Scroll trace (Q-9402)
- **Setup:** production web build, 390×844, dark, with the flag on (stored `match.enabled`).
- **Load:** Physics + Chemistry with all **50** chapters selected, so 50 rows with badges and checks.
- **Scroll:** 60 wheel steps down to the end (scrollTop 2679 of 2679), then 60 back to the top (0). 3 runs.

| Run | Frames | Dropped | Longest frame | Frames over 25 ms |
|---|---|---|---|---|
| 1 | 390 | **0** | 17 ms | 0 |
| 2 | 389 | **0** | 17 ms | 0 |
| 3 | 388 | **0** | 17 ms | 0 |

- This is desktop Chromium without CPU throttling. A low-end phone is not measured.

## Screenshots (`shots/`)
- **JEE setup sizes:** `setup_jee_{dark,light}_{340,390,430}.png`.
- **NEET:** `setup_neet_{dark,light}_390.png`.
- **Multi-chapter, lowest-level line:** `multi_lowest_level_{dark,light}.png`.
- **Slider at 65:** `slider_65_advanced_dark.png`.
- **Play placeholder:** `play_placeholder_{dark,light}.png`.
- **Production:** `prod_match_unreachable.png` (production /match → Home) and `prod_flag_on_50_chapters.png`.

## Files (all new; nothing else changed)
- `app/match/index.tsx`, `app/match/play.tsx`
- `src/match/state/levels.ts`
- `src/match/ui/setup/`: `gate.tsx`, `subjects.ts`, `SubjectChips.tsx`, `ChapterList.tsx`, `LevelSlider.tsx`, `LevelDock.tsx`, `MatchSetup.tsx`, `PlayPlaceholder.tsx`
- **Not touched:** mobile_dev's `src/match/engine/*`, `src/match/ui/{Board,Tile,MatchLab}.tsx`, `src/match/tilefit.ts`, `/match-lab` and `backend/features/match`. Board and TILE are only imported, read-only.
- **No** backend, supervisor or content-lane changes. No new libraries.
- **Checks:** `tsc --noEmit` reports 0 errors, and ESLint is clean on `app/match`, `src/match/ui/setup` and `src/match/state`.

## Notes / open
- **Default level:** a new chapter in a multi-selection counts as level 1. So {new, L 37} starts at 1, explained as "… is new (L 1)".
- **Without `?subject=`,** the exam's first subject is preselected (convenience).
- **The play placeholder depends on mobile_dev's `Board` props:** (w, h, tiles, splashes, reduce, onSwipe, setScroll, surface). If they change, this one call needs updating.
- **The dock takes about 220 pt:** at 340×720, roughly 7 rows show above it. The list scrolls under the translucent dock.
- **Not verified:** a real phone (native gesture feel of the slider, TalkBack/VoiceOver actions).
