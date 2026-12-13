# Phase 34c report: Colour life (a whisper inside glass)

Following the owner's refinement, colour is a faint tint inside the glass plus thin strokes, icons and small markers. There are no solid colour blocks, never more than one tint per surface, and nothing neon. Layout, data and behaviour are unchanged.

## What changed
**Hues** (`src/theme.ts` → `hues`, `innerWash`, `pearl`)
- Each hue has three parts: **stroke** (for rings, markers, icons and rims; never text), **ink** and **wash** (the glass tint, alpha 0.07–0.10).
- Ink in light is a deep tint of the hue, ≥ 4.5:1 on the pearl glass. In Royal Navy the ink is white, and colour stays on strokes, markers and fills.
- Light strokes: teal #2BB5A8, coral #EE7070, pink #EE8DB2, sky #46A3E0, violet #8F74DA, amber #D9982A, green #22B573, rose #E07595, indigo #6275DA, cyan #3BB7CC.
- Navy strokes are pastel versions of these (e.g. green #6FE0A8, coral #FF9C9C).

**Helpers** (`src/tint/tint.tsx`)
- `InnerWash` is the inner screens' light-teal base.
  - Light: pale aqua #DDF5F1 → #ECFAF8 → clear, which lifts the page and never greys it.
  - Navy: a faint teal glow, #5CB8D0 at 0.12.
  - It adds the exam's faint corner glow: JEE pale coral, NEET pale pink over the teal.
- `useExamHue` gives JEE coral and NEET teal.
- `subjectHueKey` maps subjects to hues: Physics sky, Chemistry violet, Maths amber, Biology and Botany green, Zoology rose.
- `Marker` is a fine 2.5 pt rounded stroke, positioned absolutely, so nothing moves.

**Tinted glass** (`GlassCard tint`, opt-in only)
- A faint wash of the hue from the top-left corner.
- A gentle inner glow plus a luminous hairline rim of the hue, drawn as one layer.
- A **pearl sheen** along the top edge: white → blush → white.

**Where it shows**
- **Subject pages:**
  - Light-teal base.
  - The Class 11/12 tab's raised lens gets a hairline rim in the exam hue.
  - Each chapter row is glass tinted in its subject's hue, with a fine marker and a progress ring in that hue.
  - The Botany / Zoology eyebrow gets a dot in the hue (in the margin, so the label doesn't move); in light, the label text is the hue's deep ink.
- **Chapter page:**
  - Light-teal base, and the start card is tinted with the subject hue.
  - "Start Wit Cards" gets a soft exam-hue rim.
  - Subtopic numbers use the subject's deep ink in light.
- **Deck / Wit Card:**
  - Light-teal base, and the card is tinted with the subject hue.
  - The selected filter chip has its outline and label in the exam hue (deep ink in light).
  - Concept stays plain glass. I dropped its marker so the card carries less colour and costs no extra view.
  - Sections are barely tinted glass bands. Each band's fine marker is its own 2.5 pt left edge, and each has an icon:
    - **Exam shortcut:** green with ⚡ (the bolt icon, filled).
    - Exam insight: amber.
    - Common trap: coral.
  - The diagram plate gets a cyan wash and rim.
  - Negative margins take back each band's padding and hairline, so **no text moves**.
- **Favourites:** base, tinted chapter rows and tinted cards.
- **Me:** base, the profile card tinted with the exam hue, and exam-hue lens rims on the Look and Exam switches.
- **Sign-in / PIN screens** (AuthShell): base, plus a soft exam-hue rim on their primary buttons.
- **Battles:** base.
- **Not done: sheets and toasts.** The note toast and sheets are shared with Home, Rapid Fire and Rank, so tinting them would change those screens.
- Every new prop is opt-in (`wash`, `tint`, `accent`, ProgressRing `color`), so all other users of the shared components render exactly as before. Rapid Fire's `Page` (revision) has no wash.
- **Not touched:** Home, `src/jl/**`, Rank, Colleges and the backend. `git status` shows no file changed under those paths.

## Proof
- **Q-320 side-by-sides:** `shots/sbs_*.jpg` are 26 before/after pairs × 2 = 52 images. They cover JEE and NEET, light and navy, at 390 and 340.
  - JEE: Physics, Chemistry and Maths subject pages, a chapter, the deck, a Chemistry card, Me and sign-in.
  - NEET: Biology (Botany and Zoology), a chapter, the deck and a Physics card.
- **Q-321 contrast: 0 fails in 882 texts.** Each text element on every 34c screen (both exams and both looks, at both widths) was checked: its colour against the background pixels under it, with body ≥ 4.5:1 and large ≥ 3:1. The first draft's teal wash greyed the light backdrop and failed 24 texts, so the base became a pale aqua that lightens.
- **No layout change:** 224 text boxes compared before and after (JEE light 390 and NEET navy 340); **0 moved**, by more than 0.6 px in position or size.
- **Q-322 Home:** the pixel diff is **0** at 340 and 390, light and dark. Before and after were shot at the same minute, because the date line changed at midnight.
- **Q-323 speed** (production export, CPU 4×, two builds alternated in 4 rounds of 12): measured as pooled medians of 60 taps on each build.
  - **Subject page:** 426 → 409 ms (**−4.1 %**).
  - **Card first content:** 226.0 → 226.7 ms (**+0.3 %**).
  - The first draft was +8 % on the subject page. Three changes fixed it:
    - the tint now sits on the card's existing inner-light layer as a CSS gradient, with no extra views;
    - each band's marker is its own left edge;
    - the diagram wash is a background layer.
  - Run-to-run noise between identical builds is ±5 %.
- **Q-324 size:** app JS grew by **+4.5 KB** minified (+1.6 KB gzip), against a ≤ +10 KB limit.
- Backend: no changes.

**Backend suite (run alone):** 354 passed in 13 min 42 s.

## Refinement: the light inner backdrop is pearl-aqua (after root's review)
**The problem:** the light base read greyish-beige.
- On the web, expo-linear-gradient doesn't place start/end points exactly, so the coral corner glow spread over the whole page.
- The 0.7-alpha aqua also let the lavender backdrop show through, which greyed it.

**The fix:** `InnerWash` is now **one view** of exactly placed CSS gradients (`backgroundImage` on the web, `experimental_backgroundImage` natively):
- the base runs from luminous pearl-aqua #EAF8F7 down to pearl white #F7FBFC, laid nearly opaque (0.92–0.95);
- a faint iridescent lavender-pink sheen sits in the bottom-left corner, at 80% × 40%;
- the JEE coral / NEET pink glow is unchanged, now held to the top-right corner, at 75% × 45%.

Navy is unchanged in look; the same values are now drawn with the same single-view method.

**Light page pixels**, sampled at the left margin:
- before: (216,229,249) and (225,230,239);
- greyish draft: (243,240,241);
- now: **(235,247,248) at the top, (238,249,250) in the middle and (246,249,253) at the bottom** — brighter and clearer, never grey.

**Re-checked:**
- All light (and navy) side-by-sides re-shot: `shots/sbs_*`.
- Contrast: **0 fails in 882 texts**.
- Layout: **0 of 224** text boxes moved.
- Home pixel diff: **0** at 340 and 390, light and dark.
- Speed (production export, CPU 4×, pooled median of 60 per build):
  - subject page 419.5 → 410.8 ms (**−2.1 %**);
  - card 216.5 → 214.4 ms (**−1.0 %**).
- Size: **+4.6 KB** minified (+1.7 KB gzip).
