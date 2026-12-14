# Phase 34c: Colour life for Wit Cards study screens (owner, 12 Dec 2026)

Owner: "All your wit cards, everything is very monotonous in colour. Do not do that. Home is done, but inside that, use the light teal colour. In JEE, use the light red colour. In NEET, use light teal colour and light pink colour. Use multiple colours wherever you can. Exam shortcuts should be shown in green or something… It shouldn't become so monotonous that it becomes boring."

## Scope (colour + small accents only; no layout, data or behaviour change)
In scope, in both light pearl and Royal Navy dark: subject pages (Class 11/12 tabs, chapter list, subtopics, favourites, filter chips, progress rings), chapter/deck screens, the Wit Card itself (`src/witcards/*`, all its sections: concept, formula, example, exam shortcut / trick, mistakes, PYQ, etc.), Favourites, Battles list/history, Me, sign-in/PIN, sheets and toasts. **Not touched:** Home (owner-passed, pixel-identical), Rapid Fire (`src/jl/**`), Rank, Colleges' photo surfaces (only their chips may adopt the exam tint), backend.

## Owner refinement (12 Dec 2026, later the same day) — overrides anything above that is louder
"Itna bhi colorful nahi kar dena. Sundar banao, elegant banao. Use the elegance, the water-like structure, the pearl-like structure, the lucidity, iPhone themes… make it glassy."
- Colour is a **whisper inside glass**, not paint: tinted frosted glass (iOS-style material), translucent pastel washes at low opacity, a pearl sheen (soft white-to-tint iridescent highlight along the top edge), and a water-like clarity (light refraction, gentle inner glow, hairline luminous rims).
- Exam and subject colours appear as **faint tints of the glass** and as thin strokes, icons and small markers. Never solid coloured blocks, never more than one tint per surface, never neon.
- The Wit Card sections get **barely tinted glass bands** (the same hues, very soft) with a fine coloured marker and icon; the exam shortcut keeps a clear but gentle **green** marker + ⚡ so it is findable.
- Overall feel: calm, lucid, luxurious, Apple-like. If in doubt, choose less colour and more glass.

## Colour system (CTO decisions)
- **Base inner tint: light teal** — inner screens get a soft teal wash over the existing backdrop (light: pale aqua-teal ≈ `#E6F7F5`→`#F4FBFB`; navy: a faint teal glow ≈ `#5CB8D0` at low alpha on the navy gradient).
- **Exam accent:** **JEE = light red / coral** (≈ `#F26B6B` / soft `#FDE8E8` fills); **NEET = light teal + light pink** (teal ≈ `#2BB5A8` / `#DDF5F2`, pink ≈ `#F28DB2` / `#FDE9F1`). Applied to headers, active tabs, chips, progress rings, primary buttons, section markers on cards.
- **Subject hues (multi-colour):** each subject keeps one distinct hue used for its chapter markers / rings / icons — Physics sky-blue, Chemistry violet, Maths amber, Biology / Botany green, Zoology rose — soft pastel fills, saturated strokes.
- **Wit Card section colours (each section its own soft colour band + icon):** Concept = teal, Formula = indigo, Example = sky, **Exam shortcut / trick = fresh green (≈ `#22B573`, fill `#E3F8EE`) with a ⚡ marker**, Common mistakes = soft coral/orange, PYQ = amber/gold, Memory hook = lavender, Diagram = cyan.
- Rules: text stays crisp and readable (light theme: deep tinted text, no shadows; navy: white text, colour only on fills/markers/strokes); contrast ≥ 4.5:1 for body; colours as soft fills + 1 strong accent, never neon; at most 1 bright accent per element.

## Quality
- Q-320 Owner look: lively, varied, premium, not monotonous (side-by-sides before/after, JEE and NEET, light and navy, 390 and 340).
- Q-321 Contrast fails: 0. Q-322 Home pixel diff: 0; Rapid Fire / Rank / Colleges photo surfaces: 0.
- Q-323 Speed: subject page and card first content within +1 % of before. Q-324 Size: ≤ +10 KB.
