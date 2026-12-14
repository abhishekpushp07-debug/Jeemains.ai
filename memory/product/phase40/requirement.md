# Phase 40: College Stories engine, Instagram-exact and butter-smooth (25 pockets)

Version: phase-40. Program: [colleges_program/plan.md](../colleges_program/plan.md) (pockets 1–25 are listed there). Replaces the 39b viewer's scrolling info pages. The 39b cover, the NEET mode, the 720 px pictures and the Rank preselect stay.

Owner, verbatim: "Why are your stories loading vertically? It should load horizontally… The app is getting stuck a lot… Pages should have flowed like butter… one story should mean one section of a college… each section can have multiple tabs showing different aspects of that section, with the pause button and a 1-minute timer. Exactly the same [as chapters]."

## Functional requirements
- REQ-959 [always] Before changing code, `phase40/report.md` shall record the reproduced "vertical / stuck" problem: steps, touch-emulated video, frame and latency numbers at CPU 6×, and the root cause.
- REQ-960 [always] A college story shall be one section. Each section shall have 1–6 tabs, and each tab shall show one aspect of that section.
- REQ-961 [always] Each tab shall fit one screen at 340×720 and larger, with no vertical scrolling anywhere in the College Story viewer.
- REQ-962 [unwanted] If a section's content is too long for one tab, then the system shall split it across more tabs (up to 6) instead of scrolling. (interpreted)
- REQ-963 [event] When the user taps the right part of the screen, the system shall show the next tab. When the user taps the left part, the system shall show the previous tab.
- REQ-964 [event] When the user swipes left or right, the system shall move to the next or previous section with a horizontal cube turn.
- REQ-965 [event] When the last tab of a section ends or is tapped past, the system shall cube-turn to the first tab of the next section.
- REQ-966 [always] The top of the viewer shall show Instagram-style segment bars, one per tab of the current section, with the current bar filling.
- REQ-967 [always] Each tab shall auto-advance only after 60 s without a touch, with the timer hidden, exactly as in Chapter Stories.
- REQ-968 [event] When the user presses the pause button or holds the screen, the system shall pause the timer and bar. When the user presses again or releases, the system shall resume.
- REQ-969 [event] When the user swipes down or presses Android back, the system shall close the viewer to the cover.
- REQ-970 [always] The header shall show the section name, the college short name and "tab n / N".
- REQ-971 [always] A photo tab shall show its photo full-bleed (720 px size on phones), with caption and credit, a tiny placeholder first and a soft fade-in.
- REQ-972 [always] An info tab shall show one aspect (a title plus up to 4 short points, or one small table of up to 5 rows) on calm glass over a dimmed backdrop photo.
- REQ-973 [always] The system shall prefetch only the next tab and the next section's first tab, and keep at most 3 sections mounted.
- REQ-974 [event] When the user taps a link or button inside a tab (Updates, Contact, end tab), the system shall run that action and not change the tab.
- REQ-975 [always] The system shall store seen state per tab and per section. Reopening a college resumes at the first unseen section, and cover rings for fully seen sections turn grey.
- REQ-976 [event] When the user taps a cover ring, the system shall open the viewer at that section's first tab.
- REQ-977 [always] The last section shall end with an end tab offering Dream, Compare, Cut off dekho and Agla college.
- REQ-978 [state] While Reduce Motion or Smooth Mode is on, the system shall cross-fade between sections instead of the cube turn.
- REQ-979 [state] While the app is in the background, the system shall pause the timer.
- REQ-980 [state] While offline, a college that was viewed before shall reopen from the on-device cache (data and viewed photos). A new college shows the glass error with Retry.
- REQ-981 [always] The college viewer shall use the v2 data as it is today through an adapter (cards → tabs). The data format change comes in Phase 42.
- REQ-982 [always] Chapter Stories and Home Stories shall keep their exact behaviour, testIDs and look. Any shared engine change must be proven not to alter them.
- REQ-983 [always] Rapid Fire, Rank, Home, Colleges home, Dream, Compare and the Rank preselect links shall stay unchanged.

## Quality requirements
```
Q-392  Tag: Smooth.TapLatency (owner: "flow like butter")
       Scale: ms from tap to the next tab fully drawn
       Meter: perf harness, touch emulation, CPU 6×, 20 taps × 3 runs, web build
       Must: <= 100 ms p95
       Plan: <= 50 ms p95
Q-393  Tag: Smooth.Frames
       Scale: frames > 50 ms during tab taps and section turns (CPU 4×)
       Meter: perf harness, 3 runs
       Must: 0
       Plan: 0
Q-394  Tag: Smooth.Open
       Scale: ms from ring tap to the first tab visible (CPU 4×, fast 4G)
       Meter: perf harness, 5 runs
       Must: <= 600 ms
       Plan: <= 350 ms
Q-395  Tag: Smooth.Memory
       Scale: JS heap growth after viewing 5 colleges fully in a row
       Meter: perf harness heap snapshots
       Must: <= 30 MB
       Plan: <= 15 MB
Q-396  Tag: Look.Fit
       Scale: tabs that need scrolling or cut text (340×720, 390×844, light + navy, JEE + NEET)
       Meter: fit script over every tab of the 3 v1 samples + 2 fixtures
       Must: 0
       Plan: 0
Q-397  Tag: Trust.Regression
       Scale: failing Chapter Stories / Home Stories / Colleges / Rank-link checks
       Meter: re-run the iteration_38, 46 and 48 checks + backend suite
       Must: 0
       Plan: 0
Q-398  Tag: Device.Android
       Scale: owner-reported stutter or vertical behaviour on a real phone
       Meter: human
       Must: none
       Plan: none
```
