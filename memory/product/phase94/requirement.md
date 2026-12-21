# Phase 94 (W5) part A: Match setup flow (subject → chapters → level)

Version: phase-94a. Delivers part of F-55. Product context: [overview](../overview.md) and the master design [PLAN](../witdrop/PLAN.md) (§4 levels, §5 look, W5 pockets 1–5, 18–23). Part B (production board, results, Elo update) follows once W1–W4 are proven.

## Goal
A beautiful, light setup flow for Match, built behind a flag, that students can't reach yet.

## Facts
- Exam comes from `usePrefs().exam` ("JEE" | "NEET"). NEET Biology chapters are grouped Botany/Zoology in `backend/data/syllabus/neet.json`, and the client already uses those groups in SubjectScreen.
- Chapter lists come from the existing syllabus/catalog the app already loads (witcards syllabus caches); there's no new backend this pocket.
- Glass primitives: src/glass/Glass.tsx (GlassCard, GlassSurface, GlassPill) and src/glass/liquid/* (LiquidMaterial, Specular, useLiquidPress, DomeLens, LiquidOrb).

## Functional requirements
- REQ-9401 [always] The system shall add routes under `app/match/` (setup = `app/match/index.tsx`), reachable only when `EXPO_PUBLIC_DEV_ROUTES=1` or the flag `match.enabled` is on (off by default), so students can't reach it.
- REQ-9402 [event] When the setup opens with `?subject=<id>`, the system shall preselect that subject.
- REQ-9403 [always] The system shall show the exam's subjects as glass chips with multi-select: JEE = Physics, Chemistry, Maths; NEET = Physics, Chemistry, Botany, Zoology.
- REQ-9404 [always] The system shall show the chapters of the selected subjects, grouped by subject and then Class 11 / Class 12, each with a check and the remembered level badge ("L 37", or "New").
- REQ-9405 [always] The system shall offer Select all / Clear per subject and overall.
- REQ-9406 [always] The system shall show a level picker as a glass droplet slider from 1 to 100, with −/+ steps and a tier label (Basics 1–20, Core 21–40, Exam 41–60, Advanced 61–80, Elite 81–100).
- REQ-9407 [event] When exactly one chapter is selected, the system shall default the level to its remembered level, or 1 if new.
- REQ-9408 [event] When several chapters are selected, the system shall default the level to the lowest remembered level and say so in one short line.
- REQ-9409 [always] The system shall keep the Play button disabled until at least 1 chapter is selected.
- REQ-9410 [event] When Play is tapped, the system shall navigate to `app/match/play` with {exam, subjects, chapter_ids, level}. That screen shows the existing lab board placeholder.
- REQ-9411 [always] The system shall store remembered levels through one module `src/match/state/levels.ts` (get/set per chapter, local storage key `match.levels.v1`), with a server sync seam for later.
- REQ-9412 [always] The system shall use Liquid Glass styling consistent with Home in dark and light, with no per-item BlurView in long lists, and keep 60 fps scrolling with 30+ chapters.
- REQ-9413 [always] The system shall include testIDs: `match-setup`, `match-subject-<id>`, `match-chapter-<id>`, `match-select-all`, `match-level`, `match-play`.
- REQ-9414 [always] The system shall leave Home, Stories rings, Chapter Stories, the Important deck, Rapid Fire, Rank, Colleges and the lab unchanged, with no new runtime library.

## Quality
```
Q-9401 Tag: Look.Premium   Meter: orchestrator screenshot review, dark + light, 340/390/430   Must: matches Home glass quality
Q-9402 Tag: Perf.Scroll    Meter: trace scrolling 40 chapters, prod web 390×844              Must: ≤2 dropped frames
Q-9403 Tag: A11y           Meter: labels/roles on chips, checks and slider                    Must: every control labelled
```
