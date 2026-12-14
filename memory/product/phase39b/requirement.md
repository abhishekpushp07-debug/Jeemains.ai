# Phase 39b — College cover + College Story viewer + NEET colleges

Version: phase-39b. Plan: [phase39/plan.md](../phase39/plan.md). Data: the 39a `college.v2` API (`stories`, `?stream=`). Existing screens: `frontend/src/colleges/{CollegesHome,CollegePage,Reader,parts}.tsx`; the story engine is Chapter Stories (`src/stories/Viewer.tsx`, the 34f chapter viewer) plus `src/objects/StoryRing.tsx`.

## Goal
A college opens as a beautiful cover with 12 story rings. Tapping a ring plays that college's stories like Instagram, photo-led for campus life and clean info cards for the data. NEET students see medical colleges. Owner: "just 2-3 screens… all 12 sections are in stories and scrollable."

## Functional requirements
- REQ-941 [always] The College page shall become a cover: a hero photo with credit, name, city / state, type, 3–4 quick facts (e.g. NIRF rank, established, seats / MBBS seats, median package or hospital beds), a row of the college's story rings, and the existing actions (Dream, Compare, Cut off, Rank).
- REQ-942 [always] The story ring row shall show the 12 stories in plan order (Campus, Campus Life, Hostel Life, About, Rankings, Courses, Admission & Cut offs, Fees & Scholarships, Placements & News or Clinical, Opportunities, Updates, Contact), using the 36b StoryRing with the Instagram band; seen stories turn grey.
- REQ-943 [state] While a story has no published data, the system shall hide its ring (Hostel Life with no hostels, held stories) instead of showing an empty story. (interpreted)
- REQ-944 [event] When a ring is tapped, the system shall open the College Story viewer at that story, reusing the Chapter Stories engine: segment bars, tap right/left, hold to pause, a pause button, swipe down to close, and a cube turn to the next story.
- REQ-945 [always] Photo cards shall show the photo full-bleed with its caption and a small credit line, and advance after 6 s if untouched.
- REQ-946 [always] Info cards shall show the story's cards (titles, points, facts, tables) on calm glass over a dimmed backdrop photo, scroll vertically, and advance only after 60 s untouched (hidden timer, reset by scrolling), like Chapter Stories.
- REQ-947 [always] Rankings shall show each ranking type as its own row with rank and year. Fees shall show amounts in ₹ with the year, and medical fees by quota with bond and stipend. Admission shall show closing ranks from Rank data first (engineering), else the file rows with their year. Clinical shall show beds, daily OPD and specialities.
- REQ-948 [always] Updates shall show each item (kind, title, date) as a tappable row that opens its official link in the browser.
- REQ-949 [always] Contact shall show address, phone (tap to call), email (tap to mail), website (tap to open) and a map pin (opens the phone's maps app); no maps SDK.
- REQ-950 [always] Every story shall end with a small "Sources" line listing its source domains, tappable.
- REQ-951 [always] The last story shall end with an end card offering Dream, Compare and the next college in the current list.
- REQ-952 [always] Colleges home shall follow the app's exam: JEE lists engineering colleges, NEET lists medical colleges (`?stream=medical`), with the same search, filters (medical types for NEET) and the Top NIRF rail (NIRF Medical for NEET).
- REQ-953 [state] While the medical list is empty, Colleges home in NEET shall show the 36c empty-state art with "Medical colleges jald aa rahe hain". (interpreted)
- REQ-954 [always] Compare shall read v2 stories (and v1 mapped stories) and compare only colleges of the same stream.
- REQ-955 [always] Dream shall work for medical colleges exactly as for engineering colleges, including the Home Dream ring.
- REQ-956 [event] When the old section reader route is opened, the system shall open the College Story viewer at the matching story.
- REQ-957 [state] While offline, the cover and viewer shall show the existing glass error state with Retry. Photos load lazily: only the current and next story are fetched.
- REQ-958 [always] Rapid Fire, Rank, Home (except the Dream ring data) and all other screens shall stay unchanged.

## Quality requirements
```
Q-386  Tag: Speed.Open
       Scale: ms from tapping a college to the cover's hero + rings visible (fast 4G profile)
       Meter: builder perf script, 5 runs
       Must: <= 1200 ms
       Plan: <= 600 ms
Q-387  Tag: Speed.Story
       Scale: ms from tapping a ring to the first card visible; frames > 50 ms while moving through stories
       Meter: builder perf script, CPU 4x
       Must: <= 800 ms; 0 frames
       Plan: <= 400 ms; 0
Q-388  Tag: Speed.Data
       Scale: image KB loaded to view one full college (12 stories)
       Meter: network log
       Must: <= 3 MB
       Plan: <= 1.5 MB
Q-389  Tag: Look.Contrast+Clip
       Scale: contrast failures / cut text on cover and viewer (light + navy, 340/390, JEE + NEET)
       Meter: builder scripts
       Must: 0
       Plan: 0
Q-390  Tag: Trust.Regression
       Scale: broken flows in Colleges home, Dream, Compare, Cut off, Rank links
       Meter: e2e + backend suite
       Must: 0
       Plan: 0
Q-391  Tag: Look.OwnerTaste
       Scale: owner verdict on the IIT Bombay / AIIMS screenshots (39c)
       Meter: human
       Must: owner approves the screens
       Plan: owner calls it beautiful
```
