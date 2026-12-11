# Phase 1: Foundation and Home look (owner approval gate)

**Version:** phase-1
**Goal:** Wit Cards runs as its own lean app on its own server. It has both glass themes, the new logo and icon set, the JEE / NEET choice, and a finished Home that the owner can pass. Nothing of JEELIVE runs or is called. Context: [overview](../overview.md).

## Pockets (a–z, CTO's split; each isolated)
a. Move JEELIVE's running code into a read-only reference folder. Nothing is deleted.
b. Fresh lean Expo app shell (expo-router), tabs Home, Rank, Quiz, Me.
c. Fresh lean FastAPI server (`/api/health`, `/api/openapi.json`, `/api/app/home`).
d. Design tokens for both themes.
e. Glass surface kit (card, bar, sheet, pill, segmented control).
f. Line icon set.
g. Backgrounds.
h. Typography.
i. Motion + Reduce Motion.
j. Smooth Mode base.
k. Wit Cards logo + wordmark (SVG).
l. Exam chooser.
m. Exam switch.
n. Theme choice in Me.
o. Home header.
p. Greeting.
q. Stories row (soon state).
r. Rapid Fire card.
s. Rank card.
t. Glass tab bar.
u. Rank / Quiz "soon" tabs.
v. Me tab.
w. Offline / server-down fallback.
x. 340-wide fit.
y. No-JEELIVE guard (no requests, no words).
z. Screenshots of Home in both themes, at 390 and 340, for the owner.

## Functional requirements
- REQ-1 [always] The system shall run Wit Cards on its own server with its own database.
- REQ-2 [always] The app and the server shall make zero network requests to jeelive.ai or any JEELIVE host.
- REQ-3 [always] The running app shall contain exactly four tabs: "Home", "Rank", "Quiz", "Me". (interpreted)
- REQ-4 [always] JEELIVE's original code shall stay in the project as a read-only reference that the app never bundles. (interpreted)
- REQ-5 [always] The server shall publish its API contract at `/api/openapi.json`.
- REQ-6 [always] Home shall show the Wit Cards logo with the wordmark "Wit Cards".
- REQ-7 [always] No screen shall show the word "JEELIVE" or JEELIVE's logo.
- REQ-8 [state] While the look is "System" and the phone is in dark mode, the system shall show the dark smoked glass theme.
- REQ-9 [state] While the look is "System" and the phone is in light mode, the system shall show the light pearl glass theme.
- REQ-10 [event] When the student picks "Dark" in Me → Look, the system shall show the dark smoked glass theme on every screen.
- REQ-11 [event] When the student picks "Light" in Me → Look, the system shall show the light pearl glass theme on every screen.
- REQ-12 [event] When the app is opened again, the system shall keep the student's last Look choice.
- REQ-13 [unwanted] If the Look choice cannot be saved, then the system shall keep the chosen theme for the current session with no error shown.
- REQ-14 [always] Every card, bar and sheet shall be drawn as frosted or glossy glass on a calm background.
- REQ-15 [always] Every icon shall come from one thin line icon family. (interpreted)
- REQ-16 [always] Each theme shall use at most one accent colour. (interpreted)
- REQ-17 [always] No screen in this phase shall show a cartoon or game-style icon. (interpreted)
- REQ-18 [event] When the app is opened for the first time, the system shall show the exam chooser with the two choices "JEE" and "NEET".
- REQ-19 [event] When the student taps "JEE" in the chooser, the system shall open Home for JEE.
- REQ-20 [event] When the student taps "NEET" in the chooser, the system shall open Home for NEET.
- REQ-21 [event] When the student taps the exam switch on Home, the system shall show Home for the other exam.
- REQ-22 [event] When the app is opened again, the system shall open Home on the last chosen exam without the chooser.
- REQ-23 [unwanted] If the saved exam is missing or unreadable, then the system shall show the exam chooser.
- REQ-24 [always] Home shall show the greeting, the Stories row, the Rapid Fire card and the Rank card, in that order from the top.
- REQ-25 [event] When Home opens, the system shall greet with "Good morning" before 12:00, "Good afternoon" from 12:00 to 16:59 and "Good evening" from 17:00, by the phone's clock.
- REQ-26 [state] While the student is a guest, the greeting's second line shall read "Guest".
- REQ-27 [always] The Stories row shall show four rings named "Class 11 Formulae", "Class 12 Formulae", "Class 11 Concepts" and "Class 12 Concepts", for both exams.
- REQ-28 [event] When the student taps a story ring in this phase, the system shall show the note "Stories jald aa rahi hain".
- REQ-29 [state] While the exam is JEE, the Rapid Fire card's subtitle shall read "Physics · Chemistry · Maths".
- REQ-30 [state] While the exam is NEET, the Rapid Fire card's subtitle shall read "Physics · Chemistry · Biology".
- REQ-31 [state] While the exam is JEE, the Rank card's subtitle shall read "JEE Main · BITSAT · COMEDK".
- REQ-32 [state] While the exam is NEET, the Rank card's subtitle shall read "NEET UG · MCC · State quotas".
- REQ-33 [event] When the student taps the Rapid Fire card, the system shall open the Quiz tab.
- REQ-34 [event] When the student taps the Rank card, the system shall open the Rank tab.
- REQ-35 [state] While Rapid Fire is not built, the Quiz tab shall show the title "Rapid Fire" with the note "Jald aa raha hai". (interpreted)
- REQ-36 [state] While Rank is not built, the Rank tab shall show the title "Rank" with the note "Jald aa raha hai". (interpreted)
- REQ-37 [always] The Me tab shall show the name "Guest", the Look choice ("System", "Dark", "Light") and the exam choice ("JEE", "NEET").
- REQ-38 [event] When the student changes the exam in Me, the system shall show Home for that exam.
- REQ-39 [event] When Home opens, the system shall draw the built-in Stories row at once and then apply the server's row from `/api/app/home`.
- REQ-40 [unwanted] If the server cannot be reached, then the system shall keep showing the built-in Home with no error screen.
- REQ-41 [state] While the phone asks for reduced motion, the system shall keep every animation still.
- REQ-42 [unwanted] If the phone cannot keep up with the motion (Smooth Mode), then the system shall replace live blur with still glass.
- REQ-43 [unwanted] If the phone still cannot keep up after the blur is dropped, then the system shall stop the decorative motion.
- REQ-44 [always] The build shall start no other screen's UI until the owner has passed Home. (interpreted: the owner gate)

## Quality requirements
```
Q-1  Tag: Performance.HomeReady
     Scale: ms from opening the app URL (cold, cache empty) to Home fully drawn
     Meter: browser trace, 5 trials, median
     Must: 2500
     Plan: 1200 (estimate)
```
```
Q-2  Tag: Performance.ExamSwitch
     Scale: ms from tapping the exam switch to Home showing the other exam's texts
     Meter: browser timing, 10 trials, worst
     Must: 300
     Plan: 100
```
```
Q-3  Tag: Performance.MainThread
     Scale: count of long tasks (>50 ms) while Home loads and scrolls
     Meter: browser performance observer, 3 trials
     Must: 3
     Plan: 0
```
```
Q-4  Tag: Lightness.WebBundle
     Scale: KB (gzip) of the production web export's JS
     Meter: builder runs the web export once and reports the size
     Must: 1500 (estimate)
     Plan: 900 (estimate)
```
```
Q-5  Tag: Server.Speed
     Scale: ms p95 of /api/health and /api/app/home
     Meter: 50 sequential curl calls
     Must: 300
     Plan: 100
```
```
Q-6  Tag: Layout.Fit
     Scale: count of cut, overlapping or off-screen texts and controls on Home, chooser, Quiz, Rank and Me tabs at 390×844 and 340×720, in both themes
     Meter: screenshots + DOM overflow check
     Must: 0
     Plan: 0
```
```
Q-7  Tag: Look.Legibility
     Scale: contrast ratio of body text against its glass surface
     Meter: computed colours on every Phase 1 screen, both themes
     Must: 4.5
     Plan: 7 for titles and primary text
```
```
Q-8  Tag: Isolation.NoJeelive
     Scale: count of requests to any jeelive host + count of visible "JEELIVE" words during a full click-through
     Meter: browser network log + page text, both exams, both themes
     Must: 0
     Plan: 0
```
```
Q-9  Tag: Persistence.Choices
     Scale: reloads that keep both the exam and the Look choice, out of 10
     Meter: browser reloads
     Must: 10
     Plan: 10
```
```
Q-10 Tag: Look.Elegance
     Scale: owner's verdict on Home in dark smoked and light pearl glass
     Meter: human (owner)
     Must: owner passes Home
     Plan: owner passes Home on the first or second showing
```

---

## Revision 2 (owner feedback, 10 Dec 2026): JEELIVE's placement, our look
The owner said the look is exactly right but the placement is wrong: **use JEELIVE's placement, and change only the look and feel.** This revision keeps every approved visual (both themes, glass kit, logo, type, icons, rings) and changes only where things sit.

**Superseded:** REQ-3 (four tabs), REQ-21 (exam switch on Home), REQ-24 (Home order with cards), REQ-29, REQ-30, REQ-31, REQ-32, REQ-33 and REQ-34 (the Rapid Fire and Rank cards), REQ-37 (Me as a tab). REQ-38 stays, with Me now a screen.

Pockets for this revision:
- r2-a: bottom bar with 5 places
- r2-b: Phoenix emblem in both tones
- r2-c: Home header without the exam switch
- r2-d: the 2×2 grid
- r2-e: subject pages (soon)
- r2-f: Colleges page (soon)
- r2-g: Battles (empty state)
- r2-h: Mission (soon)
- r2-i: Me as a screen from the profile button
- r2-j: fit at 390 and 340 in both themes
- r2-k: new screenshots for the owner

### Functional requirements
- REQ-45 [always] The bottom bar shall show five places in this order: "Home", "Rank", the raised Phoenix key named "Quiz", "Battles", "Mission".
- REQ-46 [state] While the dark smoked glass theme shows, the Phoenix shall be drawn light.
- REQ-47 [state] While the light pearl glass theme shows, the Phoenix shall be drawn dark.
- REQ-48 [always] The Phoenix shall be a refined emblem in Wit Cards' glass and line style, never a fire-coloured game picture. (interpreted)
- REQ-49 [event] When the student taps the Phoenix key, the system shall open the Quiz tab with the title "Rapid Fire" and the note "Jald aa raha hai".
- REQ-50 [always] The same glass bottom bar with the Phoenix shall show on every platform, including iOS 26 and newer. (interpreted)
- REQ-51 [always] Home shall show, from the top: the header, the greeting, the Stories row, the label "Explore" and a 2×2 grid. (interpreted: JEELIVE's placement)
- REQ-52 [always] The Home header shall show the logo with "Wit Cards" on the left and the round profile button on the right.
- REQ-53 [always] Home shall show no exam switch, no Rapid Fire card and no Rank card.
- REQ-54 [state] While the exam is JEE, the grid shall show, in order, "Physics", "Chemistry", "Mathematics", "Colleges".
- REQ-55 [state] While the exam is NEET, the grid shall show, in order, "Physics", "Chemistry", "Biology", "Colleges".
- REQ-56 [always] Each subject tile shall show the line "Class 11 · Class 12".
- REQ-57 [state] While the exam is JEE, the Colleges tile shall show the line "IIT · NIT · IIIT".
- REQ-58 [state] While the exam is NEET, the Colleges tile shall show the line "AIIMS · MBBS · BDS".
- REQ-59 [event] When the student taps a subject tile, the system shall open that subject's page titled with the subject's name, with the note "Jald aa raha hai". (interpreted: chapters land in Phase 4)
- REQ-60 [event] When the student taps the Colleges tile, the system shall open the Colleges page titled "Colleges" with the note "Jald aa raha hai". (interpreted: Colleges land in Phases 17 and 24)
- REQ-61 [event] When the student taps back on a subject page or the Colleges page, the system shall return to Home.
- REQ-62 [event] When the student taps "Battles", the system shall show the title "Battles" with the empty note "Tumhari sab Rapid Fire battles yahan dikhengi".
- REQ-63 [event] When the student taps "Quiz kholo" on the empty Battles page, the system shall open the Quiz tab.
- REQ-64 [event] When the student taps "Mission", the system shall show the title "Mission" with the note "Jald aa raha hai".
- REQ-65 [event] When the student taps the round profile button on Home, the system shall open the Me screen with "Guest", the Look choice and the exam choice.
- REQ-66 [event] When the student taps back on the Me screen, the system shall return to Home.
- REQ-67 [event] When the student returns to Home after changing the exam in Me, the grid shall show that exam's third subject ("Mathematics" or "Biology"). (failure partner: REQ-23)

### Quality requirements (added)
```
Q-11 Tag: Look.PhoenixTone
     Scale: themes in which the Phoenix contrasts with the bar (light on dark, dark on light), out of 2
     Meter: screenshots, both themes
     Must: 2
     Plan: 2
```
```
Q-12 Tag: Layout.BottomBarFit
     Scale: count of clipped labels or overlapping keys in the 5-place bar at 340×720 and 390×844
     Meter: screenshots + DOM overflow check, both themes
     Must: 0
     Plan: 0
```
Q-1 to Q-10 still apply to every Revision 2 screen.

---

## Revision 3 (owner feedback, 10 Dec 2026): a real Phoenix, lucid glass, a scrolling Home, a warrior for Battles
The owner's words:
- "Phoenix ekdum nahi samajh aaya": the Phoenix wasn't recognisable.
- "Grids are not that lucid."
- "Below the grids there must be some big cards so Home isn't static, at least a bit to scroll, in a beautiful way."
- "Battles ke icon me horse par warrior ho": the Battles icon should be a warrior on a horse.

Everything else from Revision 2 stays.

**Superseded:** REQ-48's emblem shape (a gem with wings) is replaced by REQ-68. The tone rules REQ-46 and REQ-47 stay.

References:
- `/app/memory/product/design_refs/phoenix/phoenix_line_C.jpg`: **the chosen Phoenix**, a symmetrical monoline bird with raised wings, a crested head and curled tail feathers. White lines on a fake checkerboard, so trace the lines only.
- `/app/memory/product/design_refs/battles/warrior_rearing_sword.jpg`: **the chosen Battles icon**, a warrior with a sword on a rearing horse. Alternative: `warrior_galloping_spear.jpg`.

Pockets for this revision:
- r3-a: Phoenix redrawn as an SVG from the reference
- r3-b: a bigger raised glass disc for the Phoenix
- r3-c: the Battles warrior icon as an SVG
- r3-d: a lucid glass pass on the tiles and medallions
- r3-e: a luminous background layer
- r3-f: the exam countdown card
- r3-g: the Dream college card
- r3-h: the Share card
- r3-i: the scroll reveal motion
- r3-j: the exam dates in the server's Home config
- r3-k: fit at 390 and 340 in both themes
- r3-l: new owner screenshots

### Functional requirements
- REQ-68 [always] The Phoenix key shall show an unmistakable phoenix bird, with raised spread wings, a crested head and flowing curled tail feathers, traced from the chosen reference.
- REQ-69 [always] The Phoenix shall fill its raised glass disc so that it reads as a bird on a 340-wide phone. (interpreted)
- REQ-70 [always] The Battles icon shall show a warrior riding a horse, drawn in the same thin line style as the other bar icons.
- REQ-71 [always] Every grid tile and big card shall be lucid glass, showing a soft luminous background through it, with a glossy top highlight and a light rim. (interpreted: "lucid")
- REQ-72 [always] Below the grid, Home shall show three big glass cards in this order: the exam countdown card, the "Dream college" card and the share card.
- REQ-73 [always] Home shall scroll so the three big cards can be reached, with the bottom bar always in view.
- REQ-74 [state] While the exam is JEE, the countdown card shall show "JEE Main 2027 · Session 1", the date "20 Jan 2027" and the whole days left until 20 Jan 2027 by India time (IST).
- REQ-75 [state] While the exam is JEE, the countdown card shall show the source line "Source: NTA notice, 24 Oct 2026".
- REQ-76 [state] While the exam is NEET, the countdown card shall show "NEET UG 2027" with the line "Date abhi announce nahi hui".
- REQ-77 [always] The countdown's exam names, dates and sources shall come from the server's Home config (`/api/app/home`), with the same values built in for offline use. (interpreted)
- REQ-78 [unwanted] If today (IST) is on or after the exam date, then the countdown card shall show "Exam shuru ho gaya. All the best!" instead of the days left.
- REQ-79 [always] The Dream college card shall show the title "Dream college" with the line "Apne 5 dream colleges chuno".
- REQ-80 [event] When the student taps the Dream college card, the system shall open the Colleges page.
- REQ-81 [always] The share card shall show the title "Share it with your friends." and a "Share" button.
- REQ-82 [event] When the student taps "Share", the system shall open the phone's share sheet with a Wit Cards invite message and the app's link.
- REQ-83 [unwanted] If the share sheet is not available, then the system shall copy the invite message to the clipboard and show "Link copied".
- REQ-84 [event] When a big card scrolls into view, the system shall bring it in with a soft fade and rise.
- REQ-85 [state] While Reduce Motion or Smooth Mode is on, the big cards shall appear without motion.

### Quality requirements (added)
```
Q-13 Tag: Look.Recognisable
     Scale: owner recognises the Phoenix as a phoenix and the Battles icon as a warrior on a horse, at a glance on the phone
     Meter: human (owner) + tester's visual judgement from 340-wide screenshots
     Must: both recognised
     Plan: both recognised at first glance
```
```
Q-14 Tag: Look.Lucid
     Scale: owner's verdict that tiles and cards look lucid (clear, see-through, glossy) in both themes
     Meter: human (owner)
     Must: owner passes
     Plan: owner passes at first showing
```
```
Q-15 Tag: Performance.HomeScroll
     Scale: long tasks (>50 ms) while scrolling Home top → bottom → top
     Meter: browser performance observer, 3 trials
     Must: 3
     Plan: 0
```
Q-1 (Home ready) still applies, with the big cards included.

### Revision 3 addition (owner, 10 Dec 2026): "In 2×2 throw some very light baby pink glass so it looks prettier, but very little"
- REQ-86 [always] The 2×2 grid tiles' glass shall carry a very faint baby-pink tint (a whisper of a blush in the fill, rim or highlight), in both themes, while staying lucid and see-through. (owner's exception to REQ-16's one accent; only on the grid tiles)
- REQ-87 [always] The baby-pink tint shall stay subtle enough that the tiles still read as clear glass, not pink cards. (interpreted: "very little")

### Revision 3 correction (owner, 10 Dec 2026): "For light version of app. For dark version maybe use blood red glass but very less"
**Superseded:** REQ-86 ("in both themes"). REQ-87 stays for both tints.
- REQ-88 [state] While the light pearl glass theme shows, the 2×2 grid tiles' glass shall carry a very faint baby-pink blush.
- REQ-89 [state] While the dark smoked glass theme shows, the 2×2 grid tiles' glass shall carry a very faint blood-red (deep crimson) glow, kept very low. (owner: "very less")

### Revision 3 change (owner, 10 Dec 2026): "Below grid use 3 most important tab of rank: 1. Cutoff 2. Rank world 3. Target marks"
**Superseded:** REQ-72, REQ-74, REQ-75, REQ-76, REQ-77, REQ-78, REQ-79, REQ-80, REQ-81, REQ-82 and REQ-83 (the countdown, Dream college and share cards). Their code stays in the project unused (never delete). REQ-73 (Home scrolls, bar in view), REQ-84 and REQ-85 (soft reveal, still under Reduce Motion) stay and apply to the new cards.
- REQ-90 [always] Below the grid, Home shall show three big lucid glass Rank cards in this order: "Cut off", "Rank World", "Target marks".
- REQ-91 [state] While the exam is JEE, the "Cut off" card shall show the line "college / branch". (JEELIVE's words)
- REQ-92 [state] While the exam is NEET, the "Cut off" card shall show the line "college / course". (interpreted)
- REQ-93 [always] The "Rank World" card shall show the line "marks se rank". (JEELIVE's words)
- REQ-94 [always] The "Target marks" card shall show the line "college ke liye". (JEELIVE's words)
- REQ-95 [event] When the student taps any of the three Rank cards, the system shall open the Rank tab, passing that tool so it opens directly once Rank is built. (interpreted: Rank lands in Phases 13–15 and 22)
- REQ-96 [always] Each of the three cards shall carry one refined glass object (for example a glass list for Cut off, the approved glass dial for Rank World, glass target rings for Target marks), with no cartoons.

---

## Revision 4 (owner feedback, 10 Dec 2026): Phoenix key contrast and motion, Instagram-style story boundary
The owner's words:
- "Phoenix of light view should go to dark to make contrast and vice versa. Phoenix should flap wings, circle should rotate slowly."
- "Stories should have Instagram boundary but completely complementing our UI."

**Superseded:**
- REQ-46 and REQ-47 (the Phoenix's tone) are replaced by REQ-97 and REQ-98: the whole key now contrasts with its bar.
- The "soon" stillness of the rings (REQ-28's note stays) gives way to the turning boundary of REQ-104.

Pockets for this revision:
- r4-a: inverted Phoenix key in both themes
- r4-b: Phoenix SVG split into left wing, right wing and body/tail
- r4-c: wing-flap motion
- r4-d: a slowly turning circle (rim light / ring)
- r4-e: motion pauses (Reduce Motion, Smooth Mode, background, off-screen)
- r4-f: the story gradient boundary in both palettes
- r4-g: the boundary's slow turn
- r4-h: fit and performance re-check
- r4-i: new owner screenshots and a short screen recording or frame pair

### Functional requirements
- REQ-97 [state] While the dark smoked glass theme shows, the Phoenix key shall be light: a pearl glossy glass disc with a graphite phoenix.
- REQ-98 [state] While the light pearl glass theme shows, the Phoenix key shall be dark: a smoked graphite glossy glass disc with a pearl phoenix.
- REQ-99 [always] The Phoenix shall flap its wings slowly and gracefully, with the body and tail steady. (interpreted: a soft loop of about 2–3 s)
- REQ-100 [always] The Phoenix key's circle shall rotate slowly, with a visibly turning rim light or ring. (interpreted: about one turn per 8–12 s, like JEELIVE's turning key)
- REQ-101 [state] While Reduce Motion or Smooth Mode is on, the Phoenix's wings and circle shall stay still.
- REQ-102 [state] While the app is in the background or the bar is covered by another screen, the Phoenix motion shall pause.
- REQ-103 [always] Each story ring shall carry an Instagram-style gradient boundary in Wit Cards' palette, with a thin gap between the boundary and the glass bubble.
- REQ-104 [state] While the dark theme shows, the story boundary gradient shall run ice periwinkle → violet → deep crimson. (interpreted: it echoes the dark tile tint)
- REQ-105 [state] While the light theme shows, the story boundary gradient shall run periwinkle → lavender → baby pink → soft peach. (interpreted: it echoes the light tile tint)
- REQ-106 [always] The story boundary shall turn slowly, as JEELIVE's moving ring does. (JEELIVE's mechanism)
- REQ-107 [state] While Reduce Motion or Smooth Mode is on, the story boundary shall stay still.

### Quality requirements (added)
```
Q-16 Tag: Performance.IdleMotion
     Scale: long tasks (>50 ms) over 10 s idle on Home with the Phoenix and story boundaries moving
     Meter: browser performance observer, 3 trials
     Must: 1
     Plan: 0
```
```
Q-17 Tag: Look.KeyContrast
     Scale: themes in which the Phoenix key clearly contrasts with its bar (light key on the dark bar, dark key on the light bar), out of 2
     Meter: screenshots, both themes, plus the owner
     Must: 2
     Plan: 2
```

### Revision 4 addition (owner, 10 Dec 2026): "Font should not be black, rather use Royal Red for dark and Royal Blue for light"
- REQ-108 [always] No text on any screen shall be pure black or pure white.
- REQ-109 [state] While the dark smoked glass theme shows, primary text (wordmark, greeting, titles, labels, tab labels) shall be royal red, tuned luminous enough for at least 4.5:1 contrast on the glass. (interpreted)
- REQ-110 [state] While the dark smoked glass theme shows, secondary text (subtitle lines, notes, small print) shall be a soft rose-pearl from the same red family. (interpreted)
- REQ-111 [state] While the light pearl glass theme shows, primary text shall be royal blue.
- REQ-112 [state] While the light pearl glass theme shows, secondary text shall be a softer royal blue-slate from the same blue family. (interpreted)
- REQ-113 [always] Every text colour shall keep at least 4.5:1 contrast against its surface (REQ Q-7 still applies).
- REQ-114 [always] Large text (24 px and over, or 18.66 px and over when bold) shall keep at least 3:1 contrast, and all other text at least 4.5:1 (WCAG). This lets the dark theme's large titles use a true, rich royal red. (interpreted, CTO, 10 Dec 2026; refines REQ-113)
