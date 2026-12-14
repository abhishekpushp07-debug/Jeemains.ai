# College Program: 20 phases × 25 pockets (owner, 14 Dec 2026)

Supersedes the 39c/39d plan: no ChatGPT prompts, no kit page, no owner batches. 39a (format) and 39b (cover, viewer v1, NEET mode, 720 px pictures, Rank preselect) stay as the base.

## Owner (verbatim, condensed)
- "I think you will only need to build: top 200 colleges of engineering, top 200 colleges of medical. Because your format is too tough to complete with any other AI."
- "Why are your stories loading vertically? It should load horizontally… The app is getting stuck a lot… Pages should have flowed like butter."
- "I think the problem is that you chose to show the whole content on one page. Build the story system… Same as Instagram: one section, multiple tap, as we built for the chapters… one story should mean one section of a college… each section can have multiple tabs showing different aspects of that section, with the pause button and a 1-minute timer. Exactly the same."
- "Build 20 phases for that, and each phase must have 25 pockets. 400 pockets will go for 400 colleges, and the first 100 pockets will go for building the whole [story/storage] system for colleges."
- CTO has full authority. Don't stop, don't ask. Small, isolated, perfect pockets. Very sensitive to what is built. Lightest, most efficient, most powerful. Golden and diamond rules always.

## CTO decisions
- **We research and build all 400 colleges ourselves.** Every fact is from a cited source, written in our own words. Photos are free-licence only. Anything unknown is "Not available". Nothing is guessed. No Universal-Key bulk generation: the builder researches with web tools and our toolkit.
- **Story model = Chapter Stories exactly.** One section = one story; each story has 3–6 **tabs**; each tab shows one aspect and **fits one screen** (no vertical scrolling). Tap right/left moves between tabs, swipe left/right moves between sections, and a cube turn links one section to the next. There is a 60 s hidden timer per tab, a pause button and hold-to-pause. Photo-led sections give each tab its own photo, which is how each section gets "3–4 pictures".
- **Lists (national ranking).** NIRF 2026 has not been released (it was delayed by a court case as of 13 Dec 2026), so we use **NIRF 2025** and refresh the rankings tabs when 2026 appears.
  - Engineering top 200: NIRF 2025 Engineering ranks 1–100, then the 101–150 and 151–200 bands (alphabetical inside a band).
  - Medical top 200: NIRF 2025 Medical 1–50, then the remaining AIIMS and JIPMER campuses, then India Today Best Medical Colleges 2025 order, then MCC 2025 AIQ round-1 General MBBS closing rank. Sources are recorded in the list file.
- **Order follows the owner's schedule:** 100 engineering → 100 medical → 100 engineering → 100 medical.
- **Liquid Glass (Phase 38a–c)** slots in after the 4 system phases, so the college screens get their final look before the 400 QA sheets are made.

## Phases
| Phase | What | Pockets |
|---|---|---|
| 40 | College Stories engine, Instagram-exact, butter-smooth | 25 |
| 41 | Tab designs for all 12 sections (engineering + medical) | 25 |
| 42 | Data and storage system + research toolkit + the two 200-lists | 25 |
| 43 | Speed gate, production data path, pilots (IIT Bombay, AIIMS New Delhi) | 25 |
| 38a–c | Liquid Glass (already planned) | — |
| 44–47 | Engineering colleges 1–100 (25 per phase) | 100 |
| 48–51 | Medical colleges 1–100 | 100 |
| 52–55 | Engineering colleges 101–200 | 100 |
| 56–59 | Medical colleges 101–200 | 100 |

### Phase 40: College Stories engine (pockets)
1. Reproduce and record the "vertical / stuck" problem (touch emulation, CPU 6×, slow 3G) and find the root cause. 2. Tab model: section → tabs, with an adapter from v2 cards. 3. Horizontal-only navigation (tap tabs, swipe sections). 4. No vertical scroll; an overflow guard splits long content into another tab. 5. Instagram segment bars, one per tab, with progress on the UI thread. 6. 60 s hidden timer per tab, auto-advance. 7. Pause button + hold-to-pause. 8. Swipe down / Android back closes. 9. Header: section name, college short name, tab n/N. 10. Photo tab: full-bleed, caption, credit, placeholder + fade. 11. Info tab: one aspect over a dimmed backdrop. 12. Prefetch the next tab and the next section's first tab, and unmount far sections. 13. Per-tap render budget (memoised tabs, no full re-render). 14. Native path: transitions on the UI thread. 15. Tap zones vs buttons inside tabs (links don't navigate). 16. Seen state per tab and section, and resume. 17. Cover rings open at their section; seen goes grey. 18. End tab: Dream / Compare / Cut off dekho / Agla college. 19. Reduce Motion: cross-fade instead of the cube. 20. Offline: a viewed college reopens from cache. 21. Memory flat over 5 colleges in a row. 22. Background or app switch pauses the timer. 23. Perf harness + GIF/video proof. 24. Regression: Chapter Stories, Home Stories, Colleges home, Dream, Compare, Rank links. 25. Report + owner sheet.

### Phase 41: Tab designs (pockets)
1. Campus. 2. Campus Life: clubs. 3. Campus Life: fests and culture. 4. Campus Life: sports. 5. Hostel Life. 6. About: at a glance. 7. About: history and why special. 8. Rankings (≥ 3 types, with years). 9. Courses: branch pages. 10. Courses: seats. 11. Admission: route and steps. 12. Admission: closing-rank pages (Rank data first). 13. Medical admission: quotas (AIQ 15 % / State 85 % / Deemed / AIIMS / JIPMER / ESIC). 14. Fees: yearly breakdown. 15. Medical fees by quota + bond + stipend. 16. Scholarships. 17. Placements: numbers. 18. Placements: recruiters + news. 19. Clinical: hospital, beds, OPD, specialities. 20. Opportunities: research, internships, exchange. 21. Opportunities: startups and alumni. 22. Updates (official links). 23. Contact (call, mail, web, map). 24. Shared bits: ₹ lakh format, year badges, source chip, "Not available", "checked on". 25. Fit test: every template at 340×720 and 390×844, light and navy.

### Phase 42: Data and storage system (pockets)
1. `college.v3`: sections → tabs with per-tab size limits. 2. v2 → v3 mapping. 3. Checker v3: fit rules + per-tab sources. 4. Picture pipeline per tab (thumb / 720 / 1080 + tiny blur placeholder, dedupe). 5. Storage layout + immutable cache headers. 6. Light API: cover payload first, sections lazily. 7. Offline cache of viewed colleges. 8. Version rollback CLI. 9. NIRF 2025 fetcher (ranks + data sheets: intake, median salary). 10. Wikidata fetcher (established, coordinates, website; CC0). 11. Commons photo finder per college (licence and quality filters, no logos, no close-up portraits). 12. Rank-data linker (JoSAA / COMEDK / WBJEE). 13. Official-domain validator + dead-link checker. 14. MCC official seat / closing-rank reader (only when verifiable against the PDF). 15. Fee-source rules (official fee notices only). 16. Engineering top-200 list file. 17. Medical top-200 list file. 18. Reconcile lists with the base ids. 19. College QA sheet generator (all tabs, 340/390, light/navy). 20. Pocket runner: research → file → check → import → QA sheet → report. 21. NIRF 2026 refresh hook (rankings only). 22. Shared exam Updates feed (JoSAA, NTA, MCC). 23. Search index for 400 (aliases like IITB, AIIMS Delhi). 24. Colleges home at 400 colleges (virtualised list, rails per stream). 25. Data backup/export + tests.

### Phase 43: Speed gate + production path + pilots (pockets)
1. Low-end Android profile. 2. Colleges code lazy-loaded (Home bundle unchanged). 3. Image sizes matched to the screen. 4. Per-tap latency. 5. Section transition at 60 fps. 6. Colleges home scroll at 400. 7. Search speed. 8. Memory budget. 9. Network budget per college. 10. Cold open of a college. 11. Pilot: IIT Bombay (full research pocket). 12. Pilot: AIIMS New Delhi. 13. Pilot QA sheets to the owner (non-blocking). 14. Fixes from the pilots. 15. Content style guide (simple English facts, Hinglish UI labels). 16. Teen-safety review of words and photos. 17. Accessibility pass. 18. Held / missing-photo states. 19. Full regression. 20. Production data path: colleges reach production on deploy, idempotent, and test fixtures never ship. 21. Production object storage check. 22. Deploy dry-run. 23. Server-side error logging (no analytics). 24. Pocket workflow doc for phases 44–59. 25. Independent e2e of the whole system.

### Phases 44–59: one college per pocket
Each pocket runs: research (official site, NIRF, Wikidata, Commons, our Rank data, MCC for medical) → `college.v3` file with sources → checker → import → QA sheet → fix → done. Each phase ends with an independent test of 5 random colleges plus all 25 QA sheets for the owner (non-blocking).
