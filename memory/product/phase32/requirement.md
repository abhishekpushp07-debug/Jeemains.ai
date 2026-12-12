# Phase 32: College screens + Dream (Colleges top + Home Stories ring)

Version: phase-32. Product rules: `../overview.md` → "Colleges = owner's model". Builds on Phase 31 (pipeline, 379-college base list, `/api/colleges/index`, `/api/colleges/{id}`, cut offs from Rank data) and Phase 31b (pictures in Object Storage with credits, previews, drawings; 3 sample colleges: IIT Bombay 9/10 sections, NIT Trichy 9/10, RVCE 7/10).

**Look:** Wit Cards premium glass, photo-led and editorial, following the app theme (light pearl / Royal Navy dark with white text). Geist type, thin line icons, restrained motion from `src/kit/motion2.tsx`, all still under Reduce Motion / Smooth Mode. Not Rank's black look. Must feel like a luxury travel / university magazine: big photos, generous space, crisp text, no clutter.

## Screens (one fixed set for every college; only data changes)
1. **Colleges home** (`/colleges`)
   - Header "Colleges", instant search (name, short name, city) over the cached index (works offline after first load).
   - Filter chips: Type (IIT, NIT, IIIT, GFTI, State Govt, Private, Deemed, BITS), State, Exam (JEE Main, JEE Adv, WBJEE, COMEDK, BITSAT).
   - **Mera Dream** card at the top: hero photo, name, place, "Open"; when none set, an inviting "Apna Dream college chuno" card.
   - "Top by NIRF" rail (colleges with a published NIRF rank), then the full list: hero thumb (or colour preview / drawing), short name, city · state, type, exam chips, "content coming soon" hint for colleges with no sections yet.
2. **College page** (`/colleges/[id]`)
   - Full-bleed hero photo (tiny preview first, then full), soft gradient, name, short name, city · state, type, exam chips.
   - **3 ranking badges** (NIRF · India Today · QS World), "Not ranked" / "Coming soon" when absent.
   - Actions: **Dream banao / Dream hai ✓**, Add to Compare (Rank Compare), Open in Cut off (Rank, where the college has Rank data).
   - **10 section cards** in order: About, Rankings, Admission process, Fees, Cut offs & seats, Courses & branches, Placements, Campus life, Scholarships, Special mentions. Each: its picture, title, summary, first 3 points, key facts; tap → reader. Unpublished sections show a quiet "Jald aa raha hai" card (no empty boxes).
   - Each picture has a small credit line or "i" that reveals author · licence · source; representative photos always show "Representative photo, not this campus"; drawings show nothing misleading.
   - Footer: sources and "Last checked" date; "Numbers are previous-year / estimates, guarantee nahi".
3. **Section reader** (full screen, Stories-like): picture on top, content below (scrolls if long), progress bars at the top, tap / swipe to next or previous section, swipe down / X to close; skips unpublished sections.

## Functional requirements
- REQ-820 [event] When a **JEE** student taps Colleges on Home, the system shall open Colleges home. NEET keeps "Jald aa raha hai".
- REQ-821 [always] Screens above, built once, filled from `/api/colleges/*`. Cut offs section shows our Rank numbers per exam / category / round summary with a link to open the full Cut off tool.
- REQ-822 [event] **Dream:** "Dream banao" sets the student's single **primary dream college** (account; guest on device, merged once on sign-up by the existing merge). Shown at the top of Colleges and as the **first ring of Home's Stories row**: the college's hero photo in the ring, short name below; when none is set the ring is "+ Dream" and opens Colleges. Removing / changing the dream updates both at once. Rank's branch-level dreams (Phases 29–30) are untouched; if the dream college has Rank data the college page offers "Branch Dream Rank mein set karo".
- REQ-823 [always] **Home stays exactly as passed** except: the new first ring in the Stories row (same ring size, spacing and style as the existing rings) and the Colleges tile's tap target. The rest of the row shifts right by one ring.
- REQ-824 [always] Light and fast: list virtualised; pictures via `expo-image` with preview placeholder and disk cache; index fetched once and cached (ETag); college page fetched on open and cached.
- REQ-825 [always] Nothing else changes: Rank, Rapid Fire, decks, Me, themes, backend outside colleges (except the dream route), app.json, symlink, requirements, deploy config.

## Quality requirements
```
Q-290 Tag: Beauty (owner trust)
      Scale: owner-facing "premium, very beautiful, very aesthetic" judgement
      Meter: shots of Colleges home, filters, a college page top + mid, the reader, the Home ring (with and without dream), light + navy, 390 and 340
      Must: pass   Plan: pass
Q-291 Tag: Speed (production export, CPU 4×, median of 10)
      Scale: tile tap → list visible; keystroke → results; list tap → hero visible; reader next section
      Must: 800 / 150 / 800 / 200 ms   Plan: 400 / 50 / 400 / 100 ms
Q-292 Tag: Scroll smoothness
      Scale: frames > 50 ms while flinging the 379-row list and the college page (4×)
      Must: ≤ 3   Plan: 0
Q-293 Tag: Lightness
      Scale: KB added to the app JS
      Must: ≤ 100 KB   Plan: ≤ 60 KB
Q-294 Tag: Home.Isolation
      Scale: pixels changed on Home outside the Stories row; Home first content vs Phase 30
      Must: 0 / ≤ +1 %   Plan: 0 / ≤ 0 %
Q-295 Tag: Honesty
      Scale: real/representative photos shown without credit; representative without its caption
      Must: 0   Plan: 0
Q-296 Tag: Layout
      Scale: cut or overlapping text at 390×844 and 340×720, light + navy
      Must: 0   Plan: 0
```
