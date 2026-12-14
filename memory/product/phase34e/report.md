# Phase 34e report: Water Glass (Lab D) on the real study screens

## What changed
- **Subject / chapter selection** (`SubjectScreen`): Lab D layout. The water-glass sheet (frosted water, refraction band, luminous top edge) is the sticky head and holds back, `EXAM · WIT CARDS`, the subject name, Favourites, the Class 11/12 switch, and the class's chapters / cards / seen with a progress bar. Under it, light pearl rows with hue markers, the first subtopics, and the counts.
  - JEE: the deep water-teal sheet with white text, as built in the lab.
  - NEET: the same structure, but a light baby-pink → light-teal water sheet with deep ink text (#1F3B5C) and a soft lift. The Botany / Zoology markers stay.
- **Insides** (chapter page with its subtopics, the Wit Cards deck, Favourites): `Page wash="water"`.
  - The header is a compact water-glass sheet (back, title, star as sheet buttons).
  - The page is pearl-aqua with a champagne-yellow hint (#FFF8DC) in the bottom corner. NEET adds its pink glow over the aqua.
  - The start card and favourite rows are water glass (teal water for JEE, pink water for NEET).
  - Chips are pearl glass. The chosen chip gets a water fill and the exam's ink; only colour and border change.
- **Wit Card**: water-card glass (frosted tint, refraction highlight, inner glow, luminous rim).
  - JEE: peach-apricot (#FFF1E6 base, #F6B98A rim).
  - NEET: blush-rose (#FFECEC base, #F3A3A3 rim).
  - The 34c bands (shortcut green ⚡, insight amber, trap coral) keep their hue, marker and icon. In light they sit on a pearl underlay so they read calm on the tint.
- **Navy**: the same structure. Sheets are luminous glass with white text; the tints appear only as glows and rims.

## Code reuse
The lab's D code moved into `src/tint/water.tsx`: `WaterSheet`, `WaterSwitch` (was DeepSwitch), `WaterBar` (was DeepBar), `SheetButton`, `WaterWash`, `WaterCardSkin` and `useWaterChip`. The lab's water tokens moved from `lab` into a real `water` block in `theme.ts`.
- `/design-lab` now imports these (Variant A/B/D and the page), so there is no duplicate.
- The lab's `subtopicLine` / `metaLine` now live in `SubjectScreen`.
- `/design-lab` stays. Its D-NEET sheet now shows the pink-teal water, because it uses the same component.

## Untouched
Home, Rapid Fire, Rank, Colleges, the Stories viewer and the backend have no code changes. `theme.ts` only gained the `water` tokens; the removed `lab.water*` keys were used only by the lab. Me, sign-in/PIN and Battles keep their 34c wash, since they are not in the 34e scope.

## Proof
- **Q-330, side-by-sides:** in `shots/sbs_{JEE,NEET}_{light,navy}_{390,340}.jpg` (8 sheets). Each sheet shows Lab D (34d shot), then the real Subject, Chapter, Wit Cards and Favourites screens (with a starred card).
- **Q-331, contrast:** 0 fails across 963 text elements. That covers 58 screens: JEE + NEET × light + navy × 390 + 340, across subject, chapter, deck, second deck, favourites and favourite card.
- **Cuts at 340:** 0 cut or overflowing texts across 13 screen checks (Physics, Chemistry, Maths and Biology in both classes, plus chapter, deck and favourites).
- **Q-332, pixel diff:** production exports before and after, at 390 and 340, light and dark.
  - **Zero diff:** Home, Rank, Colleges, Rapid Fire revision, Me, Battles and Mission all came out at 0 px.
  - **Rapid Fire lobby (`/quiz`) is not 0:** it differs by 471–979 px on a frozen clock.
  - **That difference is noise:** the same build against itself also differs by 50–851 px, from the live countdown and the trophy glow animation.
  - **Imports:** nothing on that screen imports a changed file.
- **Home diff:** 0 px at 340 and 390, light and dark, against the 34d Home shots.
- **Q-333, speed:** production export, CPU 4×, 6 alternating rounds × 12 runs.
  - Subject page 370.8 → 352.2 ms (−5.0 %).
  - Card 181.8 → 179.4 ms (−1.4 %).
  - Both are within +1 % and inside normal run noise.
  - Measurement gap: 3 of the 72 subject samples on the new build did not record (the timer's page-change watcher missed them). In a separate check, Home → Physics opened 15 of 15 times (0.65–1.0 s at CPU 4×).
- **Q-334, size:** the JS bundle is +2.3 KB (3,961,526 → 3,963,849 bytes), within +10 KB.
- **TypeScript and lint:** both clean.

## Owner pass: "a bit better, up to 30 %" (refinements on top of D)
D's structure and feel are unchanged. The refinements:
1. **Chapter rows**
   - A fine magazine numeral (01, 02…) on the left: Geist 400, 24 pt, tabular. It runs through the whole class, across the Botany and Zoology groups.
   - On the right, a small "10 cards" pill in a faint exam water tint (teal for JEE, pink for NEET).
   - Below the pill, the progress ring appears only once the student has started the chapter, plus the star if the chapter is starred.
   - "Soon" is now a subtle pearl pill (a faint frost in navy, so its text keeps contrast).
   - The row's accessibility label still reads "N subtopics · N Wit Cards / Soon". The `chapter-row-<id>-meta` testID now sits on the pill.
2. **Subtopic line:** one line in Geist 400 with the first subtopic, and the rest as a small "+N" pill. Long names end in an ellipsis on purpose.
3. **Water sheet:** a static caustic in one extra layer: a brighter thread inside the refraction band and a gentle ripple of two soft arcs under the top edge. There is no animation.
4. **Class switch:** the active pill gets a faint inner glow, teal for JEE and pink-left/teal-right for NEET. It only appears on a water sheet, so lab A and B are unchanged.
5. **Spacing:** the gap from the header sheet to the first row went from 10 to 16 pt (plus the body's 4). Row gaps are a consistent 12 pt inside and between groups.
- **Small fix:** the sheet's "N chapters · N cards · N seen" line now waits until chapters exist, so it never flashes "0 chapters".

## Proof after the refinements
These replace the earlier numbers.
- **Side-by-sides:** `shots/sbs_*` (8 sheets: Lab D, then the real Subject, Chapter, Wit Cards and Favourites). Also `shots/pair_{JEE,NEET}_{light,navy}_390.jpg`, which put Lab D and the real subject page side by side.
- **Contrast:** 0 fails across 1,170 text elements (60 screens).
  - **Earlier false fail:** one fail was a "+4" scrolled under the sticky sheet, which the scan sampled even though it can't be seen.
  - **Scan change:** the scan now skips text hidden by a scroll area.
- **Cuts at 340:** 0 cut texts across 13 screen checks. The single-line subtopic text is excluded because it is meant to end in an ellipsis.
- **Empty list (seen once):** one early 340 navy NEET subject shot caught the list empty. I couldn't repeat it in 27 retries: 16 of 16 on the production builds and 11 of 11 on the preview. The shot script now waits for the rows.
- **Home diff:** 0 px at 340 and 390, light and dark.
- **Untouched screens:** Rank, Colleges, Rapid Fire revision, Me, Battles and Mission are all 0 px (production builds, 390 and 340, light and dark).
  - **Rapid Fire lobby:** it still differs, at the same level as the same build compared against itself (countdown and glow animation).
- **Speed:** production builds, CPU 4×, 6 × 12 alternating runs.
  - Subject 389.2 → 384.1 ms (−1.3 %).
  - Card 187.9 → 176.9 ms (−5.9 %).
  - The timer missed 1 sample on the old build and 2 on the new one.
- **Size:** the bundle is +4.7 KB (3,961,526 → 3,966,207 B), within +10 KB.
- **TypeScript and lint:** both clean.
- **Backend:** no backend code changed in 34e.
  - **Full suite:** run alone, 354 of 355 passed. The one failure was `test_phase15::test_websocket_through_ingress`, whose WebSocket handshake through the external preview ingress timed out.
  - **Retries:** that test then passed 3 times in a row alone, in about 1.3 s each.
  - **Earlier run:** 355 of 355 passed after the first 34e pass.
- **Deploy fix:** done in between as commit `66853a41`, which contains only `package.json` and `yarn.lock`. No 34e work is committed.
