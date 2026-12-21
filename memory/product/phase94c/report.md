# Phase 94c: Match UI v5, the owner's "pyara" look + timed rounds (rules 2.0.0 UI, local adapter)

Owned files only: `app/match/*`, `src/match/ui/*`, `src/match/state/*`. No engine/backend edits. No new library: react-native-reanimated 4.7.1, gesture-handler 3.3.0, react-native-svg and expo-linear-gradient were already installed.

## What was built
| Area | Files | Notes |
|---|---|---|
| World | `ui/world.ts`, `ui/World.tsx` | `WorldScreen` reads the exam from prefs: NEET is baby pink (`#FDEDF4 → #FAD6E6 → #F6C2DA`), JEE is very light teal (`#ECFBF9 → #D6F3EF → #BEEAE5`). One token set per world; the two differ only in tint and accents. A single still SVG draws the 4 flowing wave lines (doubled) and 16 bubble droplets (radial body, bright rim, top-left specular crescent, bottom-right glint), several hugging the left/right board edges. No per-frame work. The app palette is re-inked (light scheme + world inks/accent CTA), so setup cards and CTAs follow. |
| HUD | `ui/game/Hud5.tsx`, `ui/game/HudV5.tsx` | **Top row:** "LEVEL n" (bold berry/teal) and 5 glossy SVG hearts (gradient, highlight, speck); a lost heart drains, its fill sinking over 650 ms. Centre: small-caps SCORE, the huge score in the deep accent with a white highlight edge, and BEST. Right: TIME (purple) and MOVES (magenta in NEET, deep teal in JEE) badges with a gradient disc, ring, white inner rim and small-caps label in the top of the ring. TIME's ring depletes continuously on the UI thread (a linear `withTiming` on an animated SVG `strokeDashoffset`) and pulses in the last 5 s. **Second row:** glossy accent hint button (bulb), "**n** tiles left" (n in accent) over a gradient bar on a pale track (animated), 3 stars (grey until earned), and undo ↺ and help ? as white glass circles. A "+15s" bubble rises into TIME. |
| Board | `ui/Board.tsx`, `ui/game/GameBoard.tsx` | Frosted container in the world tint with a 2 px white rim overlay and a soft tinted glow. 5×5 inset rounded-square cells, slightly deeper, with inner shading (top shade → clear → bottom light). Tile geometry is unchanged from v4.2, so the 12 px fit and the circle/square rules hold. |
| Tiles | `ui/Tile.tsx` | Candy gloss: strong top-left specular arc, speckle highlights top-right (dash + dot), top sheen, darker bottom, bright rim (anchors: a 2.2 px white ring + hue glow). Text is white bold with a soft dark outline; the symbol is white, top-left. The anchor count is a **gold pill ×k** at top-right, straddling the rim (shown from k ≥ 1, as the reference) with a tick-up pop. The hint glow is a pulsing gold halo. |
| Status line | `Hud5.tsx` `StatusLine` | Icon in a white glass circle, small-caps title (READY, TILE MOVED, MATCHED!, TRAP, LIFE LOST, +15s, HINT, UNDONE) and the tip: L ≤ 20 "Bring matching colours side to side", L ≥ 21 "Match each fact to its formula". |
| End of round | `ui/game/Results.tsx` | **Cleared:** bubble burst (14 droplets, UI thread), stars fill one by one (350 ms apart, soft spring), score with time bonus, BEST, then **Next level** (`match-next`, primary) and **Replay** (`match-again`). **Failed:** 5 empty hearts, **Try again** (`match-again`), learned sets shown. "Not finished" is hidden on a cleared round (adapter decks only). |
| Setup | `ui/setup/MatchSetup.tsx` | Wrapped in `WorldScreen`: same gradient, waves, bubbles and accents. |
| Help | Overlays `COACH` | The help ? opens the how-to cards, plus a "Beat the clock" card. The timer pauses while they are open. |

## Motion ("butter")
- **Slides:** `withSpring` with `dampingRatio: 1` (critically damped, no overshoot), duration 187–238 ms for 1–4 cells (`170 + 17 × cells`) on the UI thread.
- **Absorb:** the fact glides into its anchor, stretching along its travel (1.14 / 0.88) then squashing as it pours in (0.5 / 0.42) and fading. There is a ripple in the anchor's hue (existing Ripple, fast), the anchor itself gives a 1.05 pulse, and the gold pill ticks up (1.35 → spring 1).
- **New tiles:** pop in (0.85 → 1, spring dampingRatio 0.62) with a fade.
- **Bumps:** a 1.6 px nudge, springing back.
- **Hearts** drain smoothly; the **timer ring** depletes continuously.
- **Input never blocks:** swipes apply immediately unless one landed < 150 ms ago; then one is queued (a newer swipe replaces it), so at most 1 ahead.
- **Reduce Motion:** fades only (positions set instantly, no scale/stretch).

## Timed rounds: the interface and the adapter seam (`src/match/state/round.ts`)
- **The interface** is what the play screen renders, returned by `useMatchGame(...).round`: `{ baseMs, limitMs, leftMs, running, timeouts, lives, undoLeft, canUndo, hintLeft, hint, tiles {total,left,cleared}, score, best, status, outcome, source, info, moveMs }`. Actions: `undo()`, `hint()`. On round end, `Result.round = { outcome, stars, score, timeBonus, best, nextLevel, livesLost, leftS }`.
- **Pure rules:**
  - `timeLimitS(L) = 29 + L`; `TIMEOUT_BONUS_MS = 15000`; `HINT_COST = 10`; `UNDOS = HINTS = 1`.
  - `deckOf(s, info)` returns the server's `deck_set_ids`, else the first `cap` anchors dealt.
  - `tilesOf` counts the deck's facts not yet absorbed.
  - `starsFor`: ★★★ for 0 lives lost and ≥ 50% of the base time left; ★★ for ≤ 1 life lost; ★ otherwise.
  - `undoable`: no trap or rescue in the last move.
  - `pickHint`: a fact whose anchor is on the board, deck first.
  - Time bonus: +2 per whole second left on clear. Next level: +1 on clear, same on fail.
- **Clock:** `useRoundClock` counts only while running (phase playing, no pause sheet, no help/coach, app active via `AppState`), stops exactly where it was, fires `onTimeout` when elapsed crosses the limit, and re-renders once per displayed second. `moveMs` logs per-move elapsed ms (the 2.0.0 deltas).
- **Local adapter (today):** time-outs cost a life locally (`lives = s.lives − timeouts`) and add +15 s; the hint's −10 is a local score adjustment; undo restores the pre-move session snapshot and truncates the 1.0.1 move log (so the server replay stays valid). The round ends when the deck is cleared or lives reach 0; the level is saved +1 on clear (non-practice). The 1.0.1 log is still submitted and server-verified as before.
- **Switching to the real engine** is small and contained:
  1. `startSession` already maps `time_limit_s, deck_set_ids, round_no, best, rules_version` into `RoundInfo` (`useMatchGame.begin`).
  2. `source(info)` flips to `"server"` when `rules_version` is 2.x and `time_limit_s` is present.
  3. In `useMatchGame`, on `"server"`: log time-outs/undo/hint as engine moves (`T`/`Z`/`H` with the `moveMs` deltas) instead of the local `adj`/`timeouts`/snapshot; take lives/score from the session; and take `stars`, `cleared`, `next_level`, `best` from the `finish` response into `Result.round`.
  4. The UI (`HudV5`, `Results`, `StatusLine`) needs no change.

## Verification (dev preview unless stated; JSON in `phase94c/`)
| Check | Result |
|---|---|
| JRN-94c01/02 world + HUD | JEE `match-world-teal`, NEET `match-world-pink`; LEVEL, 5 hearts, SCORE, BEST, TIME, MOVES, hint, tiles-left + bar + 3 grey stars, undo, help all present (`check_board.json`). Board square at 340/390/430 (332/382/422), no horizontal overflow, 0 page errors. |
| JRN-94c03 timer (`check_timer.json`) | L17 starts at 46 s and counts down. Help open 3 s: frozen; pause 2.5 s: frozen; background (visibilitychange) 3 s: frozen; each resumes where it stopped (JRN-94c13). |
| JRN-94c04 time-out (`check_timeout.json`) | lives 5 → 4, TIME 45 → 59 s (+15), status "+15s", the bubble floats into TIME (`timeout_plus15_NEET.png`). |
| JRN-94c05 clear (`check_cleared.json`) | ★★★ (0 lives lost, 28 s left), time bonus +56, BEST updated, next level L 2 (+1), Next level + Replay. |
| JRN-94c06 fail (`check_failed.json`) | 5 time-outs: OUT OF LIVES, empty hearts, level same, Try again, learned shown. |
| JRN-94c07 undo (`check_undohint.json`) | moves 2 → 1, then "Undo unavailable". After a forced trap (`check_traprefuse.json`): toast + frost, status TRAP, undo refused. |
| JRN-94c08 hint | score 0 → −10, fact + anchor glow (`match-tile-0-1-hint`, `match-tile-1-0-hint`), "Hint used" (disabled). |
| JRN-94c12 tips | L9 "Bring matching colours side to side"; L25 "Match each fact to its formula". |
| JRN-94c14 lab | /match-lab renders (square board, 0 errors). Production gate: `/match` and `/match/play?…` end on `/home`, board 0. |
| Perf (prod web, `prod_checks_v5.json`) | Final build: **6 of 6 runs × 30 swipes on a 20+ tile board: 0 dropped frames, longest frame 17 ms**. Tap Play → board 820–826 ms. Before the clock fix (the board re-rendered on every 200 ms tick), 2 of 9 runs had a stall (33 dropped / 283 ms; 4 dropped / 83 ms); fixed by a stable board prop and once-per-second clock renders. The perf boards are L1 from setup (fresh storage), crowded to 20+ tiles mostly by ice. |
| Bundle | Total JS 4,489,052 B vs v4.2 4,445,567 B (+43,485). The Match modules are **58,838 → 85,593 B (+26,755)**; the remaining ~+16.7 KB is from other agents' parallel non-Match changes (22 frontend files). The prod JS contains no dev seams (`__matchAuto`, `__matchTimeout`, `findTrap`, `match-dev-force-trap`). |
| tsc / eslint | 0 / 0 |

**Not done / caveats:**
- The independent testing agent is not in this builder's toolset; the orchestrator must run it on JRN-94c01..14.
- JRN-94c09/10 (tampered logs, set rotation) are server-side and wait for the 2.0.0 API.
- Today's engine keeps dealing sets after the deck is complete; the adapter simply ends the round there. The "Sets learned" count can exceed the deck when a dev auto-play chunk overshoots.
- NEET has no Match content in the catalog yet: setup lists "Coming soon", and the NEET shots use the JEE Laws of Motion pack in the pink world.
- The dev **Force trap** now searches L60/45/35/80/95 (the Chemical Bonding pack grew from 45 to 103 sets, and L60 alone no longer seats a trap).

## Shots (`phase94c/shots/`)
- `board_NEET_390` (L17), `board_JEE_340/390/430` (L9), `timeout_plus15_NEET`;
- `round_cleared_burst_NEET` + `round_cleared_stars_NEET`, `round_failed_NEET`;
- `setup_NEET`, `setup_JEE`, `hint_glow_JEE`, `prod_perf_board_20plus_v5`.

## Side by side: our NEET board vs `owner_ref_pink_L9.webp`
| Reference element | How it is matched |
|---|---|
| Baby-pink vertical gradient | `#FDEDF4 → #FAD6E6 → #F6C2DA` (top light, bottom deeper), full screen behind everything. |
| Faint flowing white wave lines | 4 cubic waves across the screen (1.6/1 px, 0.62 white), each with a thinner echo 10–19 px below. |
| Translucent bubbles, varied size, specular highlight, soft rim; some at the board edges | 16 SVG droplets (r 5–44): radial body (clear centre → pink tint → white edge), 0.7 white rim, top-left crescent, bottom-right glint dot; 9 sit at x ≤ 6% or ≥ 94%, beside the board. |
| "LEVEL 9" bold dark berry | Geist Bold 17 (15 at 340), `#5E0F37`, +0.6 tracking. |
| 5 glossy hearts below | SVG hearts with a pink→magenta gradient, a top-left highlight stroke and a speck; 20 px at 390. A lost heart drains to a hollow outline. |
| Small-caps SCORE, huge berry score, "BEST 1,350" | 10.5 px bold with 1.6 tracking; score in Geist Bold 46 at 390 (`#8C0E49`) with a white highlight edge; BEST in thousands format. |
| MOVES round badge, magenta ring, label inside the top of the ring | 60 px disc (gradient `#E0478D → #A80F58`), 4.5 px ring, white inner rim, top gloss, "MOVES" label in the ring top, white bold value with a soft shadow. |
| TIME badge, purple (L17 ref) | Same badge in purple (`#A35BEA → #6E22B8`); the white ring depletes continuously and pulses in the last 5 s. |
| Glossy magenta round hint button with a bulb | 46 px accent gradient disc, white rim, top gloss, white bulb line icon. |
| "15 tiles left", 15 in magenta | Bold 15; the number in the accent `#C8176A`; "tile" for 1. |
| Gradient progress bar on a pale track | 8 px track (white 0.78 with a white border), fill `#C2185B → #F27AAE`, animated. |
| 3 grey stars at the bar's right end | 15 px SVG stars `#A6949D` above the bar's right end; gold `#F5B921` when earned. |
| Undo ↺ and help ? white glass circles with a soft shadow | 44 px white 0.88 circles, white rim, top gloss, soft shadow; ↺ line icon and bold "?" in berry. |
| Big rounded frosted board, white inner rim, soft glow | Board `rgba(250,215,231,0.8)`, radius 22, 2 px white rim overlay, glow `0 6px 26px` pink. |
| 5×5 inset rounded-square cells, deeper pink, soft inner shading | Cells `#EDB8CF`, radius 20%, top-shade → clear → bottom-light gradient. |
| Circle anchors, rounded-square facts | As in v4.2 (geometry unchanged): anchors are perfect circles (the misfit list's anchors render as rounded squares with a ring badge), facts are 20% squares. |
| Candy gloss: top-left specular arc, top-right speckles, darker bottom, bright rim | Top-left arc (2.5 px white 0.62 border arc), sheen gradient, a speck dash + dot top-right, a bottom shade gradient, an inner white rim; anchors have a 2.2 px white ring + hue glow. |
| White bold text with a dark soft outline | White, Geist Semibold (facts) / Bold (anchors), text shadow `rgba(30,0,25,0.62)` r 2.5. |
| White symbol top-left | The tile symbol is white top-left (facts in the corner; circles in the cap row's left). |
| Gold "×2" pill top-right on anchors | Gold gradient pill (`#FFE88A → #F6BF2A → #E09A0C`), white border, dark-brown bold "×k", straddling the top-right rim; pops on each absorb. |
| Status line: icon in a glass circle, "TILE MOVED", tip | 44 px white glass circle with the status icon; small-caps 13 px accent title; 14.5 px tip (2 lines max). |
| Category tabs (Bollywood/Politics/Cricket) at the top of the ref | Not copied: our header keeps back, the chapter title and pause; subjects are chosen in setup. |
| Ref density (14 tiles at L9) | Our boards are sparser at low levels: today's engine deals the 3-anchor deck gradually. The 2.0.0 engine deals the full deck. |

## Real engine wiring (rules 2.0.0)

**What changed** (only `app/match/*`, `src/match/ui/*`, `src/match/state/*`; no engine or backend edits)
- `useMatchGame.ts` now runs online rounds on the real engine: `startRound(config, sets)` uses the `config` and `sets` from `POST /sessions` (`rules_version: "2.0.0"`). `step` handles each U/D/L/R/Z/H entry, `tick` runs every 250 ms (time-out = −1 life, +15 s), and `finishRound` ends a round on Done or Quit. The v5 local adapter is no longer used for online play.
- RoundLog: every entry is logged as a whole-ms delta ≥ 80 ms. The first delta is measured from round start. Timeouts are logged as the index of the next entry, or `moves.length` for the tail. The run clock (`useRunClock`) stops while paused, while help is open and while the app is in the background. A swipe that arrives under 80 ms is held, and only one entry is ever held.
- Finish sends `POST /sessions/{id}/finish {log}`. Results show the server's score, stars, best, time bonus and `next_level`. If the server and the client differ, a quiet "your phone said …" note appears. The saved level only changes from `next_level` on a server-cleared online round.
- Offline: the round uses the cached pack and a local deck, shows "Practice · not scored", is never submitted and never changes the saved level.
- Polish:
  1. Vector arrows now render through `VecText` in the learned chips, peek and hold sheet, which removes the stray "(Ĩ)". Narrow letters (I, l, i, j, t, f, 1) get a smaller, higher arrow so it clears the parentheses. Proof: `shots/vec_parens_real.png`, which shows "Impulse (I⃗)" and "F⃗AB = −F⃗BA".
  2. On tall phones the HUD, board, status line and learned strip are now one block (`match-play-block`) centred vertically. Cells stay 1:1.
  3. Opening deal tiles pop in about 25 ms apart in a diagonal wave (capped at 24 steps). Only deals of more than 4 tiles are staggered.

**Journeys against the real API**
| Journey | Result |
|---|---|
| 94c01/02 | Teal and pink boards from real decks: `board_JEE_340/390/430_real.png`, `board_NEET_390_real.png`. The opening deal is 14 tiles (≈56%). |
| 94c03 | The server returned `time_limit_s` 46, 47 and 48 for L17, L18 and L19. The UI timer read 45 after about 1 s, then 42 after 3 s more. |
| 94c04 | A time-out drained one heart, the clock went to the +15 s window, play continued and the "+15s" bubble showed (`timeout_plus15_NEET_real.png`). |
| 94c05 | Cleared in real time: 3★, score 153, time bonus +32 (16 s left), "Verified by the server: equal to your game", next level L2 (`round_cleared_*_NEET_real.png`). |
| 94c06 | Failed after 5 real time-outs (about 92 s of waiting): verified by the server and equal, level unchanged, "Try again" offered (`round_failed_NEET_real.png`). |
| 94c07/08 | Undo worked once, then was spent. Undo right after a forced trap was refused. Hint glowed one fact and its anchor, cost 10 points and was then spent. |
| 94c09 | Tampered logs were rejected with HTTP 422 `bad_timer`. Delta < 80: "deltas must be integers >= 80 ms". A dev clock jump (round clock > wall clock, `tamper` mode): the UI shows "Not verified". Genuine rounds came back verified. |
| 94c10 | Server rounds 0–2 at L17–19 drew different decks. Unfinished set …052 came back in round 2. |
| 94c11 | Production web on the opening board (14 tiles), 3 runs × 30 swipes: **0 dropped frames, longest frame 17 ms** each run. The opening pop-in wave also had 0 dropped frames and a 17 ms longest frame (`prod_checks_real.json`). |
| 94c12 | Status tips unchanged from v5. |
| 94c13 | The timer stopped during help (42→42), pause (40→40) and background (39→39), and resumed from the same value each time. |
| 94c14 | Production cannot reach `/match` or `/match/play` (both redirect to `/home`). The lab still renders. The 1.0.1 replay was not re-run in this pass; the engine itself was not touched. |

**Notes**
- Rounds are now short at L1: random swipes often clear or lose a round before the board reaches 20 tiles. So 94c11 was measured on the real full opening board (55–70% filled), not on a 20+ tile board.
- An earlier perf attempt was skewed by 4 backend sweep processes running at the same time (load average about 13): up to 75 dropped frames. The clean rerun above was done with load average about 1.9. A tick does not re-render the board: the session object stays the same, so only the HUD changes once per second.
- Earlier in this pass the server's replay disagreed with the TS engine. The TS engine said "cleared"; the server said not over, or gave `bad_moves`. The log is in `divergence_log.json`. At 15:44 the same check (`tools/divergence_repro.cjs`, seeds 7–9 at L1 and 3–4 at L45) agreed on every run.
- Type check: 0 errors. ESLint (`src/match`, `app/match`): 0 errors.


## v5.1 vivid ("bahut feeka" → jelly candy)

I compared the `_real` shots against `phase94b/ref/owner_ref_pink_L9.webp` / `_L17.webp` and changed only `src/match/ui/*` (no engine, backend or new library work). The gradients use `expo-linear-gradient` and `react-native-svg`, which the glass primitives already use. There are no blur views.

**Tiles (`Tile.tsx`, `colours.ts`, `tileText.ts`)**
- **Palette:** a new vivid palette, set as hi (pastel) / mid (saturated) / lo (deeper) / shade (outline):
  - lime A6D52F, electric purple B25AEE, cobalt 4F75F3, hot magenta EE3FA2, candy red F2475A, golden F6C626, cool silver ABB7CA, turquoise 17C6C2, emerald 2CC86B.
- **Body:** a diagonal gradient from pastel top-left to the saturated middle to a deeper bottom-right. A light inner edge, depth low in the tile and light bouncing up its bottom edge make it look lit from within.
- **Highlights:** a big soft specular cap top-left (about 72% × 42% of the tile), plus a sparkle dash and dot top-right.
- **Halo:** a halo in each tile's own colour. Anchors get a stronger glow and a crisp 3 px white ring.
- **Shape:**
  - Facts are puffy squircles with radius 0.32 of the side. A fact steps down to 0.26 or 0.20 only where 0.32 would push its text under 12 px. Corner marks sit further in to match.
  - `tools/radius_audit.ts` checked all 6,294 facts in 48 packs, with and without the symbol (12,588 layouts):
    - at 340 px: 96.0% get r 0.32, 2.9% get 0.26, 1.1% get 0.20;
    - at 390 px: 99.7% get r 0.32;
    - **0 facts are newly under 12 px** (22 at 340 and 10 at 390, the same as v4.2).
  - Anchors stay circles. Square-fallback anchors use the same radius steps.
- **Text:** white bold with a dark outline in the hue's shade. On web this is a crisp 1 px ring of 8 stacked text shadows plus a soft drop shadow. On native it is one tight text shadow.
- **Fix — web shadows:** react-native-web builds `box-shadow` per style object. Shadow properties split across objects had been rendering as **black** halos, or as glows with zero radius. This was already the case in v5. All shadow properties now sit in one object with their colour, for tiles, HUD buttons, badges and tabs.

**Board (`Board.tsx`, `world.ts`)**
- The panel is bright white frosted glass with a 2.5 px white rim, a white light gradient and a pink or teal outer glow (`0 8px 30px`).
- Empty cells are a deeper rose (NEET E8A3C5) or teal (JEE 93D6CE). They have a top inner shadow, a lit bottom lip and radius 0.30.
- **Under a circle anchor the cell slot fades out** (140 ms), so the panel shows round the circle as in the reference. It fades back in (180 ms) when the anchor leaves.

**Background (`World.tsx`)**
- NEET is a richer pink: FFE6F1 → FBCBE0 → F5AECF, with a light glow at the top and deeper pink (EC8DBA) in the lower corners.
- JEE stays very light teal (EEFCFA → B6E9E2, corners 8ED7CE) with the same depth.
- Both have two big soft swirl ribbons and 21 bubbles (up from 16), many larger and with crisper highlights.

**Buttons and HUD (`Hud5.tsx`, `HudV5.tsx`, `world.ts`)**
- Hint: a saturated three-stop gradient with a white rim and a highlight cap.
- Undo and help: bright white glass circles with a soft shadow in the accent colour.
- TIME and MOVES: a gradient disc inside a thicker coloured ring (6.5 px). TIME's white depleting arc runs on that ring. Each badge has a white outer rim, a highlight cap on the upper half and the small-caps label inside the top.
- Hearts are glossy candy hearts (three-stop gradient, large specular stroke and dot).
- The progress bar is a saturated gradient with a glossy top line, in a white-rimmed 11 px track.
- Stars are glossy gold gradients with a glint when earned, and soft grey with a white edge otherwise.
- The LEVEL number is bold in the deep accent colour; SCORE stays deep.
- Primary pills (Next level) use the saturated world gradient with its glow. Secondary buttons stay white glass.
- A new `accentText` token (NEET 970B51, JEE 056A70) keeps small accent text at 4.5:1 or more on the world: the "n" in "n tiles left", status titles and the results eyebrow. The old accent measured 3.3–3.6:1.

**Subject tabs (`game/SubjectTabs.tsx`, `PlayScreen.tsx`, `useMatchGame.ts`)**
- The reference's glossy pill row now sits above the HUD, and above the results card. It shows the exam's subjects: JEE has Physics / Chemistry / Maths; NEET has Physics / Chemistry / Botany / Zoology.
- **Active** = the subjects the next round deals from: a saturated gradient with a white icon and label. **Inactive** = white glass. A subject with no chosen chapter is dimmed and cannot be tapped.
- On narrow screens with NEET's four tabs, the icons are dropped and Chemistry reads "Chem.".
- With several subjects chosen, tapping one sets `setDeal` (a ref). **Only the NEXT round** (Next level / Replay / Try again) deals from that subject's chosen chapters; the current round plays on. A note reads "Next round: Physics only · tap it again for all", and tapping again goes back to all.
- Multi-chapter sessions are unchanged when no tab is tapped.
- `check_tabs_v51.json` ran a game with Laws of Motion and Structure of Atom:
  - before: physics and chemistry selected, maths not;
  - after tapping Physics: only physics selected, and the board stayed up;
  - the next round's `POST /sessions` was `{chapter_id: jee-phy-11-laws-of-motion, level 5, rules_version 2.0.0}`;
  - tapping again restored both.

**Contrast** (`tools/contrast51.py` → `contrast_v51.json`)
- Method: rendered pixels on 8 live boards (NEET and JEE × L17 and L45 × 2), at device scale 2.
  - The glyph and outline masks are exact: A/B/C screenshots with the ink hidden, then the outline hidden.
  - **Ink vs outline** is the white ink against the outline ring touching it: the ring's median is the minimum over lines, and its 75th percentile is the conservative figure.
  - **Ink vs body** is what the text would face with no outline at all.

| hue | lines | ink vs outline (min) | ink vs outline p75 (min) | ink vs body alone (min / median) |
|---|---|---|---|---|
| blue | 6 | 14.57 | 14.57 | 1.88 / 2.59 |
| gold | 50 | 8.8 | 8.8 | 1.0 / 1.22 |
| green | 22 | 10.5 | 10.5 | 1.01 / 1.48 |
| lime | 11 | 8.78 | 8.78 | 1.02 / 1.26 |
| magenta | 25 | 11.95 | 11.95 | 1.1 / 1.86 |
| purple | 23 | 12.78 | 12.78 | 1.07 / 2.14 |
| red | 53 | 11.38 | 9.49 | 1.06 / 2.39 |
| silver | 12 | 11.01 | 11.01 | 1.01 / 1.37 |
| teal | 43 | 9.47 | 7.19 | 1.0 / 1.45 |

- With its outline, every hue's text is at 7.2:1 or more (most 9–15:1).
- **The body alone does not reach 4.5:1 for any hue, and is about 1.0–1.5:1 on gold, lime, silver and teal.** This is the reference's look: white text on bright candy, readable only because of its dark outline. The outline is a real 1 px ring on web.
- **Native iOS/Android draw a single text shadow, which is softer.** That has not been measured on a device. If the owner wants a hard guarantee there, the fallback is dark ink on gold, lime and silver, as in v4.
- Tab labels are white on the saturated pills: NEET 5.5:1 and JEE 4.8:1 at mid-gradient.

**Unchanged and re-checked**
- Colour rules are unchanged: hint colours at L≤20, decor at L≥21.
- Ice crystal, vector arrows, butter motion, opening pop-in and the production gate are unchanged; all test IDs are kept.
- Dev journeys against the real API all pass:
  - timer and pauses: 45 → 42, help hold 42, pause hold 40, background hold 39;
  - time-out: one life lost and "+15s";
  - undo and hint: undo once, then spent; the hint glows a fact and its anchor, then is spent;
  - Force Trap: frost, the trap toast and undo refused;
  - real cleared round: 3★, verified by the server.
- **Performance** (fresh production export, `prod_checks_v51.json`; JS 4,498,966 bytes; no dev seams in the bundle):
  - opening wave: 14 tiles, 0 dropped, longest 17 ms; 14 tiles, 0 dropped, longest 17 ms; 14 tiles, 0 dropped, longest 17 ms;
  - 30-swipe trace: run 0: 30 swipes, 452 frames, 0 dropped, longest 17 ms; run 1: 30 swipes, 450 frames, 0 dropped, longest 17 ms; run 2: 30 swipes, 450 frames, 0 dropped, longest 17 ms.
  - Earlier runs while backend jobs loaded the machine (load average about 7) showed outliers. These clean figures are from reruns at load average about 2.5.
- Type check: 0 errors. ESLint (`src/match`, `app/match`): 0 errors.

**Shots** (`shots/*_v51.png`)
- `board_NEET_390_v51`, `board_JEE_390_v51`: L17 opening boards (14 cells filled).
- `round_cleared_burst_NEET_v51`, `round_cleared_stars_NEET_v51`: results.
- `setup_NEET_v51`, `setup_JEE_v51`.
- `tabs_JEE_two_subjects_v51`.
- `tile_vs_reference_v51`: reference fact / anchor / gold next to ours.
- The setup screen's own widgets (subject cards, chapter list, level dock) are the shared app components. Only the background behind them changed in v5.1.

## v5.2 smaller tile font ("font thoda chota")

**What changed** (only `src/match/ui/tileText.ts`; no motion code was touched)
- The tile text sizes are now 12.5 → 12 px, down from 15 → 14 → 13 → 12. That lowers the maximum by 17%, for facts and anchors alike.
- Long texts still step down, keep the hard 12 px floor and use the same wrap, soft-hyphen, squeeze, condensed and last-resort paths as before.
- **Inner padding:** each layout is first tried with an extra inset of 4% of the tile side (2.5 / 2.9 / 3.2 px at 340 / 390 / 430). The side margin and the gap to a corner symbol grow by that amount, and the top and bottom by 75% of it. Text stays vertically centred.
  - The padded layout is used only when it fits cleanly (12 px or more, not condensed). Otherwise the tile uses exactly the v5.1 layout, so the padding can never push a tile under 12 px.
  - The padded layout applies to 37.5% of facts at 340, 91.4% at 390 and 94.2% at 430 (r 0.32, with a symbol).
- Weight, outline, contrast, vector arrows, gold pill, symbols and motion are unchanged.
- The learned chips' vector-text size went from 13 to 12, matching their plain 12 px caption so the strip reads no larger than the tiles.
- The subject tabs now shorten "Chemistry" to "Chem." whenever the label would truncate (JEE at 340).

**All-packs audit** (`tools/font_audit.ts` → `font_audit_v52.json`)
- Covers every fact (with and without a symbol) and every anchor. The catalog serves 48 chapter packs (2,591 sets, 6,294 facts), all `jee-` ids; NEET plays the same packs.

| width (tile) | facts v5.1 min / median / max | facts v5.2 | anchors v5.1 | anchors v5.2 | newly under 12 |
|---|---|---|---|---|---|
| 340 (61.6) | 10 / 12 / 15 | 10 / 12 / 12.5 | 10 / 12 / 15 | 10 / 12 / 12.5 | **0** |
| 390 (71.6) | 10 / 14 / 15 | 10 / 12.5 / 12.5 | 12 / 13 / 15 | 12 / 12 / 12.5 | **0** |
| 430 (79.6) | 10 / 15 / 15 | 10 / 12.5 / 12.5 | 12 / 14 / 15 | 12 / 12.5 / 12.5 | **0** |

- The minimum of 10 is the long texts that were already under 12 px in v4.2 and v5.1: 22, 10 and 6 fact layouts at 340, 390 and 430, plus 2 anchors at 340. Those counts are unchanged.

**Proportion**
- The owner's reference measures about 9.6–10.5% of the tile side as cap height (text-ink rows on the L9 tiles).
- The "18–22%" figure in the brief would mean *larger* text than v5.1 (about 15% at 15 px on a 71.6 px tile). So I followed the explicit 15–20% cut.
- At 12.5 px the cap height is about 12% of the side at 390 and about 11% at 430, close to the reference. It is about 14% at 340, where tiles are smallest. These assume a cap height of about 0.7 em.

**Checks and shots**
- Type check: 0 errors. ESLint (`src/match`, `app/match`): 0 errors.
- Shots: `board_NEET_340_v52`, `board_NEET_390_v52`, `board_JEE_340_v52`, `board_JEE_390_v52` (L17 opening boards).
- No perf rerun was needed: no animation code changed.

## v5.3 colours never hint (owner rule change)

**Tester note: the rule changed. Facts never share an anchor colour, at any level.** The old L≤20 colour-hint mode (a fact wearing its anchor's colour and symbol) is removed. The 94b `hues` check, which expected hint colours at L≤20, is replaced by `tools/shots.mjs hues` (→ `check_hues_v53.json`). JRN-94c12 in `journeys.md` is updated to match.

**What changed** (`src/match/ui/colours.ts`, `game/GameBoard.tsx`, `game/PlayScreen.tsx`, `game/Overlays.tsx`, `src/match/state/round.ts`)
- **Anchors:** unchanged. Each gets its own distinct hue and symbol from the 9-colour palette, in deal order.
- **Facts, at every level:** decoration only, with **no symbol**. A fact's colour is never the colour of any anchor on the board.
  - Coral is also skipped while a red anchor is on the board, because coral reads too close to candy red.
  - Within that rule the colour is seeded per round: stable while the round lasts, different between rounds.
  - Each new fact avoids the colours of the facts it touches, then takes the least-used colour on the board, with a seeded random tie-break.
  - If an anchor arrives in a fact's colour (or red arrives beside a coral fact), that fact re-tints with the existing soft fade.
- **Three fact-only candy hues**, never used for anchors: orange FF8C2E, sky 3AB6F4 and coral FF7A62 (each with hi/lo and a dark outline shade).
  - With 5 anchors on the board, facts still have at least 6 colours (7 when no red anchor is present), not the bare 4.
- **Copy:**
  - The status tip is always "Match each fact to its formula". "Bring matching colours side to side" is removed.
  - The one-time line now reads "Colours are just for fun — read and match by meaning". It shows once, on the first ever round, after the coach cards. It uses a new storage key, so existing players also see it once.
  - The help cards never mentioned colour hints, so they are unchanged.

**Check** (`check_hues_v53.json`; dev web, real API; NEET and JEE × L5 and L45 × 35 boards each while playing; 140 boards)
- 0 facts sharing an anchor colour.
- 0 coral facts beside a red anchor.
- 0 anchor colour clashes.
- 0 anchors on a fact-only hue.
- 0 fact symbols.
- 0 touching facts sharing a colour.
- 0 re-tints. No anchor arrived in a fact's colour during these runs, so the re-tint path itself was not exercised.
- Facts on a board were almost always all different colours (e.g. 6/6, and 7/8 with the duplicate not touching).

**Contrast with the outline** (`contrast_v53.json`; 8 live boards, NEET and JEE × L5 and L45, same method as v5.1)
- Ink vs outline (minimum over lines):
  - original nine: teal 9.47, gold 8.72, red 11.59, blue 12.9, green 10.83, magenta 11.95, purple 13.43, lime 9.02, silver 11.63;
  - new: orange 11.36, sky 11.82, coral 12.39.
- All are at least 7.4:1 even on the conservative 75th-percentile figure. The body alone (no outline) is still under 4.5:1 for every hue, as noted in v5.1.

**Shots:** `board_NEET_390_L5_v53`, `board_NEET_390_L45_v53`, `board_JEE_390_L5_v53`, `board_JEE_390_L45_v53`. Each is a fresh profile, so the one-time line shows above the board.

Type check: 0 errors. ESLint (`src/match`, `app/match`): 0 errors. No motion code was changed.
