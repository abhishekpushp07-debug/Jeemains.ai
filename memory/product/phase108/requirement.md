# Phase 108: L2 Colleges show names only (no logo or monogram boxes)

Version: phase-108 (26 Dec 2026). Owner: "remove logo place of college just keep the name as we dont have logo and putting them will increase the app size."

## Goal
Every college surface leads with the college **name** in clean type. The generated monogram/gradient "cover" boxes and photo slots are gone (their code is kept behind a flag). No logo or photo is ever bundled or fetched. Lists stay at 0 blanks and the app gets lighter.

## Facts (26 Dec, from the code)
- `src/colleges/parts.tsx:33` defines `monogram()`, and `:42` defines `Cover`. `Cover` shows a photo when `hero`/`hero_thumb` exists, otherwise a gradient with the monogram. Mongo `colleges` has 518 docs, and **0** have hero/hero_thumb, so every cover is a monogram.
- Uses:
  - `src/colleges/CollegePage.tsx:64` college hero (mono 48; medical uses `monoTop`);
  - `src/colleges/CollegesHome.tsx:144` Dream card (mono 56), `:162` list row thumb (`colleges-row-<id>-cover`), `:187` Top card (mono 36);
  - `src/home/StoriesRow.tsx:138` Home Dream bubble, which uses `Photo` with `c.hero` and so shows a plain disc when there is no photo;
  - `src/colleges/api.ts:192` builds `hero` from `r.hero_thumb`.
- Compare, `src/jl/rank/*` and `src/colleges/medical/*` were not found using `Cover`. Check them by eye for any picture slot.
- The Colleges list has fixed row heights (0 blanks, ~57 fps at 4× in Phase 105/106).

## Functional requirements
- REQ-10801 [always] The system shall show no logo, monogram, gradient cover or photo slot for any college on any screen: Colleges list, Top cards, Dream card, college page (engineering and medical), Compare, search, shortlist/favourites, Rank result cards, share cards and the Home Dream bubble.
- REQ-10802 [always] The system shall show each college as a typographic glass row or card: name (up to 2 lines), city · state, a type chip, then the existing figures (cut-offs, fees, rank, etc.) as today (interpreted).
- REQ-10803 [always] The system shall show the college page hero as a typographic hero (large name, type, city · state) with the existing chips and actions.
- REQ-10804 [state] While a dream college is chosen, the system shall show the Home Dream bubble with the 3D target art and the college's short name in its label, never a plain disc (interpreted).
- REQ-10805 [always] The system shall make no college image requests and ship no college image assets; list payloads drop the unused hero/hero_thumb/preview fields behind a versioned flag (older app builds keep working).
- REQ-10806 [always] The system shall keep the cover/photo code behind a flag (off), with nothing deleted.
- REQ-10807 [always] The system shall keep Colleges at 0 blank rows and ≥ 57 fps on flings at 4× CPU, and no screen outside the college surfaces shall change (pixel compare 0).

## Quality requirements
```
Q-10801  Tag: Light.Payload
         Scale: KB of the Colleges list payload (JEE and NEET), gz
         Meter: curl before/after
         Must: ≤ before
         Plan: −10 % or better
Q-10802  Tag: Smooth.Colleges
         Scale: blank rows over 100 ms across 8 flings, and the fps, at 4× CPU
         Meter: the phase105/106 fling meter
         Must: 0 blanks, ≥ 57 fps
         Plan: 0 blanks, ≥ 59 fps
Q-10803  Tag: Look.NameFirst
         Scale: owner verdict on shots (list, Top, Dream card, page hero engineering + medical, Home Dream bubble; light + dark; 412×915)
         Meter: human
         Must: clean, aligned, no empty slot where a box used to be; long names wrap to 2 lines with an ellipsis
         Plan: looks more premium than before
```
