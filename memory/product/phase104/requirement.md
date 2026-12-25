# Phase 104: Formula, Dream target icon, the ∞ Match bubble and glass subject tabs

Version: phase-104 (owner requests of 23 Dec 2026, revised on 24 Dec 2026). Not built yet at the time of this revision.

## Goal
1. Keep the old Stories formula content reachable under the name **"Formula"**: a Formula row on every Wit Cards subject screen, and a ⭐ Formula bubble that comes **first** on Home.
2. Give Dream College its 3D arrow-in-target icon.
3. Replace the three JEE Match subject rings on Home with **one ∞ Match bubble**: a colourful infinity inside a glass circle that slowly rotates. Tapping it opens Match, where the subjects appear as **beautiful glass tabs, each in its own colour**, with that subject's chapters ready to select.
4. Turn the JEE Match portal ON in preview.

Owner words:
- 23 Dec: "witcard me important ke upar stories bna kr us content ko save kr do, whi jaise phle tha icon class 11th phy class 12th phy … Naam dena section ka formula." / "Dream college wale me ek star bna do coloured — naam likh do formula." / "Dream college should have a 3d icon as arrow on arrowboard."
- 24 Dec: "Sabse pehle, Dream College se bhi aage; Also match ka ek icon rakho colourful infinity in circle ka icon banao and infinity must rotate. Appealing lage. Click krne pr subjects ke beautiful glass different colours tabs dikhe with chapters available for selection."
- 24 Dec: "Dont ask me anything … use your brilliance to call the decisions." Root therefore made the CTO calls marked (interpreted).

## Facts (from the code, 24 Dec)
- `src/home/StoriesRow.tsx`: the row is `DreamRing` → (`MatchPortals` when JEE and the portal is not off, otherwise the story rings) → English/LR "Soon". The shine uses `slot={{ i, n }}` with `lead`.
- `src/match/ui/portal/PortalRings.tsx` `MatchPortals`: three JEE subject rings (band colours: Physics `#4F75F3/#17C6C2/#2B45CC`, Chemistry `#EE3FA2/#FF8C2E/#B25AEE`, Maths `#B25AEE/#A6D52F/#7E30CB`), the Soon / Resting / level badge, `schedulePrefetch`, and `<ResumePrompt where="home" />`.
- `src/match/ui/setup/MatchSetup.tsx` + `SubjectChips.tsx`: multi-select glass chips; then a `SubjectSection` per chosen subject (Class 11 / Class 12, Select all / Clear); `?subject=` and `?chapter=` deep links preselect; `LevelDock` with Play, Revise, Duel, Group.
- The only story viewer entry is `/stories/${id}` (modal `app/stories/[id].tsx`). With the JEE portal on, the JEE formula stories have no entry.
- Story backend: `GET /api/stories/rings?exam=`, `GET /api/stories/ring/{rid}`, `GET /api/stories/svg/{name}.svg`, seen state at `/api/stories/seen/me`. **Id mismatch:** the built-ins in `homeConfig.ts` look like `jee-physics-11`; the live data uses `jee-phy-11`. Use what `/api/stories/rings` returns.
- Wit Cards subject screen `src/witcards/SubjectScreen.tsx`: top row, then **ImportantTab** (about line 103), then the Class 11/12 switch.

## Art (root-generated in the owner-bubble style; never redraw, recolour or stretch; crop only)
| Use | URL |
|---|---|
| ⭐ Formula bubble (new bubble id `formula`) | `https://static.prod-images.emergentagent.com/jobs/e040b72a-f0e4-4d3b-bdb9-c67176298512/images/71a44e0b59d3f11e8c3a91532c11a096bb383605da1dd809829859087d4fb811.jpeg` |
| ∞ Match bubble, still (full art: sphere + infinity + MATCH pill) | `https://static.prod-images.emergentagent.com/jobs/e040b72a-f0e4-4d3b-bdb9-c67176298512/images/72da3e87de47fb82db083f028c3d4d69311c70dd0d071e081c956514709a6e22.jpeg` |
| ∞ Match bubble, empty sphere + MATCH pill (base layer for the spin) | `https://static.prod-images.emergentagent.com/jobs/e040b72a-f0e4-4d3b-bdb9-c67176298512/images/8cf875641ba3c548d921e483dd565f4633b5c4f44899f4928c42b84f6afbe25c.jpeg` |
| ∞ infinity alone on pure white (source for a transparent spin layer) | `https://static.prod-images.emergentagent.com/jobs/e040b72a-f0e4-4d3b-bdb9-c67176298512/images/632a847ba6e3ab82a169350abccbc981c665ef622a7b1379acec7e810ea84c62.jpeg` |
| 🎯 Dream College empty bubble (new bubble id `dream`) | `https://static.prod-images.emergentagent.com/jobs/85b19c14-2fc7-42c1-ba50-6c9a06467db9/images/3a1d35d9a6b8f94fc17d4d10eac415de7aea4bc83803342ca8bbc68cd89195c7.jpeg` (alternate, one-line swap: `…/2ea6bb79219903e08027613bd15396d8fdeb02544312d49123c28702854da469.jpeg`) |

## Functional requirements

### Formula on the subject screens
- REQ-10401 [always] The system shall show a **"Formula"** section on the Wit Cards subject screen, directly **above the Important tab**, for every subject that has story rings: JEE Physics, Chemistry and Maths, and NEET Physics, Chemistry, Botany and Zoology.
- REQ-10402 [always] The system shall show that subject's story rings in the Formula section, Class 11 then Class 12, each with the subject's owner bubble art, the existing gradient story ring and seen state, labelled "Class 11" and "Class 12".
- REQ-10403 [event] When a Formula ring is tapped, the system shall open the existing story viewer for that ring, with the same slides, formula images, seen tracking and chapter-story links as the old Home rings.
- REQ-10404 [state] While the NEET Biology subject screen is on Botany or Zoology, the system shall show the rings of the selected part (interpreted).
- REQ-10405 [unwanted] If a subject has no rings (English, LR) or its rings fail to load, then the system shall hide the Formula section while the rest of the screen keeps working.
- REQ-10420 [always] The system shall load the Formula section after the subject screen's first paint (interpreted).

### ⭐ Formula on Home
- REQ-10406 [always] The system shall show a ⭐ **"Formula"** bubble as the **first** item of the Home Stories row, before "+ Dream College", on JEE and NEET.
- REQ-10409 [always] The system shall draw the Formula bubble from the root-generated star art (bubble id `formula`), with the icon-kit filled star (gold→pink) as its placeholder and offline fallback, and the art swap must stay one line (interpreted: replaces the 23 Dec "icon kit only" line, so it matches Dream and Match).
- REQ-10407 [event] When the Home Formula bubble is tapped, the system shall open a **Formula screen** listing every story ring of the current exam grouped by subject (Physics Class 11, Physics Class 12, Chemistry Class 11 …), each with seen state and opening the story viewer.
- REQ-10421 [unwanted] If the rings fail to load on the Formula screen, then the system shall show the app's glass error card with a "Retry" button.

### 🎯 Dream College
- REQ-10411 [always] The system shall show the 3D arrow-in-target icon (bubble id `dream`) on the "+ Dream College" bubble in its empty state, on JEE and NEET.
- REQ-10422 [state] While a dream college is chosen, the system shall show that college's photo on the Dream bubble, as today.

### ∞ Match on Home
- REQ-10412 [state] While the JEE portal is on (or resting) and the exam is JEE, the system shall show **one ∞ "Match" bubble** right after Dream College, in place of the three Physics/Chemistry/Maths Match rings (interpreted: the three rings are hidden on Home; their code is kept).
- REQ-10423 [state] While the NEET portal is off, the system shall show no ∞ Match bubble on NEET Home, whose row stays Formula, Dream, then the 8 NEET story rings (interpreted).
- REQ-10413 [state] While Home is on screen and the app is in the foreground, the system shall slowly and continuously rotate the infinity inside the Match bubble (coin-style turn about the vertical axis, about 6 s per turn), with the glass sphere and the "MATCH" pill staying still (interpreted).
- REQ-10414 [state] While Home is off screen, the app is in the background, reduced motion is on, or the low-end tier is active, the system shall show the infinity still (the "still" art).
- REQ-10415 [event] When the ∞ Match bubble is tapped, the system shall open Match setup (`/match`).
- REQ-10424 [unwanted] If the portal is resting, then the system shall show the bubble in its calm grey resting look with the existing note "Match is resting — try again soon" on tap, exactly as the old portals did.
- REQ-10425 [always] The system shall keep the Home "Resume round" prompt, the Match pack prefetch and the deep links working with the ∞ bubble.
- REQ-10426 [always] The system shall show the ∞ bubble's level/New badge off the "MATCH" pill, or not at all (interpreted: fixes the W11 "New covers the pill" issue on Home).

### Match setup: glass subject tabs
- REQ-10416 [always] The system shall show the exam's subjects at the top of Match setup as large glass tabs, each in its own colour: Physics blue→teal, Chemistry pink→orange, Maths violet→lime (the old portal band colours); NEET adds Botany green and Zoology blue (interpreted).
- REQ-10417 [event] When a subject tab is tapped, the system shall show that subject's chapters grouped Class 11 / Class 12, ready to select, with the tab shown as active.
- REQ-10418 [always] The system shall keep chapters chosen under other tabs selected, and show each tab's chosen-chapter count on the tab (interpreted: keeps multi-subject play).
- REQ-10427 [event] When Match setup opens with `?subject=` or `?chapter=`, the system shall open that subject's tab with the chapter preselected; without them, the first subject's tab (interpreted).
- REQ-10428 [always] The system shall keep "Select all" and "Clear" for the active tab's chapters, the chapter count line, Coming-soon chapters, levels, Play, Revise, Duel, Group, History and the duel inbox unchanged.

### Portal and protection
- REQ-10410 [event] When Phase 104 is complete, the system shall have the **JEE Match portal ON in preview** through the real catalog flag (the preview release/portal CLI in `features/match/release.py`, not the dev override), with NEET OFF; production portal.json stays JEE ON / NEET OFF and gets this phase only after the owner's Deploy.
- REQ-10408 [always] The system shall leave the Match rules, engine, rewards, the Dream behaviour, the NEET story rings on Home, the Important tab, and all story data and seen state unchanged.

## Quality requirements
```
Q-10401  Tag: Reach.FormulaContent
         Scale: JEE + NEET story rings reachable with the JEE Match portal ON
         Meter: enumerate /api/stories/rings per exam, open each from the Formula screen and the subject screens
         Must: 100 % (JEE 6 of 6, NEET 8 of 8)
         Plan: 100 %
Q-10402  Tag: Speed.SubjectOpen
         Scale: ms subject-screen open at 6× CPU / Fast 4G, before vs after
         Meter: the phase102 harness, 3 runs
         Must: no regression > 50 ms; the Formula row never blocks first paint
         Plan: no regression
Q-10403  Tag: Look.Consistency
         Scale: owner verdict on screenshots
         Meter: human (shots: JEE Physics and NEET Botany subject screens, the Home row JEE and NEET, the Formula screen, Match setup tabs; light and dark, 412×915)
         Must: same ring style and type as the old rings; the new art is crisp (no stretch, no blur, no white box); nothing else on Home moves
         Plan: owner says "appealing"
Q-10404  Tag: Smooth.InfinitySpin
         Scale: Home FPS and long frames while the ∞ spins, at 4× CPU
         Meter: the phase102 Home scroll harness, idle 10 s + scroll, 3 runs
         Must: ≥ 55 FPS and 0 long frames over 50 ms caused by the spin; 0 JS-thread work per frame on native (UI-thread animation)
         Plan: 60 FPS
Q-10405  Tag: Speed.TabSwitch
         Scale: ms from tab press to the tab's chapters painted, 6× CPU
         Meter: browser harness, each subject tab 3×
         Must: ≤ 200 ms
         Plan: ≤ 100 ms
Q-10406  Tag: Speed.HomeTap
         Scale: ms press → pressed frame for the Formula, Dream and Match bubbles, 6× CPU
         Meter: the phase102 tap harness
         Must: ≤ 100 ms
         Plan: ≤ 61 ms (the phase 102 number)
```
