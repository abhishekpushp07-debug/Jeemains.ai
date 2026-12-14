# Phase 17 · Super Admin sheets → tokens (G2 part 7 of 10)

Phase version: phase-17
Context: `../overview.md`; pockets: `../plan/G02.md` › Phase 17; fixed A / Y / Z: `../plan/README.md`. Phase 16 delivered the paper / practice sheets on tokens (369 swapped, 482 kept with reasons), player states never colour-only, import-order guard test. Phase 16.1 delivered **teal glass replaces baby pink** (owner change; `phase16/addendum_16_1.md`): teal values on the same semantic tokens, glass only on header / bottom bar / featured cards / dialogs / toasts, p95 frame 16.8 ms.

## Overall goal
Every Phase 17 COLOUR_MAP row (≈ 252 rows: master.css tab row, state chips, exam colours, admin.css, matched.css, levels.css, final-check.css, book-publishing.css, cut-tool.css, replace-picture.css, studio components, owner-login, storage badge, Fix list, reports, Library) uses its mapped token. Super Admin is the owner's work tool: **solid surfaces, no glass, except its header** (16.1 rule). Toggles On = royal blue. "Lagao" / "Save" / "Upload PDF" = royal blue. "Delete all" / "Delete for good" = royal red. Chips: Live green, Draft grey, Scheduled royal blue, Off muted, Library teal. Colours only.

Decisions:
- The shared Studio badge rule marked in Phase 14 to be split: split it into two token uses (action vs state) in its own pocket.
- The owner's Hinglish labels: text diff must be 0 (script over the rendered text of every Super Admin tab).
- Dense tables: no blur, no translucent backgrounds; zebra / hover use Teal 25 / 50.

## Functional requirements
- REQ-172 [always] Every Phase 17 COLOUR_MAP row shall use its target token (check 0 remaining; kept rows in `COLOUR_KEPT_P17.csv`).
- REQ-173 [always] Toggles On, primary buttons and action links in Super Admin shall be royal blue; destructive buttons royal red; chips in their state tokens.
- REQ-174 [always] No Super Admin surface except its header shall use backdrop blur.
- REQ-175 [always] The rendered Hinglish text of every Super Admin tab (11 tabs + 12 Matched tabs) shall be identical to before the phase.
- REQ-176 [always] No layout, spacing, font or testid change; boxes ± 2 px (live-data differences explained).
- REQ-177 [always] Pictures at 1440 and 390 px, light + dark, of every Super Admin tab and the 12 Matched tabs, indexed beside the before-pictures; contrast walk ≥ 4.5 : 1.

## Quality requirements
Q-9, Q-13, Q-19, Q-27, Q-28, Q-32 apply; CSS ≤ +3 %.
