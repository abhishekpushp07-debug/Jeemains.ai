# Phase 104: the Formula section (keep the Stories formula content reachable)

Version: phase-104 (owner request, 23 Dec 2026; it must be done before the fork)

## Goal
On JEE Home the Match portal has replaced the Physics, Chemistry and Maths story rings, so the old Stories formula content (6 JEE rings of ~40 slides each) can no longer be reached. The owner wants that content kept and easy to find, under the name **"Formula"**:
- "witcard me important ke upar stories bna kr us content ko save kr do, whi jaise phle tha icon class 11th phy class 12th phy … apna content barbad nahi hoga. Naam dena section ka formula."
- "Dream college wale me ek star bna do coloured — naam likh do formula, samne row."

## Facts (from the code, 23 Dec)
- The only story viewer entry is `StoriesRow.tsx:67` → `/stories/${id}` (modal `app/stories/[id].tsx`, `src/stories/Viewer.tsx`). When the JEE portal is on, `StoriesRow` shows `MatchPortals` instead, so the JEE formula stories have no entry point.
- Backend: `GET /api/stories/rings?exam=`, `GET /api/stories/ring/{rid}`, `GET /api/stories/svg/{name}.svg`, and seen state at `/api/stories/seen/me`.
- **Id mismatch to resolve first:** the built-in frontend ids look like `jee-physics-11`, but the backend regex and the live data use short ids like `jee-phy-11`. Use whatever ids `/api/stories/rings` actually returns.
- Wit Cards subject screen (`src/witcards/SubjectScreen.tsx`) header sheet: top row, then **ImportantTab** (line 103), then the Class 11/12 switch, then totals. Home has no Important entry.
- Ring UI: `StoryRing` (`src/objects/StoryRing.tsx`) plus `BubbleFace` (`src/witcards/SubjectArt.tsx`), with bubble art in `subjectArt.ts` `BUBBLE_ART`. `MatchPortals` is a working example of a custom row.

## Functional requirements
- REQ-10401 [always] The system shall show a **"Formula"** section on the Wit Cards subject screen, placed directly **above the Important tab**, for every subject that has story rings: JEE Physics, Chemistry and Maths, and NEET Physics, Chemistry, Botany and Zoology.
- REQ-10402 [always] The system shall show that subject's story rings in the Formula section, Class 11 then Class 12, each using the subject's owner bubble art with the existing gradient story ring and seen state, labelled "Class 11" and "Class 12".
- REQ-10403 [event] When a Formula ring is tapped, the system shall open the existing story viewer for that ring, with the same slides, formula images, seen tracking and links to chapter stories as the old Home rings.
- REQ-10404 [state] While the NEET Biology subject screen is on Botany or Zoology, the system shall show the rings of the selected part (interpreted).
- REQ-10405 [always] The system shall hide the Formula section for English and LR, which have no rings, and for any subject whose rings fail to load. The rest of the screen keeps working.
- REQ-10406 [always] The system shall show on the Home Stories row, right after "+ Dream College", a **coloured-star bubble labelled "Formula"**, on JEE and NEET (interpreted: placed second, so the approved Dream College stays first).
- REQ-10407 [event] When the Home Formula bubble is tapped, the system shall open a **Formula screen** listing every story ring of the current exam, like the old Home row: Physics Class 11, Physics Class 12, Chemistry Class 11 and so on, each opening the story viewer.
- REQ-10408 [always] The system shall leave the Match portal rings, Dream College, the NEET story rings on Home, the Important tab, and all story data and seen state unchanged.
- REQ-10409 [always] The system shall draw the star from the existing icon kit as a filled multi-colour gradient star (gold to pink, in the glass style), with no new image download. The owner may send star art later, and the swap must be one line.
- REQ-10411 [always] The system shall show a 3D "arrow on a target board" icon on the "+ Dream College" bubble (empty state, JEE and NEET). The art is root-generated in the owner-bubble style: `static.prod-images.emergentagent.com/jobs/85b19c14-…/images/3a1d35d9…c7.jpeg`, with the alternate `2ea6bb79…69.jpeg`. It uses a new bubble id `dream`. A chosen dream college still shows its photo (owner, 23 Dec: "Dream college should have a 3d icon as arrow on arrowboard").
- REQ-10410 [event] When Phase 104 is complete, the system shall have the **JEE Match portal ON in preview as well**, through the real catalog flag (preview release/portal CLI, not the dev override). NEET stays OFF, and production keeps JEE ON / NEET OFF (owner, 23 Dec: "start the Match game on Stories on preview and live once the formula feature is active"). Production gets Formula only after the owner deploys.

## Quality requirements
```
Q-10401  Tag: Reach.FormulaContent
         Scale: JEE + NEET story rings reachable from the app with the JEE Match portal ON
         Meter: test with portal ON, enumerate /api/stories/rings per exam, open each from the Formula screen and the subject screens
         Must: 100 % (JEE 6 of 6, NEET 8 of 8)
Q-10402  Tag: Speed.SubjectOpen
         Scale: subject-screen open time at 6× CPU / Fast 4G, before vs after
         Meter: the phase102 harness
         Must: no regression > 50 ms; the Formula row must not block first paint (it loads after)
Q-10403  Tag: Look.Consistency
         Scale: owner verdict on screenshots
         Meter: shots of subject screens (JEE Physics, NEET Botany), the Home row with the star, and the Formula screen, light and dark
         Must: same ring style and type as the old rings; nothing else on the screens moves except the space for the new row
```
