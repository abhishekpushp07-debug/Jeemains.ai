# Part 9 — Stories: the third feature

The new app has a third feature: **Stories**. It uses **JEELIVE's Stories mechanism exactly**: the row of round rings, the moving ring, the full-screen viewer with its cube turn, every tap, hold and swipe, the jewel cards, the lights and the motion. **Its content is new and is the new app's own**: the most important formulae and concepts of Class 11 and Class 12.

**Build it after Rank and Rapid Fire** (Parts 1–8): its top button opens Rapid Fire's Solo Sprint.

**The content is fixed.** The slides are the same, in the same order, for every student, every day. On JEELIVE a story is built from live data and changes with each 12-hour edition. **None of that applies here**: there are no editions, no daily spotlight and no rotation. The content changes only when the new app's teachers correct a slide or add one (9.4).

[[shots: s01_home_stories | JEELIVE's Stories row on Home (TEST account), under the greeting; it scrolls sideways through all nine. The moving 5-colour ring is on every story not yet opened ; s02_story_slide | A story full screen: the bars, the story's name, the jewel card, the two buttons ; s01_home_stories_340 | The same row on a small phone (340 × 720) ; s02_story_slide_340 | The same slide on a small phone]]

## 9.1 What stays the same, and what is new

| | JEELIVE (copy it exactly) | The new app |
| --- | --- | --- |
| The row | Round rings in the owner's order; the name under each (two lines kept, so the row never changes height); the built-in row is drawn until the server answers | **The same** |
| The moving ring | Five colours blended into one band, turning, with a light ray crossing now and then; still under Reduce Motion; paused off screen and in the background | **The same** |
| When a ring moves | The story was not opened in this 12-hour edition | The story still has a slide the student **has not read** (9.5) |
| The viewer | Tap right / left, hold, swipe sideways (cube turn), swipe down (close), swipe up (the top button), laptop keys | **The same** |
| The bars | One bar per slide (a story has up to four), filled by position | One bar per slide **of the chapter in front**, at most 20 at a time, filled by position the same way, and a counter `37/200` (9.3) |
| A slide's time | 5 seconds | **7 seconds for a formula, 9 for a concept.** A formula is read, not glanced at. This is the only timing that changes |
| Where a story opens | Its first slide | **The first slide not yet read** (9.5) |
| The two buttons | The slide's feature; the edition's Rank tool | **"Is chapter ka Rapid Fire"** and **"Agla chapter"** (9.3) |
| The content | Live data, editions, the owner's cards | **A fixed content file** (9.4); the row (order, names, states) comes separately, as on JEELIVE (9.7) |
| The owner | Order, names, live / soon / hidden, exam dates, pictures, cards, tap counts | Order, names, live / soon / hidden, **the 4-story or 12-story row**, tap counts (9.7) |

## 9.2 The stories

**At launch, four stories** (the owner's own example):

| id | Name in the row | What is in it | Slides |
| --- | --- | --- | --- |
| `f11` | Class 11 Formulae | The 200 most important formulae of Class 11: Physics, Chemistry, Maths | 200 |
| `f12` | Class 12 Formulae | The 200 most important formulae of Class 12 | 200 |
| `c11` | Class 11 Concepts | The 200 most important concepts of Class 11 | 200 |
| `c12` | Class 12 Concepts | The 200 most important concepts of Class 12 | 200 |

**The subject-wise row** is the owner's switch (9.7), with no new content. It has twelve stories: "Physics 11 Formulae", "Chemistry 11 Formulae", "Maths 11 Formulae", and so on for Class 12 and for Concepts. Each takes the same items, only those of its subject, in the same order. So the 200 of each class and kind are split across the three subjects, roughly 60 to 70 each. A student's reading (9.5) is kept by item, so it carries over from one row to the other.

- **Which 200:** the new app's teachers choose them: first what JEE Main asks most (the papers of 2019–2026), then NCERT's weight. **Every item is checked by two teachers before it goes live.**
- **The order in a story:** Physics, then Chemistry, then Maths; chapters in NCERT order; inside a chapter, the most important first.
- **Words:** what a student reads is in Hinglish, as on JEELIVE ("Acceleration constant ho tab"). Symbols and formulae are in standard notation.
- **The same for everyone:** guests and signed-in students see the same stories. Nothing in them is personal.

## 9.3 One slide

The body of a slide is JEELIVE's **jewel card** (`src/stories/JewelCard.tsx`): the story's two colours corner to corner, gloss on the upper half, a glint crossing, a thin running edge, the card rising as it comes. Each line is placed where JEELIVE's card has it:

**A formula slide**

- **Eyebrow** (JEELIVE's eyebrow: heavy 11, letter-spaced): subject and chapter, `PHYSICS · KINEMATICS`.
- **The formula, big**, where JEELIVE's card puts its counting number: drawn from the item's SVG (9.4), 60 points tall, or 48 on a short phone (under 760 tall, JEELIVE's own `compact` rule): the sizes of JEELIVE's counting number. A wide formula shrinks to the card's width; it is never cut. It does not count up.
- **Title:** the formula's name.
- **Subtitle:** when it applies (3 lines at most; 2 on a short phone).
- **Rows** (JEELIVE's glass rows; 3 at most, 2 on a short phone): what each symbol is.

**A concept slide**

- **Eyebrow:** the same.
- **Title:** the concept's name (two lines at most).
- **Subtitle:** the idea, in 3 lines at most.
- **Rows:** up to 3 key points.

**Around the card**

- **The head** (JEELIVE's): the story's small round icon and its name. Under the name: the chapter and the slide's place, `Kinematics · 37/200`, in white at 68% (`custom_s2Muted`), 12 points.
- **The bars:** one per slide of the chapter in front, filled by position as on JEELIVE: the ones before the slide in front are full, the one in front fills over the slide's time, the ones after it are empty. A chapter of more than 20 slides shows them 20 at a time (slides 1–20, then 21–40). What is read is shown by the ring, not by the bars.
- **The top button** (big, in the story's colour, as JEELIVE's): **"Is chapter ka Rapid Fire"**. It opens a Solo Sprint on that one chapter (one pick, subject and chapter, with the student's own card count; Part 2). When the chapter has fewer cards than the count, Rapid Fire's own note shows. A chapter that Rapid Fire's chapter list does not have plays the whole subject. **Swipe up does the same.**
- **The second button** (small): **"Agla chapter"**. It jumps to the first slide of the story's next chapter. It is not shown in the last chapter.
- Both labels fit one line on a 340-wide phone.

[[shots: s03_story_held | Holding a finger down: the bars and buttons fade away and the slide waits ; s04_story_rank_slide | JEELIVE's last slide of a story, in its Rank tool's jewel with the diamond: the same card family the formula slide uses ; s05_story_cube | Swiping sideways: the next story turns in like the side of a cube]]

## 9.4 The content file

The new app's server answers two things, both public, the same for every student and with nothing personal in them. Their shapes, with 13 correct, checked items and their drawings, are in `examples/stories_examples.json` (made by `stories_example.py` from `stories_source.json`, with `tex2svg.js` drawing each formula; all three are in the book's ZIP, next to `examples/`).

- **The row**, `GET <the new app's server>/stories`, contract `newapp.stories.row.v1`: `version`, `layout` (`four` or `subject`), `content_version`, and `items[]`, each with `id`, `name` and `state`, in the owner's order. This is JEELIVE's `GET /api/app/stories`, without editions, dates or cards.
- **The content**, `GET <the new app's server>/stories/content?have=<version>`, contract `newapp.stories.content.v1`: `{"same": true}` when the phone already has that version, otherwise the whole content (gzip on the way).

| Field of the content | What it is |
| --- | --- |
| `contract_version`, `version`, `generated_at_utc`, `content_sha256` | The contract; a number that only goes up with each new content version; when it was made; the SHA-256 of the content's canonical JSON without `content_sha256` |
| `stories[]` | Every story of both rows: `id`, `layout` (`four` or `subject`), its default `name` (24 characters at most, as JEELIVE's), `class` (11 or 12), `kind` (`formula` or `concept`), `subject` (null in the 4-story row). A story holds the live items of its class and kind (and subject) |
| `items[].id` | Stable for ever, and never carrying a number of place, for example `f11-phy-kinematics-third-equation` |
| `items[].class`, `kind`, `subject`, `chapter` | Where it belongs. `chapter` is the exact name in Rapid Fire's chapter list (`rf_chapters`, Appendix D.4) wherever one exists, so the top button finds it |
| `items[].order` | Its place among the live items of its class and kind. It sorts and is never shared by two live items. An item added later takes a number between two others (12.5, for example), so nothing else moves |
| `items[].state` | `live` or `retired`. **Nothing is deleted:** a slide taken out is retired, as in the feed (Part 5.4) |
| `items[].name` | The formula's or the concept's name |
| `items[].latex`, `svg`, `spoken` | A formula as LaTeX, as written and checked by the teachers; its drawing, a self-contained SVG made once from the LaTeX on the server when the content is built (MathJax, every glyph inside), kept inside the item; what a screen reader says |
| `items[].when` | A formula: when it applies. A concept: the idea |
| `items[].rows` | `[{title, sub}]`: a formula's symbols, or a concept's key points |
| `items[].sha256` | The SHA-256 of the item's canonical JSON without its own `sha256` (keys sorted, no spaces, UTF-8, as in the feed). It covers the drawing, which is inside the item |

- **The phone draws the SVG** with `react-native-svg`. So a formula looks the same on Android, on an iPhone and in a browser, and needs no network.
- **The app ships with a copy of the content**, so Stories work offline from the first open. When the row's `content_version` is newer than the phone's, the phone asks for the content, checks every checksum, and only then uses it. A copy that does not check out is never shown.
- **A new version only corrects or adds.** It never reorders anything without a reason and never changes by the day.

## 9.5 Read, and where a story opens

- **A slide counts as read once it has been in front for 2 seconds**, the time a finger holds it included (holding is reading). Tapping quickly past it does not count.
- What is read is **kept on the phone only**, by item id, as JEELIVE keeps its marks (`stories.seen.v2`, phone only). Nothing goes to any server.
- **The ring moves while the story has a live slide not yet read.** It turns grey once every slide is read. An item added later makes it move again.
- **A story opens on its first slide not yet read**, in order. When everything is read, it opens on slide 1.
- Tap left on a story's first slide goes to the story before it; tap right on the last slide goes to the next story, or closes after the last one. This is JEELIVE's rule.
- The viewer draws only the story in front and its two neighbours (JEELIVE's rule), and inside a story only the slide in front and its neighbours, so 200 slides cost nothing.

## 9.6 The mechanism, number by number (copy exactly)

From JEELIVE's code (`src/stories/`, every file in Appendix A; `backend/stories.py` in Appendix B):

- **The row** (`StoriesRail.tsx`): the ring 68 across with a face of 62 (`RING = 64`: the ring `RING + 4`, the face `RING - 2`), each item 78 wide, the name under it in 11.5 points, two lines tall always. Unread: semibold in the page's ink. Read: regular, muted, with a grey 2-point ring. The coming-soon badge "JALDI" is gold, heavy 9 points. A ring's spoken name: "`<name>` story", then ", jaldi aa raha" and ", nayi" when they apply.
- **The moving ring** (`Ring.tsx`): the five colours `custom_storyRing1`–`5` (`#FEDA75`, `#FA7E1E`, `#D62976`, `#962FBF`, `#4F5BD5`) in one gradient disc, the face covering its middle, leaving a band 3 points wide. One turn in 4 seconds. The light ray: every 3.6 seconds, crossing for 0.32 of that, each ring 0.09 later than the one before it, like a wave along the row. A gloss lies on the face. One clock serves all the rings. It stops when the screen is not in front or the app is in the background, and never starts under Reduce Motion (the ring then stands still, same colours).
- **Opening and closing** (`Viewer.tsx`): the viewer fades and grows in over 250 ms, from 0.92. Swiping down moves the whole sheet: it rounds its corners and shrinks towards 0.85, and the dark behind it fades. It closes past 120 points or a fast flick (900 points a second), and springs back otherwise. The close button "Story band karo" sits top right, 44 × 44. On a laptop: arrows move, Escape closes.
- **Moving** (`Viewer.tsx`): a tap (300 ms at most) on the left 30% of the screen goes back, anywhere else forward. A hold of 220 ms pauses; the bars and buttons fade out in 150 ms and come back when the finger lifts. Any finger down pauses the bar. A sideways swipe turns the cube, which feels heavy past the first and last story (0.3). It moves on past 0.3 of the width or a flick of 500 points a second. The spring is damping 20, stiffness 180, mass 0.8. A swipe up of 80 points presses the top button. Screen readers get "Agli slide" and "Pichhli slide".
- **The cube:** perspective three widths. Each side turns about its shared edge, up to 90°. Under Reduce Motion it is a plain slide sideways.
- **The page** (`StoryPage.tsx`): bars 3 points tall with 4 between them, white filling over a faint white track. The fill is linear and keeps its full time even under Reduce Motion (otherwise the viewer would race through). It stops while a finger is down and starts the slide again when its story comes back in front. Behind everything is the story's deep two-colour world (never black) with two soft lights drifting (`Glow.tsx`): 340 points each, 14 seconds one way and 1.3 times that for the other, at most 42% strong, still under Reduce Motion and on any story not in front.
- **The card** (`JewelCard.tsx`, `SlideCard.tsx`): it rises 12 points while fading in over 220 ms, only on the story in front. Its room runs from 72 below the top inset to 144 above the bottom inset, so it always ends above the buttons. A short phone (under 760 tall) gets the smaller sizes.
- **The buttons:** the top one 56 tall, the second 48, both pill-shaped. A finger on them holds the slide, and a tap on them never counts as "next".

**Each story's look:** JEELIVE's own families (Part 7; exact colours in `theme.ts`):

| Story | Its world, ring lights and jewel | Icon |
| --- | --- | --- |
| Class 11 Formulae | Friends' teal and gold (`arena.tealHi`, `arena.gold`, jewel `teal`) | `function-variant` |
| Class 12 Formulae | BITSAT's navy and cyan (`custom_btDeep`, `custom_btAccent`, `custom_btMid`) | `function-variant` |
| Class 11 Concepts | Wing Fire's orange and gold (`custom_wfDeep`, `custom_wfGold`, `custom_wfMid`) | `lightbulb-on-outline` |
| Class 12 Concepts | JEE Advanced's violet and gold (`storyFx.advViolet`, `storyFx.advGold`) | `lightbulb-on-outline` |

In the 12-story row, every story takes the look of its class and kind; its subject is in its name and in the eyebrow. The icons are Material Community Icons, the set JEELIVE uses.

## 9.7 The owner's page

The new app gets its own page, like JEELIVE's `/api/owner/stories`:

- Order, name (24 characters at most) and state of every story. **live** opens it. **soon** shows the ring with the gold "JALDI" badge and one slide: the story's name with JEELIVE's gold "IT'S COMING SOON" pill, no date, no picture, no button. **hidden** keeps it out of the row.
- **The row:** 4 stories or 12 subject-wise (`layout` of the row, 9.4). A phone sees a change within a minute, the next time the row is read. A viewer already open keeps the row it opened with, as on JEELIVE.
- **Counts by day:** stories opened, top buttons and second buttons pressed. Never a student: JEELIVE counts only the story and the button (`POST /api/app/stories/tap`), and nothing when the student has turned analytics off.

[[shots: s06_story_soon | A coming-soon story on JEELIVE: the gold pill (the new app's soon story keeps the pill, without a date or picture) ; s07_home_seen | Back on Home: the opened stories' rings are grey, the rest still move ; s06_story_soon_340 | The coming-soon story on a small phone]]

## 9.8 Done when (Stories)

- [ ] The row, the ring and the viewer as in 9.6, at 390 × 844 and at 340 × 720, with Reduce Motion resting.
- [ ] The four stories of 9.2, 200 checked items each. The 12-story row from the same items.
- [ ] Formulae drawn from SVG, the same on Android, an iPhone and the web; screen readers read `spoken`.
- [ ] Opens on the first slide not read; 2 seconds count as read; the ring grey only when all are read.
- [ ] "Is chapter ka Rapid Fire" opens that chapter's Solo Sprint; "Agla chapter" jumps; swipe up = the top button.
- [ ] Works offline from the first open; a new content version loads whole or not at all; nothing deleted (retired).
- [ ] The owner's page of 9.7; counts without any student.
