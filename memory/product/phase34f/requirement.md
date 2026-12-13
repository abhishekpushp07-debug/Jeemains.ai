# Phase 34f (FINAL MODEL, owner-confirmed 12 Dec 2026): Chapter Stories

Owner: "Topic = chapter… name will be chapter only. Topic is inside that chapter. Topic is what becomes stories in a beautiful way. With a pause button on each tap of story." · "It works the same way as Instagram, where a user uploads 20 stories and they show inside one story of his profile, tap after tap; each tap has a pause button and a 1-minute timer. The timer will not be shown." · "Beautiful, aesthetic, and a black background for stories so reading becomes easier."

## Model (exactly like Instagram)
| Instagram | Wit Cards |
|---|---|
| A profile's story ring | A **topic** of the chapter (the chapter's numbered topics, e.g. 4.5 Newton's Second Law). Word "chapter" stays for the chapter; we never call the chapter a topic. |
| The 20 stories a user uploaded | That topic's **Wit Cards**, one per tap (segment). |
| Next profile's story | The next topic of the same chapter (cube turn). |

## Chapter page
- **Story rail at the top** (horizontal rings): one ring per topic that has Wit Cards: a round thumb (first card's diagram or formula, else a water-glass monogram with the topic number), short topic name below. Ring = exam water gradient (JEE teal → peach, NEET pink → teal) while it has unseen cards; soft grey when all seen. Topics with no cards are not in the rail (they stay "Soon" in the list below). The rail scrolls to the first ring with unseen cards. "Start Wit Cards" opens the first unseen card. The topic list below stays as the overview; tapping a topic row opens its story.

## Story viewer (34b engine reused)
- **Black background** (true black, `#000`), so reading is easy, in both app themes. A faint exam glow at the top edge only (JEE peach, NEET blush), very subtle.
- **Card face for stories:** the Wit Card content on black: white title and body text, formulas with the white SVG variant, diagrams on a soft pearl plate (they are drawn for light backgrounds), section bands as calm dark-glass bands with their colour marker (shortcut green ⚡, insight amber, trap coral). Comfortable reading size; long cards scroll inside the face.
- **Top:** one thin segment per card of this topic (done = white, current = white outline/solid without a filling countdown, upcoming = faint); topic name, chapter name small; **a pause / play button** (always visible, top-right next to X). **No timer or countdown is shown.**
- **Timing:** each card moves on by itself after **60 s** (hidden). Pause button or hold = paused (until play / release). Scrolling a long card resets the 60 s. Tap right = next card, tap left = previous card; after the topic's last card the next tap (or the 60 s) **cube-turns to the next topic's story**; swipe left/right = previous/next topic; swipe down / X = close back to the chapter page at the same rail position.
- **Star** (favourite) on each card as today.
- **Small joys:** at the end of a topic a quick "Topic done ✓ 3 / 7" chip during the cube turn; at the end of the chapter's last topic a calm finish card on black ("Chapter complete · 10 / 10 seen", soft pearl shimmer, light confetti that is off under Reduce Motion) with **"Is chapter ka Rapid Fire"** and **"Agla chapter"**.
- **Seen:** a card counts as seen after 2 s on screen; existing Wit Cards seen sync (account + guest merge); rings and chapter progress update live.
- Reduce Motion: no cube (flat cross-fade), no confetti; pause / timing unchanged.
- Favourites keep the current deck view.

## Quality
- Q-340 Delight (owner): shots + a short gif of rail → story → next card → next topic → finish, JEE + NEET, light + navy app themes.
- Q-341 Speed: ring tap → first card ≤ 250 ms (Plan 150), next card ≤ 80 ms (Plan 50), CPU 4× production export. Size ≤ +20 KB.
- Q-342 Isolation: Home / Rank / Colleges / Rapid Fire 0 px (34g disc excepted); earlier tests pass. Q-343 Layout: nothing cut at 340; contrast passes on black.

## 34g: Phoenix comes alive — unchanged (see the earlier section in git history / previous brief)
The Quiz disc's phoenix flaps its wings (~1.6–2 s loop with a small bob) and the disc rim is a slowly rotating fire-colour boundary (~6 s per turn); UI-thread only; paused in background; still under Reduce Motion / Smooth Mode; only the disc changes.
