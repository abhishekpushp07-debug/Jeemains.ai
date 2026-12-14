# Phase 26: look polish (standard Wit Cards theme) — report

Scope held: only the standard Wit Cards theme changed. Rapid Fire (`src/jl`, `app/rapid`), the Rank tab and the backend were not touched. No Universal Key. No old-app hosts or wording (guard: `0 hit(s) in 9 live paths`). No git writes.

## What changed
| Req | Change | Files |
|---|---|---|
| REQ-643–646 | Three full dark palettes: **Midnight Navy (default)**, **Deep Maroon** and **Graphite**. Each one sets every token (stage, glass fills, rims, inner light/shade, text tiers, red large-title tone, bar fills, solid fallbacks), so none is just a background swap. Each depth tunes the red large titles to stay legible on it (navy `#FF7588`, maroon `#FF8096`, graphite `#FF8294`). Ambient backdrop is subtle per depth. | `src/theme.ts`, `src/background/Backdrop.tsx` |
| REQ-647–649 | **Me → Look → Dark depth** picker with live swatches (`depth-navy`, `depth-maroon`, `depth-graphite`). Switching is instant and persists. **System** look uses the chosen depth when the phone is dark. No first-frame flash: web reads the saved look and depth synchronously, and native holds the splash until prefs are loaded (1.5 s safety). | `src/prefs/DepthPicker.tsx`, `src/prefs/PrefsProvider.tsx`, `app/me.tsx` |
| REQ-650 | Android and Smooth Mode use a per-depth **solid glass** (`barFillStill`, `keyFill`), and live blur runs only on iOS outside Smooth Mode. Cards were already blur-free. | `src/theme.ts`, `src/glass/Glass.tsx` |
| REQ-651 | Shadows moved to an empty **under-layer** (`Under`) behind translucent glass, so Android elevation can't draw behind text. This covers GlassCard, GlassPill ("Jald aa raha hai") and the Segmented track. In light, the stepper's always-on text shadow and every other text glow/halo are gone. Glows on active chips, plans and PIN boxes are dark-only. SVG gradient ids are keyed by palette, so the three depths don't share stale gradients on web. | `src/glass/Glass.tsx`, `src/type/Text.tsx`, `src/kit/controls.tsx`, `src/kit/PinBoxes.tsx`, `src/kit/feedback.tsx`, `src/account/ui.tsx` |
| — | The eyebrow on the card face no longer clips ("NEWTON'S SECOND LAW OF MOTION" wraps to 2 lines). | `src/witcards/WitCardView.tsx` |
| REQ-655–658 / JRN-308 | **Deck folders on the Home grid.** In all 3 depths, 3 slim subject-tinted Wit Cards peek from behind each tile's top edge. Each card carries a faint drawn hint built with Views and no images. Subject decks show formula lines on the outer cards and a diagram ring on the middle one, and Colleges shows a crest on every card. The frosted front panel still holds the icon, name and sub-line. **Press, light and dark:** the cards lift and fan with a ~250 ms spring (transform and opacity only, UI thread) and settle on release. The subject opens 160 ms later. **Light at rest is unchanged**: the cards are invisible and clipped, and appear only during the press. Under **Reduce Motion / Smooth Mode** the folders stay still. The grid's size, spacing, text and tint are unchanged. WebGL gallery effects: not used. | `src/explore/DeckFolder.tsx`, `src/explore/ExploreGrid.tsx` |

## Measurements
| Q | Result | Must / Plan |
|---|---|---|
| **Q-180 Look** | **pass.** I reviewed every in-scope screen in light + 3 depths at 390 (84 shots), with light before/after. | pass |
| **Q-181 Contrast** | **0 fails.** Automated scan: 136 screen×look×size renders (390 + 340), 1,734 text nodes, WCAG thresholds (4.5 small, 3 large) against sampled real backgrounds. Per-screen output is in `contrast_scan.txt`. | 0 |
| **Q-182 Clarity** | **0.** Light text halos: 0. Light text boxes with a shadow on the text layer: 0 (rendered-style scan, all screens). Code scan: every remaining `boxShadow` in scope is an empty under-layer, an overlay with no text, an icon-only lens, or dark-only. | 0 |
| **Q-183 Switch** | 10 switches: **15–26 ms, max 26 ms, 0 flashes** (a flash is any frame showing neither the old nor the new depth). Depth persists after reload (maroon stage `rgb(44,12,24)`). System + dark phone: navy/maroon/graphite apply; System + light phone: light. | 300 ms / 0 — plan 100 ms / 0 |
| **Q-184 Performance** | Production export, 4× CPU, 3 runs per look: Home scroll, deck scroll and **deck-folder press** frames over 50 ms. Light 0/0/0; navy 0/0/0; maroon 0/0/1 (deck, one run); graphite 0/0/0. Home first content median: light 270 / navy 269 / maroon 266 / graphite 273 ms, against Phase 25 at 249–248 ms (same box, dev server running). | ≤ 3 / plan 0 |
| **Q-185 Isolation** | **0.** Rank before vs after: **0.00 %** pixels differ (light + every depth). Rapid Fire lobby: changes only in animated areas (rays, countdown, glitter ring), the same size of change as two shots of the same build. Store/vault identical. Light Home and all light screens identical except the 2 intended changes (card eyebrow wrap, new Dark depth row on Me). Backend suite run **alone: 270 passed** (11:51). None of the files changed in this phase sits under `src/jl`, `app/rapid`, rank or `backend`. | 0 |
| **Q-186 Layout** | **0.** No clipped text, edge overflow or cut flags at 390 or 340 (automated), and none found in visual review. | 0 |

## Root's 340 note: empty avatar circles in Gang friend activity
These circles are the loading state, not a bug. Avatars arrive from the backend art route. When I captured the feed at 340 after 6 s, every avatar was drawn. The circle shows while the art loads, the same way the reference renders it.

## Screenshots: `shots/`
- `after/<screen>_390_{light,dark-navy,dark-maroon,dark-graphite}.jpg`: 21 screens × 4 = 84. Screens: home, home_scroll, home_press, subject, chapter, card, choose, favourites, colleges, mission, battles, me, me_look, privacy, delete_account, change_pin, forgot_pin, entry, iso_rank, iso_quiz, iso_vault.
- `before/`: light + dark before Phase 26 (in-scope screens, Rank, Rapid Fire, vault).
- `sheets/<screen>.jpg`: light | navy | maroon | graphite side by side for each screen.
- `sheets/press_{light,navy,maroon,graphite}_before_after.jpg`: rest | press moment.
